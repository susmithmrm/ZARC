"""Optional MDF 4.10 export using the existing asammdf provider."""
import argparse
from importlib.metadata import version
import json
import os
from pathlib import Path
import tempfile
from lab_recording import CHANNELS, load, require, validate

PROVIDER_VERSION = "8.8.26"

def export(record, output):
    validate(record)
    output=Path(output)
    require(output.suffix.lower()==".mf4" and not output.exists(), "new .mf4 output required")
    require(version("asammdf")==PROVIDER_VERSION, "unsupported asammdf version")
    import numpy as np
    from asammdf import MDF, Signal
    frames=record["frames"]
    origin=frames[0]["now_ms"]
    timestamps=np.array([f["now_ms"]-origin for f in frames],dtype=np.float64)/1000.0
    metadata=json.dumps({k:v for k,v in record.items() if k!="frames"},sort_keys=True)
    metadata_fields={"recording":json.loads(metadata),"logical_origin_ms":origin,
                     "quality":"raw input quality; fault indicates rejection or latched fault",
                     "interpolation":"none","qualification_asserted":False}
    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        temporary=Path(directory)/"recording.mf4"
        with MDF(version="4.10") as mdf:
            signals=[Signal(samples=np.array([f[name] for f in frames],dtype=dtype),
                       timestamps=timestamps,name=name,unit=unit,
                       comment=json.dumps(metadata_fields,sort_keys=True))
                     for name,(unit,dtype) in CHANNELS.items()]
            mdf.append(signals,common_timebase=True)
            mdf.save(temporary,overwrite=False)
        # Verify same-provider round trip before publishing; independent reader remains open.
        with MDF(temporary) as reread:
            for name,(unit,dtype) in CHANNELS.items():
                signal=reread.get(name,raw=True)
                require(signal.unit==unit and
                        np.array_equal(signal.samples,np.array([f[name] for f in frames],dtype=dtype)) and
                        np.array_equal(signal.timestamps,timestamps), "MDF round-trip mismatch: "+name)
        os.link(temporary,output)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("recording",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    export(load(a.recording),a.output)

if __name__ == "__main__":
    main()
