"""Resolve the TWO brand defaults, check the library against them and read review sheets."""

import argparse
import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAGES = {"show": 1, "production": 3, "launch": 4}
DECISIONS = {"keep", "promote", "improve", "retire"}
COUNT = r"[1-9][0-9]*|[1-9][0-9]{0,2}(,[0-9]{3})+"


class Failed(Exception):
    pass


def require(ok, message):
    if not ok:
        raise Failed(message)


def defaults(root):
    return json.loads((root / "brand/defaults.json").read_text())


def one_line(text):
    return " ".join(text.split())


def outlines(svg):
    return [
        one_line(e.get("d"))
        for e in ET.parse(svg).iter()
        if e.tag.endswith("}path") and e.get("d")
    ]


def icon_marks(root):
    return [outlines(svg)[:5] for svg in sorted((root / "merch").glob("*.svg"))]


def carries_logo(svg, marks, partial=False):
    found = set(outlines(svg))
    return any((any if partial else all)(d in found for d in mark) for mark in marks)


def logo(root, mark=None, background=None):
    d = defaults(root)["logo"]
    return root / d["files"][mark or d["mark"]][background or d["background"]]["svg"]


def default_logo(root):
    d = defaults(root)
    allowed = {c.upper() for c in d["approval"]["colors"]}
    for mark, backgrounds in d["logo"]["files"].items():
        for background, entry in backgrounds.items():
            svg = logo(root, mark, background)
            missing = set(outlines(root / entry["original"])) - set(outlines(svg))
            require(not missing, f"{entry['svg']} differs from {entry['original']}")
            colors = {c.upper() for c in re.findall(r"#[0-9a-fA-F]{6}\b", svg.read_text())}
            require(colors <= allowed, f"{entry['svg']} uses {sorted(colors - allowed)}")
    return "4 defaults match Logo 1 and Icon 1"


def approval_lock(root):
    a = defaults(root)["approval"]
    locked = {}
    for lock in a["locks"]:
        for line in (root / lock).read_text().splitlines():
            digest, name = line.split("  ", 1)
            locked[name] = digest
    present = {
        str(f.relative_to(root))
        for folder in a["folders"]
        for f in (root / folder).iterdir()
    }
    require(present == set(locked), f"unlocked or missing: {sorted(present ^ set(locked))}")
    changed = [n for n, h in locked.items() if sha256((root / n).read_bytes()).hexdigest() != h]
    require(not changed, f"differ from the lock: {changed}")
    current = sha256(b"".join((root / f).read_bytes() for f in a["locks"])).hexdigest()
    if not a["approvals"]:
        require(
            a["baseline"]["locks_sha256"] == current,
            f"locks {current} differ from the baseline and need {a['approver']}'s approval",
        )
        return f"{len(locked)} logo files match the baseline at {a['baseline']['commit']}. No approval recorded"
    latest = a["approvals"][-1]
    require(
        latest["by"] == a["approver"] and latest["locks_sha256"] == current,
        f"no approval from {a['approver']} for locks {current}",
    )
    return f"{len(locked)} logo files match the change {latest['by']} approved on {latest['date']}"


def scales(glb):
    data = glb.read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    g = json.loads(data[20 : 20 + size])
    require(len(g.get("animations", [])) == 1, f"{glb.name} needs one animation")
    clip = g["animations"][0]
    result = {}
    for channel in clip["channels"]:
        if channel["target"]["path"] != "scale":
            continue
        accessor = g["accessors"][clip["samplers"][channel["sampler"]]["output"]]
        view = g["bufferViews"][accessor["bufferView"]]
        start = 28 + size + view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        end = start + 12 * (accessor["count"] - 1)
        name = g["nodes"][channel["target"]["node"]]["name"]
        result[name] = [struct.unpack_from("<3f", data, at) for at in (start, end)]
    return result


