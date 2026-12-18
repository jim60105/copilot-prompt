"""Inspect explicitly selected Cubism and VTube Studio JSON files offline."""
import argparse
import json
from pathlib import Path


def decode(values):
    kinds = ("linear", "bezier", "stepped", "inverse-stepped")
    if len(values) < 2 or not all(type(x) in (int, float) for x in values):
        raise ValueError("expected a numeric curve starting with time and value")
    start = values[:2]
    i = 2
    while i < len(values):
        code = values[i]
        if code not in range(len(kinds)):
            raise ValueError(f"unknown segment type at offset {i}: {code}")
        code = int(code)
        end = i + (7 if code == 1 else 3)
        if end > len(values):
            raise ValueError(f"truncated segment at offset {i}")
        points = [values[j:j+2] for j in range(i+1, end, 2)]
        yield [kinds[code], start, *points]
        start = points[-1]
        i = end


def study(kind, data, key):
    if kind == "model3":
        yield "FileReferences", data["FileReferences"]
        for i, group in enumerate(data.get("Groups", [])):
            if not key or key in group["Ids"]:
                yield f"Groups[{i}]", group
    elif kind == "motion3":
        yield "Meta", data["Meta"]
        for i, curve in enumerate(data["Curves"]):
            if key and curve["Id"] != key:
                continue
            row = {k: v for k, v in curve.items() if k != "Segments"}
            values = curve["Segments"]
            row["Start"] = values[:2]
            if key:
                row["Spans"] = list(decode(values))
            else:
                row["SpanCount"] = sum(1 for _ in decode(values))
            yield f"Curves[{i}]", row
    elif kind == "physics3":
        meta = data["Meta"]
        names = {x["Id"]: x["Name"] for x in meta.get("PhysicsDictionary", [])}
        yield "Meta", {k: v for k, v in meta.items() if k != "PhysicsDictionary"}
        for i, group in enumerate(data["PhysicsSettings"]):
            sources = [x["Source"]["Id"] for x in group["Input"]]
            targets = [x["Destination"]["Id"] for x in group["Output"]]
            if key and key not in sources and key not in targets:
                continue
            row = {"Id": group["Id"], "Name": names.get(group["Id"]),
                   "Sources": sources, "Destinations": targets}
            if key:
                row.update(group)
            yield f"PhysicsSettings[{i}]", row
    elif kind == "vtube":
        for field in ("FileReferences", "PhysicsSettings"):
            if field in data:
                yield field, data[field]
        for i, row in enumerate(data["ParameterSettings"]):
            if not key or key in (row["Input"], row["OutputLive2D"]):
                yield f"ParameterSettings[{i}]", row
    elif kind in ("exp3", "cdi3"):
        if kind == "exp3":
            yield "Expression", {k: v for k, v in data.items() if k != "Parameters"}
        for i, row in enumerate(data["Parameters"]):
            if not key or row["Id"] == key:
                yield f"Parameters[{i}]", row
    else:
        raise ValueError("unsupported JSON format")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--id", help="exact parameter ID or tracking input")
    args = parser.parse_args()
    for path in args.files:
        try:
            if path.suffix != ".json" or path.is_symlink() or not path.is_file():
                raise ValueError("select a regular JSON file")
            with path.open(encoding="utf-8-sig") as stream:
                data = json.load(stream)
            for field, row in study(path.stem.split(".")[-1], data, args.id):
                print(json.dumps([str(path), field, row], ensure_ascii=False))
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            parser.error(f"{path}: {exc}")


if __name__ == "__main__":
    main()
