import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import zlib

from check_pack import check


def png(width, height):
    chunk = b"IHDR" + struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n\0\0\0\r" + chunk + struct.pack(">I", zlib.crc32(chunk))


def setting(name, source, target, weight=100, scale=1, index=1):
    limits = dict(Minimum=-10, Default=0, Maximum=10)
    vertices = [dict(Position=dict(X=0, Y=r), Radius=r, Mobility=.9, Delay=.5, Acceleration=1)
                for r in (0, 5)]
    return {"Id": name, "Vertices": vertices, "Normalization": dict(Position=limits, Angle=limits),
            "Input": [{"Source": {"Id": source, "Target": "Parameter"}, "Weight": weight,
                       "Type": "X", "Reflect": False}],
            "Output": [{"Destination": {"Id": target, "Target": "Parameter"}, "Weight": 100,
                        "Type": "Angle", "Reflect": False,
                        "Scale": scale, "VertexIndex": index}]}


def motion():
    return dict(Version=3, Meta=dict(Duration=1, Fps=30, Loop=False, CurveCount=1, TotalPointCount=4,
                                    TotalSegmentCount=1, UserDataCount=0, TotalUserDataSize=0),
                Curves=[dict(Target="Model", Id="Opacity", Segments=[0, 0, 1, .3, .1, .7, .8, 1, 1])])


class PackTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "pack"
        self.root.mkdir()
        self.manifest = self.root / "model.model3.json"
        self.refs = {"Moc": "model.moc3", "Textures": ["page.png"]}
        (self.root / "model.moc3").write_bytes(b"MOC3\x03" + bytes(59))
        (self.root / "page.png").write_bytes(png(128, 64))

    def save(self, name, data):
        (self.root / name).write_text(json.dumps(data), encoding="utf-8")
        return name

    def inspect_pack(self):
        self.save(self.manifest.name, {"Version": 3, "FileReferences": self.refs})
        return check(self.manifest)

    def physics(self, *groups):
        meta = dict(PhysicsSettingCount=len(groups), TotalInputCount=sum(len(g["Input"]) for g in groups),
                    TotalOutputCount=sum(len(g["Output"]) for g in groups),
                    VertexCount=sum(len(g["Vertices"]) for g in groups),
                    EffectiveForces=dict(Gravity=dict(X=0, Y=-1), Wind=dict(X=0, Y=0)))
        self.refs["Physics"] = self.save("rig.physics3.json", dict(Version=3, Meta=meta, PhysicsSettings=groups))
        return self.inspect_pack()

    def test_malformed_physics(self):
        group = setting("hair", "A", "B")
        self.assertTrue(self.physics(group)["ok"])
        path = self.root / self.refs["Physics"]
        for key in ("Meta", "VertexCount", "Normalization", "Radius"):
            data = json.loads(path.read_text())
            owner = {"Meta": data, "VertexCount": data["Meta"], "Normalization": data["PhysicsSettings"][0],
                     "Radius": data["PhysicsSettings"][0]["Vertices"][1]}[key]
            original = owner.pop(key)
            self.save(path.name, data)
            self.assertIn(key, str(self.inspect_pack()["errors"]))
            owner[key] = original
            self.save(path.name, data)

    def test_bad_motion(self):
        self.refs["Motions"] = {"test": [{"File": "m.motion3.json"}]}
        for key in ("truncated", "unknown", "CurveCount", "TotalPointCount", "TotalSegmentCount"):
            data = motion()
            if key == "truncated":
                data["Curves"][0]["Segments"].pop()
            elif key == "unknown":
                data["Curves"][0]["Segments"][2] = 4
            else:
                data["Meta"][key] += 1
            self.save("m.motion3.json", data)
            self.assertIn(key, str(self.inspect_pack()["errors"]))

    def test_colliding_paths(self):
        self.refs["Textures"].append("Page.png")
        (self.root / "Page.png").write_bytes(png(16, 16))
        self.assertIn("collides", str(self.inspect_pack()["errors"]))

    def test_optional_references_and_sound(self):
        self.refs.update(
            Pose=self.save("p.pose3.json", {"Groups": [[{"Id": "sleeve", "Link": []}]]}),
            UserData=self.save("u.userdata3.json", {"UserData": []}),
            DisplayInfo=self.save("d.cdi3.json", {"Parameters": [], "Parts": [{"Id": "sleeve"}]}),
            Motions={"": [{"File": self.save("m.motion3.json", motion()),
                           "Sound": "voice.wav", "FadeInTime": 0.2}]})
        (self.root / "voice.wav").write_bytes(b"audio")
        report = self.inspect_pack()
        self.assertTrue(report["ok"], report)
        self.assertEqual(report["warnings"], [])
        texture = next(x for x in report["files"] if x["kind"] == "Texture")
        self.assertEqual((texture["width"], texture["height"]), (128, 64))
        (self.root / "voice.wav").write_bytes(b"")
        self.assertIn("voice.wav", str(self.inspect_pack()["errors"]))

    def test_paths_and_unsupported_shapes(self):
        for path in ("../page.png", "dir/../page.png", "dir//page.png", "/page.png",
                     "C:/page.png", "dir\\page.png", "page.png?v=1", "page.png#x",
                     "https://host/page.png", "%2e%2e/page.png", "NUL.png", "page.png\0"):
            with self.subTest(path=path):
                self.refs["Textures"] = [path]
                self.assertIn("portable", str(self.inspect_pack()["errors"]))
        self.refs["Textures"] = ["page.png"]
        self.refs["Other"] = {"File": "page.png"}
        self.refs["Expressions"] = [{"Name": "A", "File": "a.json", "Extra": ["unsafe"]}]
        self.refs["Motions"] = {"Idle": [{"File": {"Path": "m.json"}, "Track": "track.json"}]}
        errors = str(self.inspect_pack()["errors"])
        for field in ("Other", "Extra", "Track", "Motions"):
            self.assertIn(field, errors)

    def test_directory_symlink_cannot_load_external_json(self):
        self.save("../external.json", {"PhysicsSettings": [setting("outside", "A", "A")]})
        (self.root / "linked").symlink_to(self.root.parent, target_is_directory=True)
        self.refs["Physics"] = "linked/external.json"
        report = self.inspect_pack()
        self.assertIn("escapes", str(report["errors"]))
        self.assertEqual(report["cycles"], [])

    def test_invalid_headers_fail_cli_with_json(self):
        (self.root / "page.png").write_bytes(png(0, 8))
        (self.root / "model.moc3").write_bytes(b"MOC3")
        self.save(self.manifest.name, {"Version": 3, "FileReferences": self.refs})
        result = subprocess.run([sys.executable, "-B", Path(__file__).with_name("check_pack.py"),
                                 self.manifest], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        errors = str(json.loads(result.stdout)["errors"])
        self.assertIn("PNG dimensions", errors)
        self.assertIn("MOC3 header", errors)

    def test_expression_ids_and_nonfinite_numbers(self):
        self.refs["DisplayInfo"] = self.save("d.cdi3.json", {"Parameters": [{"Id": "A"}]})
        self.refs["Expressions"] = [{"Name": "wink", "File": "e.json"}] * 2
        self.save("e.json", {"Parameters": [{"Id": "B", "Value": 0},
                                            {"Id": "B", "Value": 1, "Blend": "Replace"}]})
        report = self.inspect_pack()
        for finding in ("duplicate expression name", "duplicate expression parameter", "invalid Blend"):
            self.assertIn(finding, str(report["errors"]))
        self.assertIn("missing from DisplayInfo.Parameters", str(report["warnings"]))
        self.refs["Expressions"].pop()
        for token in ("NaN", "Infinity", "-Infinity", "1e400"):
            (self.root / "e.json").write_text('{"Parameters":[],"FadeInTime":' + token + '}')
            self.assertIn("non-finite", str(self.inspect_pack()["errors"]))

    def test_components_exclude_downstream_and_disabled_links(self):
        muted = setting("muted", "C", "A")
        muted["Output"][0]["Weight"] = 0
        report = self.physics(setting("forward", "A", "B"), setting("back", "B", "A"),
                              setting("tail", "B", "C"), setting("loop", "D", "D"),
                              muted, setting("zero", "C", "A", scale=0),
                              setting("no input", "E", "E", weight=0))
        self.assertFalse(report["ok"])
        self.assertCountEqual(report["cycles"], [{"parameters": ["A", "B"], "groups": ["forward", "back"]},
                                                 {"parameters": ["D"], "groups": ["loop"]}])
        self.assertIn("multiple physics writers ['back', 'zero']", str(report["warnings"]))

    def test_order_and_duplicate_writers_are_advisory(self):
        reader = setting("arm", "A", "B", weight=-15)
        reader["Input"][0]["Type"] = "Angle"
        reader["Input"].append(dict(reader["Input"][0], Weight=40, Type="X"))
        report = self.physics(reader, setting("one", "X", "A"), setting("two", "Y", "A"))
        self.assertTrue(report["ok"], report)
        self.assertIn("multiple physics writers", str(report["warnings"]))
        self.assertEqual(report["warnings"].count("A: arm reads before one writes"), 1)

    def test_vertex_index_uses_own_setting(self):
        other = setting("long", "X", "Y")
        other["Vertices"].append(other["Vertices"][-1])
        for index in (0, -1, 2, 1.0, True):
            with self.subTest(index=index):
                report = self.physics(other, setting("short", "A", "B", index=index))
                self.assertIn("short.Output[0]: VertexIndex", str(report["errors"]))


if __name__ == "__main__":
    unittest.main()
