"""Read-only validation for production PNG/JPEG render deliveries."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
from pathlib import Path
from PIL import Image

EXTENSIONS = {".png", ".jpg", ".jpeg"}

def hash_file(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def inspect(path: Path, root: Path, width: int | None = None,
            height: int | None = None, transparent: bool = False) -> dict:
    record = {"file": path.relative_to(root).as_posix(), "width": None, "height": None,
              "format": None, "alpha": "unknown", "bytes": None, "sha256": None,
              "issues": []}
    try:
        record["bytes"] = path.stat().st_size
        with Image.open(path) as img:
            img.load()
            record.update(width=img.width, height=img.height, format=img.format)
            has_alpha = "A" in img.getbands() or "transparency" in img.info
            if has_alpha:
                lo, hi = img.convert("RGBA").getchannel("A").getextrema()
                record["alpha"] = "empty" if hi == 0 else "transparent" if lo < 255 else "opaque"
            else:
                record["alpha"] = "none"
        if width is not None and record["width"] != width:
            record["issues"].append(f"expected width {width}")
        if height is not None and record["height"] != height:
            record["issues"].append(f"expected height {height}")
        if record["alpha"] == "empty":
            record["issues"].append("fully transparent image")
        if transparent and record["alpha"] != "transparent":
            record["issues"].append("no usable transparency")
        if path.suffix.lower() == ".png" and record["format"] != "PNG":
            record["issues"].append("extension does not match image format")
        if path.suffix.lower() in {".jpg", ".jpeg"} and record["format"] != "JPEG":
            record["issues"].append("extension does not match image format")
        record["sha256"] = hash_file(path)
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        record["issues"].append(f"unable to decode image ({type(exc).__name__})")
    return record

def scan(root: Path, width: int | None = None, height: int | None = None,
         transparent: bool = False) -> list[dict]:
    root = root.resolve()
    records = []
    seen = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not path.is_file() or path.suffix.lower() not in EXTENSIONS:
            continue
        record = inspect(path, root, width, height, transparent)
        digest = record["sha256"]
        if digest and digest in seen:
            record["issues"].append(f"byte-identical duplicate of {seen[digest]}")
        elif digest:
            seen[digest] = record["file"]
        records.append(record)
    return records

def positive(value: str) -> int:
    n = int(value)
    if n <= 0:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return n

def report(records: list[dict], destination: Path) -> None:
    if destination.suffix.lower() == ".json":
        with destination.open("x", encoding="utf-8") as out:
            json.dump(records, out, ensure_ascii=False, indent=2)
    elif destination.suffix.lower() == ".csv":
        with destination.open("x", newline="", encoding="utf-8-sig") as out:
            fields = ["file", "width", "height", "format", "alpha", "bytes", "sha256", "issues"]
            writer = csv.DictWriter(out, fieldnames=fields)
            writer.writeheader()
            for record in records:
                row = dict(record, issues="; ".join(record["issues"]))
                # Avoid formula injection through malicious filenames when opened in spreadsheets.
                for key, value in row.items():
                    if isinstance(value, str) and value and value[0] in "=+-@\t\r":
                        row[key] = "'" + value
                writer.writerow(row)
    else:
        raise ValueError("report filename must end in .csv or .json")

def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--width", type=positive)
    p.add_argument("--height", type=positive)
    p.add_argument("--transparent", action="store_true",
                   help="require visible pixels and at least some transparency")
    p.add_argument("--report", type=Path, help="new .csv or .json file; existing files never overwritten")
    args = p.parse_args(argv)
    if not args.folder.is_dir():
        p.error("folder does not exist or is not a directory")
    records = scan(args.folder, args.width, args.height, args.transparent)
    for r in records:
        state = "CHECK" if r["issues"] else "OK"
        print(f"{state:5} {r['file']}  {r['width']}x{r['height']}  {r['alpha']}")
        for issue in r["issues"]:
            print(f"      {issue}")
    problems = sum(bool(r["issues"]) for r in records)
    print(f"{len(records)} images checked; {problems} flagged.")
    if args.report:
        try:
            report(records, args.report)
        except (OSError, ValueError) as exc:
            p.error(str(exc))
    return 1 if problems or not records else 0

if __name__ == "__main__":
    raise SystemExit(main())
