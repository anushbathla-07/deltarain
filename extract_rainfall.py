#!/usr/bin/env python3
"""Extract IMD Chennai weekly chief-rainfall station observations.

Usage:
  python extract_rainfall.py weekly_weather_report_YYYY-MM-DD.pdf

The PDF's "Chief amount of Rainfall (in cm)" section lists stations reporting
1 cm or more. A district-day with no listed station is represented by a row
whose station says "No >=1 cm station reported" and whose rain_mm is blank.
A blank is NOT zero rainfall; it means the source gives no qualifying station
observation for that district-day (rainfall may be below 10 mm).
"""
from __future__ import annotations
import argparse
import csv
import re
import sys
from datetime import datetime
from pathlib import Path

DELTA_DISTRICTS = {
    "thanjavur": "Thanjavur",
    "tiruvarur": "Tiruvarur",
    "thiruvarur": "Tiruvarur",
    "nagapattinam": "Nagapattinam",
    "mayiladuthurai": "Mayiladuthurai",
}

DATE_RE = re.compile(r"(?<!\d)(\d{2}-\d{2}-\d{4})\s*:")
ENTRY_RE = re.compile(r"(?P<station>[^,;\n]+?)\s*\(\s*dist\s+(?P<district>[^)]+?)\s*\)", re.I)
AMOUNT_RE = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*(each)?\b", re.I)


def clean_text(text: str) -> str:
    # PDF extraction can insert Tamil glyph placeholders and page footers.
    text = re.sub(r"\(cid:\s*\d+\)", " ", text, flags=re.I)
    text = text.replace("\u00ad", "")
    text = re.sub(r"[\r\t]+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def parse_rainfall_block(block: str, date_iso: str) -> tuple[list[dict], list[str]]:
    """Parse station entries; 'N each' applies to all pending stations incl. current."""
    matches = list(ENTRY_RE.finditer(block))
    rows: list[dict] = []
    warnings: list[str] = []
    pending: list[tuple[str, str]] = []
    for i, m in enumerate(matches):
        station = re.sub(r"\s+", " ", m.group("station")).strip(" ,.;:-")
        raw_dist = re.sub(r"\s+", " ", m.group("district")).strip(" ,.;:-")
        district = DELTA_DISTRICTS.get(raw_dist.casefold())
        tail_end = matches[i + 1].start() if i + 1 < len(matches) else len(block)
        tail = block[m.end():tail_end]
        amt = AMOUNT_RE.match(tail)
        item = (station, district or raw_dist)
        if not amt:
            pending.append(item)
            continue
        cm = float(amt.group(1))
        if amt.group(2):
            group = pending + [item]
            pending = []
            for st, dist in group:
                if dist in DELTA_DISTRICTS.values():
                    rows.append({"date": date_iso, "station": st, "district": dist, "rain_mm": round(cm * 10, 1)})
        else:
            # Without 'each', the amount belongs only to the station immediately before it.
            if pending:
                warnings.append("Unresolved station(s) before non-'each' amount: " + ", ".join(x[0] for x in pending))
                pending = []
            if district:
                rows.append({"date": date_iso, "station": station, "district": district, "rain_mm": round(cm * 10, 1)})
    if pending:
        warnings.append("Station(s) without an amount at end of rainfall block: " + ", ".join(x[0] for x in pending))
    return rows, warnings


def extract_from_text(full_text: str) -> tuple[list[dict], list[str]]:
    text = clean_text(full_text)
    heading = re.search(r"Chief\s+amount\s+of\s+Rainfall\s*\(in\s*cm\)\s*:\s*", text, re.I)
    if not heading:
        raise ValueError("Could not find 'Chief amount of Rainfall (in cm)' section.")
    end = re.search(r"Week.?s\s+Rainfall|For\s+the\s+period\s+from", text[heading.end():], re.I)
    section = text[heading.end(): heading.end() + end.start()] if end else text[heading.end():]
    dates = list(DATE_RE.finditer(section))
    if not dates:
        raise ValueError("No day-by-day date headings found in rainfall section.")
    all_rows: list[dict] = []
    warnings: list[str] = []
    day_dates=[]
    for i, dm in enumerate(dates):
        date_iso = datetime.strptime(dm.group(1), "%d-%m-%Y").date().isoformat()
        day_dates.append(date_iso)
        stop = dates[i+1].start() if i+1 < len(dates) else len(section)
        block = section[dm.end():stop]
        if re.search(r"\bNil\b", block, re.I):
            continue
        rows, warns = parse_rainfall_block(block, date_iso)
        all_rows.extend(rows)
        warnings.extend(f"{date_iso}: {w}" for w in warns)
    # Preserve day-by-day coverage. A blank amount means no qualifying >=1 cm
    # station appears for that district in the report; it does not mean 0 mm.
    for day in day_dates:
        for district in DELTA_DISTRICTS.values():
            if not any(r["date"] == day and r["district"] == district for r in all_rows):
                all_rows.append({"date": day, "station": "No >=1 cm station reported", "district": district, "rain_mm": ""})
    all_rows.sort(key=lambda r: (r["date"], r["district"], r["station"]))
    return all_rows, warnings


def extract_pdf(pdf_path: Path) -> tuple[list[dict], list[str]]:
    try:
        import pdfplumber
    except ImportError as exc:
        raise RuntimeError("Install dependencies first: pip install -r requirements.txt") from exc
    pages=[]
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            pages.append(page.extract_text(x_tolerance=2, y_tolerance=3) or "")
    return extract_from_text("\n".join(pages))


def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="Downloaded IMD Chennai weekly weather PDF")
    parser.add_argument("--out", type=Path, default=Path("delta_rain_by_station.csv"))
    args=parser.parse_args()
    if not args.pdf.exists():
        print(f"ERROR: PDF not found: {args.pdf}", file=sys.stderr); return 2
    try:
        rows, warnings=extract_pdf(args.pdf)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr); return 1
    with args.out.open("w", newline="", encoding="utf-8") as f:
        writer=csv.DictWriter(f, fieldnames=["date", "station", "district", "rain_mm"])
        writer.writeheader(); writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {args.out}")
    print(f"Observed station rows: {sum(bool(r['rain_mm'] != '') for r in rows)}")
    print(f"District-day under-10-mm/no qualifying station markers: {sum(r['rain_mm'] == '' for r in rows)}")
    for w in warnings: print("WARNING:", w)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
