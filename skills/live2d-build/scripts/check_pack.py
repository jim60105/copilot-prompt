"""Preflight a staged Cubism model3 package offline. No Core or image decoder required."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import re
import stat
import struct
import zlib


def finite(token):
    value = float(token)
    if not math.isfinite(value):
        raise ValueError(f"non-finite number {token}")
    return value


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate JSON key {key!r}")
        obj[key] = value
    return obj


def require(value, kind, field):
    if not isinstance(value, kind):
        raise ValueError(f"{field}: expected {kind.__name__}")
    if kind is str and not value.strip():
        raise ValueError(f"{field}: expected a nonblank string")
    return value


def number(value, field):
    if type(value) not in (int, float):
        raise ValueError(f"{field}: expected a number")
    return value


def vector(value, field):
    require(value, dict, field)
    for axis in ("X", "Y"):
        number(value.get(axis), f"{field}.{axis}")


def counts(meta, **actual):
    for field, total in actual.items():
        if type(meta.get(field)) is not int or meta[field] != total:
            raise ValueError(f"Meta.{field}: expected {total}, got {meta.get(field)!r}")


def entries(values, field):
    for i, row in enumerate(require(values, list, field)):
        label = f"{field}[{i}]"
        yield label, require(row, dict, label)


def read_json(path):
    with path.open(encoding="utf-8-sig") as stream:
        data = json.load(stream, parse_constant=finite, parse_float=finite,
                         object_pairs_hook=unique_object)
    return require(data, dict, "JSON root")


def size(path):
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or not info.st_size:
        raise ValueError("expected a nonempty regular file")
    return info.st_size


def asset(root, name):
    # Check the original spelling before pathlib or a URL parser can normalize it.
    for part in name.split("/"):
        if (not part or part != part.strip() or part.endswith(".")
                or re.search(r'[\\:*?"<>|#%\x00-\x1f\x7f\ud800-\udfff]', part)
                or re.fullmatch(r"CON|PRN|AUX|NUL|(?:COM|LPT)[1-9¹²³]",
                                part.split(".", 1)[0].rstrip(), re.I)):
            raise ValueError("expected a portable relative path")
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        raise ValueError("resolved path escapes the package")
    return path


def binary_header(path, kind):
    with path.open("rb") as stream:
        if kind == "Moc":
            header = stream.read(64)
            if len(header) != 64 or header[:4] != b"MOC3" or not header[4] or header[5] > 1:
                raise ValueError("invalid or truncated MOC3 header")
            return {"version": header[4]}
        header = stream.read(33)
    if (len(header) != 33 or header[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
            or zlib.crc32(header[12:29]) != int.from_bytes(header[29:], "big")):
        raise ValueError("invalid PNG signature or IHDR chunk")
    width, height = struct.unpack_from(">II", header, 16)
    if not (0 < width < 2**31 and 0 < height < 2**31):
        raise ValueError(f"invalid PNG dimensions {width} × {height}")
    return {"width": width, "height": height}


def components(graph, reverse):
    """Strongly connected components, without a recursion limit on chain length."""
    seen = set()
    order = []
    for start in graph:
        if start in seen:
            continue
        seen.add(start)
        stack = [(start, iter(graph[start]))]
        while stack:
            node, edges = stack[-1]
            for child in edges:
                if child not in seen:
                    seen.add(child)
                    stack.append((child, iter(graph.get(child, ()))))
                    break
            else:
                order.append(node)
                stack.pop()
    for start in reversed(order):
        if start not in seen:
            continue
        seen.remove(start)
        group = [start]
        for node in group:
            for child in reverse.get(node, ()):
                if child in seen:
                    seen.remove(child)
                    group.append(child)
        yield group


class Pack:
    def __init__(self):
        self.files = {}
        self.spelling = {}
        self.directories = {}
        self.ids = {}
        self.errors = []
        self.warnings = []
        self.cycles = []

    def known(self, section, key, label):
        require(key, str, label)
        if section in self.ids and key not in self.ids[section]:
            self.warnings.append(f"{label}: {key!r} missing from DisplayInfo.{section}")

    def display(self, data):
        for section in ("Parameters", "ParameterGroups", "Parts", "Drawables"):
            if section != "Parameters" and section not in data:
                continue
            ids = set()
            for label, row in entries(data.get(section), section):
                key = require(row.get("Id"), str, f"{label}.Id")
                if key in ids:
                    self.errors.append(f"DisplayInfo.{label}: duplicate Id {key!r}")
                ids.add(key)
            self.ids[section] = ids
        for row in data["Parameters"]:
            if row.get("GroupId"):
                self.known("ParameterGroups", row["GroupId"], f"DisplayInfo {row['Id']}.GroupId")

    def expression(self, data, name):
        seen = set()
        for label, row in entries(data.get("Parameters"), f"{name}: Parameters"):
            key = row.get("Id")
            self.known("Parameters", key, f"{label}.Id")
            if key in seen:
                self.errors.append(f"{label}: duplicate expression parameter {key!r}")
            seen.add(key)
            number(row.get("Value"), f"{label}.Value")
            blend = row.get("Blend", "Add")
            if blend not in ("Add", "Multiply", "Overwrite"):
                self.errors.append(f"{label}: invalid Blend {blend!r}")

    def physics(self, data):
        meta = require(data.get("Meta"), dict, "Meta")
        forces = require(meta.get("EffectiveForces"), dict, "Meta.EffectiveForces")
        for force in ("Gravity", "Wind"):
            vector(forces.get(force), f"Meta.EffectiveForces.{force}")
        settings = require(data.get("PhysicsSettings"), list, "PhysicsSettings")
        if not settings:
            raise ValueError("empty PhysicsSettings")
        # Bipartite graph: strings are parameter IDs, integers are setting indices.
        # This avoids materializing the cross product of every input and output.
        graph, reverse = defaultdict(list), defaultdict(list)
        owners = defaultdict(list)
        names = []
        seen = set()
        for i, (label, group) in enumerate(entries(settings, "PhysicsSettings")):
            gid = require(group.get("Id"), str, f"{label}.Id")
            if gid in seen:
                self.errors.append(f"{label}: duplicate physics group {gid!r}")
            seen.add(gid)
            names.append(gid)
            vertices = require(group.get("Vertices"), list, f"{gid}.Vertices")
            if len(vertices) < 2 or not all(isinstance(v, dict) for v in vertices):
                raise ValueError(f"{gid}.Vertices: expected a root and at least one movable vertex")
            for at, vertex in entries(vertices, f"{gid}.Vertices"):
                vector(vertex.get("Position"), f"{at}.Position")
                for key in ("Mobility", "Delay", "Acceleration", "Radius"):
                    number(vertex.get(key), f"{at}.{key}")
            norm = require(group.get("Normalization"), dict, f"{gid}.Normalization")
            for axis in ("Position", "Angle"):
                at = f"{gid}.Normalization.{axis}"
                limits = require(norm.get(axis), dict, at)
                lo, default, hi = (number(limits.get(k), f"{at}.{k}") for k in ("Minimum", "Default", "Maximum"))
                if not lo <= default <= hi or lo == hi:
                    raise ValueError(f"{at}: invalid normalization range")
            for field, endpoint in (("Input", "Source"), ("Output", "Destination")):
                for at, row in entries(group.get(field), f"{gid}.{field}"):
                    if row.get("Type") not in ("X", "Y", "Angle"):
                        raise ValueError(f"{at}: invalid Type")
                    require(row.get("Reflect"), bool, f"{at}.Reflect")
                    ref = require(row.get(endpoint), dict, f"{at}.{endpoint}")
                    if ref.get("Target", "Parameter") != "Parameter":
                        raise ValueError(f"{at}.{endpoint}: expected a Parameter target")
                    key = ref.get("Id")
                    self.known("Parameters", key, f"{at}.{endpoint}.Id")
                    weight = number(row.get("Weight"), f"{at}.Weight")
                    if field == "Output":
                        index = row.get("VertexIndex")
                        if type(index) is not int or not 1 <= index < len(vertices):
                            self.errors.append(f"{at}: VertexIndex={index!r}, expected 1..{len(vertices)-1}"
                                               " (0 is the fixed root)")
                            continue
                        if weight:
                            owners[key].append(i)
                        if not number(row.get("Scale"), f"{at}.Scale"):
                            continue
                        source, dest = i, key
                    else:
                        source, dest = key, i
                    if weight:  # Signed inputs still transmit motion.
                        graph[source].append(dest)
                        reverse[dest].append(source)

        counts(meta, PhysicsSettingCount=len(settings), VertexCount=sum(len(g["Vertices"]) for g in settings),
               TotalInputCount=sum(len(g["Input"]) for g in settings),
               TotalOutputCount=sum(len(g["Output"]) for g in settings))
        cyclic = {}
        for component in components(graph, reverse):
            if len(component) == 1:
                continue
            parameters = sorted(x for x in component if isinstance(x, str))
            groups = [names[i] for i in sorted(x for x in component if isinstance(x, int))]
            self.cycles.append({"parameters": parameters, "groups": groups})
            self.errors.append(f"physics dependency cycle: parameters {parameters}, groups {groups}")
            for node in component:
                cyclic[node] = len(self.cycles)
        for key, writers in owners.items():
            if len(writers) > 1:
                self.warnings.append(f"{key}: multiple physics writers {[names[i] for i in writers]}")
            for reader in sorted(set(graph.get(key, ()))):
                for writer in writers:
                    if reader < writer and not (cyclic.get(reader) and cyclic[reader] == cyclic.get(writer)):
                        self.warnings.append(f"{key}: {names[reader]} reads before {names[writer]} writes")

    def sidecar(self, kind, data, name):
        if kind == "DisplayInfo":
            self.display(data)
        elif kind == "Expression":
            self.expression(data, name)
        elif kind == "Physics":
            self.physics(data)
        elif kind == "Pose":
            for i, group in enumerate(require(data.get("Groups"), list, "Groups")):
                for label, part in entries(group, f"{name}: Groups[{i}]"):
                    self.known("Parts", part.get("Id"), label)
                    for link in require(part.get("Link", []), list, f"{label}.Link"):
                        self.known("Parts", link, f"{label}.Link")
        elif kind == "UserData":
            for label, row in entries(data.get("UserData"), f"{name}: UserData"):
                target = require(row.get("Target"), str, f"{label}.Target")
                self.known("Drawables" if target == "ArtMesh" else target, row.get("Id"), label)
                if not isinstance(row.get("Value"), str):
                    raise ValueError(f"{label}.Value: expected a string")
        elif kind == "Motion":
            meta = require(data.get("Meta"), dict, "Meta")
            if number(meta.get("Duration"), "Meta.Duration") <= 0 or number(meta.get("Fps"), "Meta.Fps") <= 0:
                raise ValueError("expected positive motion duration and frame rate")
            require(meta.get("Loop"), bool, "Meta.Loop")
            segments = points = 0
            for label, row in entries(data.get("Curves"), f"{name}: Curves"):
                target = row.get("Target")
                if target not in ("Model", "Parameter", "PartOpacity"):
                    raise ValueError(f"{label}: invalid curve target {target!r}")
                section = {"Parameter": "Parameters", "PartOpacity": "Parts"}.get(target)
                self.known(section, row.get("Id"), label)
                values = require(row.get("Segments"), list, f"{label}.Segments")
                if len(values) < 2 or any(type(x) not in (int, float) for x in values):
                    raise ValueError(f"{label}.Segments: expected numeric time/value data")
                points += 1
                pos = 2
                while pos < len(values):
                    tag = values[pos]
                    if tag not in (0, 1, 2, 3):
                        raise ValueError(f"{label}.Segments[{pos}]: unknown segment type {tag}")
                    extra = 3 if tag == 1 else 1
                    end = pos + 1 + 2*extra
                    if end > len(values):
                        raise ValueError(f"{label}.Segments[{pos}]: truncated segment")
                    if values[end-2] <= values[pos-2]:
                        raise ValueError(f"{label}.Segments[{pos}]: non-increasing endpoint time")
                    points += extra
                    segments += 1
                    pos = end
            counts(meta, CurveCount=len(data["Curves"]), TotalSegmentCount=segments, TotalPointCount=points)

    def file(self, root, kind, label, name):
        try:
            require(name, str, label)
            if (kind, name) in self.files:
                return
            path = asset(root, name)
            parent = root
            for part in name.split("/"):
                old = self.spelling.setdefault((parent, part.casefold()), part)
                if old != part:
                    raise ValueError(f"path component {part!r} collides with {old!r}")
                if parent not in self.directories:
                    self.directories[parent] = {p.name for p in parent.iterdir()}
                if part not in self.directories[parent]:
                    raise ValueError(f"missing or case-mismatched path component {part!r}")
                parent = parent / part
            info = {"kind": kind, "file": name, "bytes": size(path)}
            self.files[kind, name] = info
            if kind in ("Moc", "Texture"):
                info.update(binary_header(path, kind))
            elif kind != "Sound":
                self.sidecar(kind, read_json(path), name)
        except (OSError, ValueError, RuntimeError) as exc:
            self.errors.append(f"{label} ({name!r}): {exc}")

    def supported(self, obj, fields, label):
        for key in sorted(obj.keys() - fields):
            self.errors.append(f"{label}: unsupported reference field {key!r}")

    def manifest(self, root, data):
        if data.get("Version") != 3:
            raise ValueError("expected model Version 3")
        refs = require(data.get("FileReferences"), dict, "FileReferences")
        singles = ("Moc", "DisplayInfo", "Physics", "Pose", "UserData")
        self.supported(refs, {*singles, "Textures", "Motions", "Expressions"}, "FileReferences")
        for field in singles:
            if field == "Moc" or field in refs:
                self.file(root, field, field, refs.get(field))
        textures = require(refs.get("Textures"), list, "Textures")
        if not textures:
            self.errors.append("Textures: expected at least one PNG")
        for i, name in enumerate(textures):
            self.file(root, "Texture", f"Textures[{i}]", name)
        names = set()
        for label, row in entries(refs.get("Expressions", []), "Expressions"):
            self.supported(row, {"Name", "File"}, label)
            name = require(row.get("Name"), str, f"{label}.Name")
            if name in names:
                self.errors.append(f"{label}: duplicate expression name {name!r}")
            names.add(name)
            self.file(root, "Expression", label, row.get("File"))
        motions = require(refs.get("Motions", {}), dict, "Motions")
        for group, clips in motions.items():
            for label, row in entries(clips, f"Motions[{group!r}]"):
                self.supported(row, {"File", "Sound", "FadeInTime", "FadeOutTime", "Name"}, label)
                if "Name" in row:
                    require(row["Name"], str, f"{label}.Name")
                for field in ("FadeInTime", "FadeOutTime"):
                    if field in row:
                        number(row[field], f"{label}.{field}")
                self.file(root, "Motion", label, row.get("File"))
                if "Sound" in row:
                    self.file(root, "Sound", f"{label}.Sound", row["Sound"])
        for label, group in entries(data.get("Groups", []), "Groups"):
            if group.get("Target") == "Parameter":
                for key in require(group.get("Ids"), list, f"{label}.Ids"):
                    self.known("Parameters", key, label)
        for label, area in entries(data.get("HitAreas", []), "HitAreas"):
            self.known("Drawables", area.get("Id"), label)


def check(manifest, pack_type=Pack):
    pack = pack_type()
    try:
        if not manifest.name.endswith(".model3.json") or manifest.is_symlink():
            raise ValueError("select a regular .model3.json manifest, not a symlink")
        size(manifest)
        pack.manifest(manifest.parent.resolve(), read_json(manifest))
    except (OSError, ValueError, RuntimeError) as exc:
        pack.errors.append(f"{manifest}: {exc}")
    return {"ok": not pack.errors, "manifest": str(manifest), "errors": pack.errors,
            "warnings": pack.warnings, "cycles": pack.cycles, "files": list(pack.files.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    report = check(parser.parse_args().manifest)
    print(json.dumps(report, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