def power_animation(root):
    a = defaults(root)["animation"]
    clips = sorted((root / "motion").glob("*.glb"))
    require(clips, "no logo animations")
    for clip in clips:
        parts = scales(clip)
        hidden = {n for n, (first, _) in parts.items() if max(first) < 0.01}
        shown = {n for n, (_, last) in parts.items() if min(last) > 0.99}
        require(len(shown) == a["parts"], f"{clip.name} does not end on the full logo")
        require(shown - hidden == set(a["power_pose"]), f"{clip.name} does not start on the power logo")
    return f"{len(clips)} animations start on the power logo and end on Logo 1"


def source_files(root):
    sets = [
        ("motion/*.mp4", [".blend", ".glb"]),
        ("models/*.blend", [".glb", ".gltf", ".fbx"]),
        ("models/Desk/*.blend", [".glb"]),
        ("prints/**/*.step", [".stl", ".3mf"]),
        ("V2/object/*/*.step", [".stl", ".3mf"]),
        ("merch/*.svg", [".png", ".pdf"]),
        ("cut/*.svg", [".dxf"]),
        ("V2/design/*.svg", [".png"]),
    ]
    missing, count = [], 0
    for pattern, suffixes in sets:
        files = sorted(root.glob(pattern))
        require(files, f"no files for {pattern}")
        count += len(files)
        missing += [str(f.with_suffix(s).relative_to(root)) for f in files for s in suffixes if not f.with_suffix(s).is_file()]
    for film in sorted((root / "V2/film").glob("*.mp4")):
        count += 1
        if not film.with_suffix(".svg").is_file() and not (
            film.with_suffix(".blend").is_file() and film.with_suffix(".glb").is_file()
        ):
            missing.append(f"editable source for {film.relative_to(root)}")
    require(not missing, f"missing: {missing}")
    return f"{count} deliverables have editable and production sources"


def signature(root):
    s = defaults(root)["signature"]
    marks = icon_marks(root)
    designs = sorted((root / "V2/design").glob("*.svg"))
    for svg in designs:
        name = str(svg.relative_to(root))
        if name not in s["no_logo"]:
            require(carries_logo(svg, marks), f"{name} is not signed with TWO")
        elif carries_logo(svg, marks, partial=True):
            require(name in s["held"], f"{name} must not carry a logo")
        else:
            require(name not in s["held"], f"{name} no longer carries a logo. Remove its hold")
    held = "".join(f". HELD {name}: it still carries a logo" for name in s["held"])
    return f"{len(designs)} designs read" + held


def rule_coverage(root):
    rules = json.loads((root / "brand/rules.json").read_text())
    known = {
        "defaults": set(defaults(root)),
        "check": {c.__name__ for c in CHECKS},
        "review": {label for _, fields in template(root) for label, _ in fields},
    }
    require([r["id"] for r in rules] == list(range(1, 23)), "rules 1 to 22 must all be present")
    for rule in rules:
        require(rule["covered_by"], f"rule {rule['id']} has no coverage")
        for target in rule["covered_by"]:
            kind, name = target.split(":", 1)
            require(name in known[kind], f"rule {rule['id']} points at missing {target}")
    return f"{len(rules)} rules point at a default, check or review field"


CHECKS = [default_logo, approval_lock, power_animation, source_files, signature, rule_coverage]


def check(root):
    failures = 0
    for run in CHECKS:
        try:
            print("PASS", run.__name__, run(root))
        except Failed as e:
            failures += 1
            print("FAIL", run.__name__, e)
    return failures


def template(root):
    sections = []
    for part in (root / "brand/REVIEW.md").read_text().split("\n## ")[1:]:
        labels = re.findall(r"^- ([^:\n]+):", part, re.M)
        fields = [(n.removesuffix(" (optional)"), n.endswith(" (optional)")) for n in labels]
        sections.append((part.splitlines()[0], fields))
    return sections


def sheet(root, concept):
    text = (root / "brand/REVIEW.md").read_text().replace("- Concept:", f"- Concept: {concept}")
    for label, value in defaults(root)["concepts"].get(concept, {}).items():
        line = f"- {label}:"
        if line in text:
            text = text.replace(line, f"{line} {value}")
        else:
            text = text.replace("- Signature:", f"{line} {value}\n- Signature:")
    return text


