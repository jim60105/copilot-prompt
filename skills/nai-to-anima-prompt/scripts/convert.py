#!/usr/bin/env python3
"""Convert a NovelAI (NAI) Diffusion prompt into SD-WebUI tag syntax for Anima.

The script handles the deterministic, error-prone part of the conversion:
weight arithmetic, escaping, artist prefixes, multi-character splitting and
NAI-only tag classification. It does NOT write the natural-language part;
the agent composes that from the JSON this script prints.

Usage:
    convert.py [--negative TEXT] [PROMPT]          # PROMPT or stdin
    convert.py --metadata FILE                     # NAI image metadata JSON

Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys

BRACE_FACTOR = 1.05

# Tags NAI appends through its "Add Quality Tags" toggle or uses as quality
# boosters. The Anima quality template replaces them, so they are dropped.
NAI_QUALITY_TAGS = {
    "masterpiece",
    "best quality",
    "amazing quality",
    "great quality",
    "good quality",
    "normal quality",
    "very aesthetic",
    "aesthetic",
    "no text",
    "location",
    "absurdres",
}

# NAI-specific meta tags that are not Danbooru tags. The agent rewrites the
# meaningful ones as natural language (see references/anima.md).
NAI_META_TAGS = {
    "low complexity",
    "medium complexity",
    "high complexity",
    "ultra complexity",
    "depthness",
    "attractive male",
    "has alpha",
    "alpha transparency",
    "meta:novel era",
    "meta:golden era",
    "visual novel art",
    "visual novel bg",
    "visual novel cg",
    "visual novel chibi",
    "visual novel sprite",
}

# NAI rating tags -> Anima safety tags.
RATING_MAP = {
    "rating:general": "safe",
    "rating:safe": "safe",
    "rating:sensitive": "sensitive",
    "rating:questionable": "nsfw",
    "rating:explicit": "explicit",
}

# Words NAI character prompts open with; the base prompt's count tag
# (1girl, 2boys, ...) already carries this information in Danbooru style.
CHARACTER_GENDER_WORDS = {"girl", "boy", "woman", "man", "other", "1girl", "1boy", "1other"}

# Category prefixes NAI can put in front of a Danbooru tag ("count:1girl",
# "character:frieren"). Anima expects the bare tag. artist:, rating: and
# meta: are handled separately because they change the tag itself.
NAMESPACE_PREFIXES = {"count", "character", "copyright", "series", "general", "franchise"}
NAMESPACE_RE = re.compile(r"^([a-z]+):\s*(\S.*)$", re.IGNORECASE)

# NAI year tags ("year 2025") steer recency the way quality tags steer
# polish, so they are dropped together with the quality presets.
YEAR_TAG_RE = re.compile(r"^year\s+\d{4}$", re.IGNORECASE)

INTERACTION_RE = re.compile(r"^(source|target|mutual)#\s*(.+)$", re.IGNORECASE)
WEIGHT_OPEN_RE = re.compile(r"(-?\d*\.?\d+)::")
TEXT_BLOCK_RE = re.compile(r"(?:^|,)\s*Text:\s*(.*)$", re.DOTALL)


def fmt_weight(w: float) -> str:
    s = f"{w:.2f}".rstrip("0").rstrip(".")
    return s or "0"


def normalize_tag(raw: str) -> str:
    tag = " ".join(raw.split())
    # Underscore between two letters is a word separator (blue_eyes); keep it
    # elsewhere so score_7, ^_^ and >_< survive.
    tag = re.sub(r"(?<=[A-Za-z])_(?=[A-Za-z])", " ", tag)
    return tag


def escape_parens(tag: str) -> str:
    return re.sub(r"(?<!\\)([()])", r"\\\1", tag)


def tokenize(section: str) -> list[tuple[str, float]]:
    """Split one NAI prompt section into (raw_tag, effective_weight) pairs."""
    out: list[tuple[str, float]] = []
    brace_stack: list[float] = []  # multipliers from {} and []
    explicit: float | None = None  # active n:: weight
    buf: list[str] = []
    buf_weights: list[float] = []  # weight at each non-space char of buf

    def current() -> float:
        w = explicit if explicit is not None else 1.0
        for m in brace_stack:
            w *= m
        return w

    def flush() -> None:
        text = "".join(buf).strip()
        if text:
            # A tag takes the strongest emphasis applied to any of its chars;
            # in practice NAI users wrap whole tags, so this is the tag weight.
            weight = max(buf_weights, key=lambda x: abs(x - 1.0)) if buf_weights else 1.0
            out.append((text, weight))
        buf.clear()
        buf_weights.clear()

    i = 0
    n = len(section)
    while i < n:
        ch = section[i]
        if ch == "\\" and i + 1 < n:
            buf.append(section[i : i + 2])
            buf_weights.append(current())
            i += 2
            continue
        if section.startswith("::", i):
            # Closing an explicit weight segment.
            flush()
            explicit = None
            i += 2
            continue
        m = WEIGHT_OPEN_RE.match(section, i)
        if m and (i == 0 or not section[i - 1].isalnum()) and "".join(buf).strip() == "":
            flush()
            explicit = float(m.group(1))
            i = m.end()
            continue
        if ch == "{":
            brace_stack.append(BRACE_FACTOR)
        elif ch == "[":
            brace_stack.append(1 / BRACE_FACTOR)
        elif ch in "}]":
            if brace_stack:
                brace_stack.pop()
        elif ch == ",":
            flush()
        else:
            buf.append(ch)
            if not ch.isspace():
                buf_weights.append(current())
        i += 1
    flush()
    return out


def split_text_block(section: str) -> tuple[str, str | None]:
    m = TEXT_BLOCK_RE.search(section)
    if not m:
        return section, None
    return section[: m.start()], m.group(1).strip() or None


def convert_section(section: str, is_character: bool, char_index: int | None, report: dict) -> dict:
    section, text = split_text_block(section)
    if text:
        report["text_in_image"].append(text)
    tags: list[str] = []
    char_tags: list[str] = []
    for raw, weight in tokenize(section):
        tag = normalize_tag(raw)
        if not tag:
            continue
        nm = NAMESPACE_RE.match(tag)
        if nm and nm.group(1).lower() in NAMESPACE_PREFIXES:
            report["stripped_prefixes"].append(tag)
            tag = nm.group(2).strip()
        low = tag.lower()
        if low in NAI_QUALITY_TAGS or YEAR_TAG_RE.match(low):
            report["dropped_quality"].append(tag)
            continue
        if low in NAI_META_TAGS:
            report["nai_meta"].append(tag)
            continue
        if low in RATING_MAP:
            report["rating"] = RATING_MAP[low]
            continue
        if low.startswith("rating:"):
            report["unmapped"].append(tag)
            continue
        im = INTERACTION_RE.match(tag)
        if im:
            role, action = im.group(1).lower(), im.group(2).strip()
            report["interactions"].append({"character": char_index, "role": role, "action": action})
            tag = action
        if low.startswith("artist:"):
            tag = "@" + tag.split(":", 1)[1].strip()
        if is_character and low in CHARACTER_GENDER_WORDS:
            char_tags.append(tag)
            continue
        if abs(weight) < 1e-9:
            report["dropped_zero_weight"].append(tag)
            continue
        esc = escape_parens(tag)
        if weight < 0:
            mag = abs(weight)
            report["negative_from_weights"].append(esc if abs(mag - 1) < 0.005 else f"({esc}:{fmt_weight(mag)})")
            continue
        rendered = esc if abs(weight - 1) < 0.005 else f"({esc}:{fmt_weight(weight)})"
        tags.append(rendered)
        char_tags.append(rendered)
    return {"tags": tags, "character_tags": char_tags}


def bare_tag(rendered: str) -> str:
    m = re.fullmatch(r"\((.*):-?[\d.]+\)", rendered)
    return (m.group(1) if m else rendered).lower()


def dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out = []
    for it in items:
        key = it.lower()
        if key not in seen:
            seen.add(key)
            out.append(it)
    return out


def describe_center(x: float, y: float) -> str:
    h = "left" if x < 0.4 else "right" if x > 0.6 else "center"
    v = "top" if y < 0.4 else "bottom" if y > 0.6 else "middle"
    return f"{v} {h}" if v != "middle" else (h if h != "center" else "center")


def convert(base: str, characters: list[dict], negative: str, char_negatives: list[str]) -> dict:
    report: dict = {
        "dropped_quality": [],
        "nai_meta": [],
        "rating": None,
        "unmapped": [],
        "interactions": [],
        "text_in_image": [],
        "negative_from_weights": [],
        "dropped_zero_weight": [],
        "stripped_prefixes": [],
    }
    base_res = convert_section(base, False, None, report)
    merged = list(base_res["tags"])
    chars_out = []
    for idx, ch in enumerate(characters, start=1):
        res = convert_section(ch["prompt"], True, idx, report)
        merged.extend(res["tags"])
        entry = {"index": idx, "tags": res["character_tags"]}
        if ch.get("position"):
            entry["position"] = ch["position"]
        chars_out.append(entry)

    neg_tags: list[str] = []
    for neg_src in [negative, *char_negatives]:
        if not neg_src.strip():
            continue
        neg_report = {k: ([] if isinstance(v, list) else v) for k, v in report.items()}
        res = convert_section(neg_src, False, None, neg_report)
        neg_tags.extend(res["tags"])
        # Quality words in UC (e.g. "bad quality") are not in the drop list,
        # so they pass through; meta tags in UC are kept as-is.
        neg_tags.extend(neg_report["nai_meta"])

    pos_merged = dedupe(merged)
    neg_from_w = dedupe(report.pop("negative_from_weights"))
    # A concept can be negative for one character and positive for another
    # (character 1 wears glasses, character 2 has -1::glasses::). SD-WebUI has
    # a single global negative prompt, so keep the positive tag and let the
    # natural-language part say which character lacks it.
    pos_bare = {bare_tag(t) for t in pos_merged}
    conflicts = [t for t in neg_from_w if bare_tag(t) in pos_bare]
    neg_from_w = [t for t in neg_from_w if t not in conflicts]
    report["conflicts"] = [bare_tag(t) for t in conflicts]
    return {
        "positive_tags": pos_merged,
        "characters": chars_out,
        "negative_tags": dedupe(neg_from_w + neg_tags),
        "negative_from_weights": neg_from_w,
        **report,
        "dropped_quality": dedupe(report["dropped_quality"]),
        "nai_meta": dedupe(report["nai_meta"]),
        "stripped_prefixes": dedupe(report["stripped_prefixes"]),
    }


def from_metadata(meta: dict) -> tuple[str, list[dict], str, list[str]]:
    # NAI stores generation params in the PNG "Comment" chunk; accept either
    # the full chunk or the inner object.
    if "Comment" in meta and isinstance(meta["Comment"], str):
        meta = json.loads(meta["Comment"])
    v4 = meta.get("v4_prompt") or {}
    caption = v4.get("caption") or {}
    base = caption.get("base_caption") or meta.get("prompt", "")
    use_coords = v4.get("use_coords", True)
    chars = []
    for c in caption.get("char_captions") or []:
        entry = {"prompt": c.get("char_caption", "")}
        centers = c.get("centers") or []
        if use_coords and centers:
            entry["position"] = describe_center(centers[0].get("x", 0.5), centers[0].get("y", 0.5))
        chars.append(entry)
    v4n = (meta.get("v4_negative_prompt") or {}).get("caption") or {}
    neg = v4n.get("base_caption") or meta.get("uc", "")
    char_negs = [c.get("char_caption", "") for c in v4n.get("char_captions") or []]
    return base, chars, neg, char_negs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompt", nargs="?", help="NAI positive prompt; '|' separates base and character prompts. Reads stdin if omitted.")
    ap.add_argument("--negative", default="", help="NAI Undesired Content (negative prompt)")
    ap.add_argument("--metadata", help="Path to NAI image metadata JSON (Comment chunk or its inner object)")
    args = ap.parse_args()

    if args.metadata:
        with open(args.metadata, encoding="utf-8") as f:
            base, chars, neg, char_negs = from_metadata(json.load(f))
        if args.negative:
            neg = ", ".join(x for x in [neg, args.negative] if x)
    else:
        prompt = args.prompt if args.prompt is not None else sys.stdin.read()
        parts = [p for p in prompt.split("|")]
        base = parts[0]
        chars = [{"prompt": p} for p in parts[1:] if p.strip()]
        neg, char_negs = args.negative, []

    result = convert(base, chars, neg, char_negs)
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
