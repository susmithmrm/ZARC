"""Generate a self-contained offline reference recording view, no live control."""
import argparse
from html import escape
from pathlib import Path
from lab_recording import load

def render(record):
    frames = record["frames"]
    rows = "".join(
        "<tr>" + "".join(f"<td>{f[k]}</td>" for k in (
            "now_ms","sequence","measured_ms","temperature_mc","input_quality",
            "simulated_demand_permille","fault")) + "</tr>" for f in frames)
    bars = "".join(
        f'<rect x="{20+i*20}" y="{100-f["simulated_demand_permille"]/10}" width="14" '
        f'height="{f["simulated_demand_permille"]/10}" fill="#126c75"/>'
        for i,f in enumerate(frames))
    width = max(120, 40+20*len(frames))
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ZARC thermal reference recording</title>
<style>body{{font:16px system-ui,sans-serif;max-width:1000px;margin:2rem auto;padding:0 1rem;color:#17262e}}
table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #bbb;padding:.45rem;text-align:right}}
section{{overflow:auto}}code{{overflow-wrap:anywhere}}svg{{max-width:100%}}</style>
<h1>ZARC reference recording</h1><p>Offline logical-time experiment — not a vehicle digital twin or physical measurement.</p>
<p>Scenario: <strong>{escape(record["scenario"])}</strong> · Controller: {escape(record["controller"])} · Provider: {escape(record["provider"])}</p>
<p>Source: <code>{escape(record["source_commit"])}</code><br>Binary SHA-256: <code>{escape(record["binary_sha256"])}</code></p>
<h2>Simulated demand, permille</h2><svg role="img" aria-label="Demand by observation generation" viewBox="0 0 {width} 110" width="{width}">{bars}<path d="M10 100 H{width-10}" stroke="#777"/></svg>
<section><table><thead><tr><th>Logical ms</th><th>Sequence</th><th>Measured ms</th><th>Raw mC</th><th>Input quality (1 valid)</th><th>Simulated demand</th><th>Fault</th></tr></thead><tbody>{rows}</tbody></table></section>
<p>{escape(record["limitations"])} Rejected inputs are raw observations, not validated temperatures. Faults and missing data must not be interpreted as physical state.</p></html>"""

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("recording",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    page = render(load(a.recording))
    with a.output.open("x",encoding="utf-8") as stream:
        stream.write(page)

if __name__ == "__main__":
    main()