def review(root, text, stage):
    d = defaults(root)
    plain = text.translate(str.maketrans("‘’“”", "''\"\""))
    pairs = re.findall(r"^- ([^:\n]+):[ \t]*(.*)$", plain, re.M)
    fields = {n.removesuffix(" (optional)"): v.strip() for n, v in pairs}
    concept = fields.get("Concept", "")
    problems = [] if concept else ["Concept is empty"]
    for _, wanted in template(root)[: STAGES[stage]]:
        problems += [f"{n} is empty" for n, optional in wanted if not optional and not fields.get(n)]
    for label in ("Purpose", "Audience", "Where they use it", "Example scene", "Preview"):
        if fields.get(label, "").lower() == "n/a":
            problems.append(f"{label} cannot be n/a")
    for label, value in d["concepts"].get(concept, {}).items():
        if value not in fields.get(label, ""):
            problems.append(f"{label} must keep: {value}")
    if not re.match(r"(prominent|subtle)\b", fields.get("Signature", "")):
        problems.append("Signature must start with prominent or subtle")
    if re.fullmatch(d["hoodie"]["concepts"], concept):
        colors = {c.strip().lower() for c in fields.get("Garment colors", "").split(",")}
        tested = fields.get("Color test", "").lower() not in ("", "n/a")
        if not colors <= set(d["hoodie"]["colors_without_test"]) and not tested:
            problems.append("Test the actual hoodie colors, or use black or white")
    if stage != "show":
        if fields.get("Response") not in d["responses"]:
            problems.append(f"Response must be one of {d['responses']}")
        elif fields["Response"] == d["responses"][-1]:
            problems.append("Rick would not put the TWO name on it")
        if any(Path(name).stem == concept for name in d["signature"]["held"]):
            problems.append(f"{concept} is held in brand/defaults.json")
    if stage == "launch":
        if fields.get("Decision") not in DECISIONS:
            problems.append(f"Decision must be one of {sorted(DECISIONS)}")
        seen = fields.get("People who saw it", "")
        if fields.get("Decision") == "retire" and not re.fullmatch(COUNT, seen):
            problems.append("People who saw it must be one positive whole number before you retire it")
    return problems


def parity(root, skill):
    source = dict(re.findall(r"^(\d+)\. (.+)$", Path(skill).read_text(), re.M))
    kept = {str(r["id"]): r["rule"] for r in json.loads((root / "brand/rules.json").read_text())}
    return sorted((n for n in source.keys() | kept.keys() if source.get(n) != kept.get(n)), key=int)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="check the library against the defaults")
    p = sub.add_parser("logo", help="print the default logo file")
    p.add_argument("mark", nargs="?", choices=["Icon", "Logo"])
    p.add_argument("background", nargs="?", choices=["dark", "light"])
    p = sub.add_parser("match", help="check that SVG files carry Logo 1 or Icon 1")
    p.add_argument("svg", nargs="+", type=Path)
    p = sub.add_parser("sheet", help="print a review sheet with the concept's fixed answers")
    p.add_argument("concept")
    p = sub.add_parser("review", help="check a filled review sheet")
    p.add_argument("file", type=Path)
    p.add_argument("stage", choices=STAGES)
    p = sub.add_parser("parity", help="compare the rules word for word with a SKILL.md")
    p.add_argument("skill", type=Path)
    a = parser.parse_args()

    match a.command:
        case "check":
            return bool(check(ROOT))
        case "logo":
            print(logo(ROOT, a.mark, a.background).relative_to(ROOT))
        case "match":
            results = {f: carries_logo(f, icon_marks(ROOT)) for f in a.svg}
            for f, ok in results.items():
                print("PASS" if ok else "FAIL", f)
            return not all(results.values())
        case "sheet":
            print(sheet(ROOT, a.concept), end="")
        case "review":
            problems = review(ROOT, a.file.read_text(), a.stage)
            print("\n".join(problems) or f"Ready for {a.stage}")
            return bool(problems)
        case "parity":
            different = parity(ROOT, a.skill)
            print(f"Rules that differ: {different}" if different else "All rules match")
            return bool(different)


if __name__ == "__main__":
    sys.exit(main())
