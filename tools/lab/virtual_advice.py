"""Dependency-free integer linear inference for artificial lab measurements.

Only synthetic dimensionless fixtures are supported. This is a read-only
advisory experiment, not model admission, physical feedback or a controller.
"""
from dataclasses import dataclass
import hashlib
import json

LIMIT = 8
BOUND = 10000
MAX_TICK = (1 << 64) - 1
PROFILE = "synthetic_scalar_v1"


def integer(v, low, high):
    return type(v) is int and low <= v <= high


@dataclass(frozen=True)
class Advice:
    model_digest: str
    provider: str
    status: str
    score: int | None
    evaluated_tick: int
    expires_tick: int | None
    uncertainty: None = None
    authority: str = "NONE"
    provenance: str = "SYNTHETIC_LAB_ONLY"


class LinearFixture:
    """Immutable bounded model; no learning, loading files or external calls."""
    def __init__(self, weights, bias, domain, threshold, max_age):
        if (type(weights) is not tuple or not 1 <= len(weights) <= LIMIT
                or any(not integer(w,-BOUND,BOUND) for w in weights)
                or not integer(bias,-BOUND,BOUND)
                or not integer(threshold,-BOUND*BOUND*LIMIT-BOUND,BOUND*BOUND*LIMIT+BOUND)
                or not integer(max_age,1,10000)
                or type(domain) is not tuple or len(domain)!=len(weights)
                or any(type(pair) is not tuple or len(pair)!=2
                       or not integer(pair[0],-BOUND,BOUND)
                       or not integer(pair[1],pair[0],BOUND) for pair in domain)):
            raise ValueError("invalid bounded synthetic model")
        self._spec=(weights,bias,domain,threshold,max_age)
        payload=json.dumps((PROFILE,self._spec),separators=(",",":"),allow_nan=False).encode()
        self._digest=hashlib.sha256(payload).hexdigest()

    def evaluate(self, values, *, profile, quality, sample_tick, now):
        if not integer(now,0,MAX_TICK):
            raise ValueError("invalid evaluation tick")
        weights,bias,domain,threshold,max_age=self._spec
        def result(status, score=None, expiry=None):
            return Advice(self._digest,"zarc_integer_linear_fixture_v1",status,score,now,expiry)
        if profile!=PROFILE or quality!="SYNTHETIC_VALID":
            return result("UNAVAILABLE")
        if not integer(sample_tick,0,now) or sample_tick>MAX_TICK-max_age:
            return result("UNAVAILABLE")
        expiry=sample_tick+max_age
        if now>=expiry:
            return result("EXPIRED")
        if (type(values) is not tuple or len(values)!=len(weights)
                or any(not integer(v,lo,hi) for v,(lo,hi) in zip(values,domain))):
            return result("OUTSIDE_DOMAIN")
        score=bias+sum(w*v for w,v in zip(weights,values))
        return result("ADVISORY_ABOVE_THRESHOLD" if score>=threshold else
                      "ADVISORY_BELOW_THRESHOLD",score,expiry)

    def usable(self, advice, now):
        """Expiry and identity check only; not a confidence or approval claim."""
        return (type(advice) is Advice and integer(now,0,MAX_TICK)
                and advice.model_digest==self._digest
                and advice.provider=="zarc_integer_linear_fixture_v1"
                and advice.authority=="NONE" and advice.provenance=="SYNTHETIC_LAB_ONLY"
                and advice.status in ("ADVISORY_ABOVE_THRESHOLD","ADVISORY_BELOW_THRESHOLD")
                and integer(advice.evaluated_tick,0,now)
                and integer(advice.expires_tick,now+1,MAX_TICK)
                and integer(advice.score,-BOUND*BOUND*LIMIT-BOUND,BOUND*BOUND*LIMIT+BOUND))


# The offline runtime CLI emits this exact synthetic record shape. Do not
# accept external observations, physical units, or an arbitrary model file.
_RUNTIME_FIELDS = {"provenance", "timebase", "tick", "boot", "sequence",
                   "capability", "value", "quality", "ready", "generation",
                   "sample_tick", "source_sequence"}


def evaluate_runtime_record(record):
    if (type(record) is not dict or set(record) != _RUNTIME_FIELDS
            or record["provenance"] != "virtual_lab_only"
            or record["timebase"] != "logical_ms"
            or not integer(record["capability"], 1, 1)
            or not integer(record["boot"], 1, MAX_TICK)
            or not integer(record["value"], 0, 3)
            or not integer(record["quality"], 0, 3)
            or type(record["ready"]) is not bool
            or any(not integer(record[k], 0, MAX_TICK) for k in
                   ("tick", "sequence", "generation", "sample_tick", "source_sequence"))
            or record["sample_tick"] > record["tick"]):
        raise ValueError("invalid simulated runtime observation")
    model = LinearFixture((1,), 0, ((0, 1),), 1, 100)
    valid = (record["quality"] == 1 and record["ready"]
             and record["value"] in (1, 2))
    advice = model.evaluate((int(record["value"] == 2),), profile=PROFILE,
                            quality="SYNTHETIC_VALID" if valid else "UNAVAILABLE",
                            sample_tick=record["sample_tick"], now=record["tick"])
    return advice


def main():
    """Bounded stdin/stdout-only advisory replay. No command or hardware API."""
    import sys
    from dataclasses import asdict
    previous = None
    outputs = []
    for _ in range(121):
        raw = sys.stdin.buffer.readline(4097)
        if not raw:
            break
        if len(raw) > 4096 or len(outputs) == 120:
            raise ValueError("runtime replay exceeds fixture bounds")
        row = json.loads(raw)
        advice = evaluate_runtime_record(row)
        if previous is not None and (row["boot"] != previous["boot"]
                or row["tick"] <= previous["tick"]
                or any(row[k] < previous[k] for k in
                       ("sequence", "generation", "sample_tick", "source_sequence"))):
            raise ValueError("regressing or mixed-epoch runtime replay")
        outputs.append(dict(boot=row["boot"], sequence=row["sequence"],
                            capability=row["capability"], **asdict(advice)))
        previous = row
    if not outputs:
        raise ValueError("empty runtime replay")
    for result in outputs:
        print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, TypeError, OSError) as exc:
        import sys
        print("Advisory replay rejected: " + str(exc), file=sys.stderr)
        raise SystemExit(1)
