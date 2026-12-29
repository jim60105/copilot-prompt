"""Inventory two local Git trees without executing code from either tree."""

import argparse
import ast
import json
import os
import re
import subprocess
import sys
import unicodedata
from decimal import Decimal
from pathlib import Path


def emit(**fields):
    print(json.dumps(fields, ensure_ascii=True, allow_nan=False))


def git(repo, *args):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0", LC_ALL="C")
    return subprocess.check_output(
        ["git", "--no-pager", "--no-replace-objects", "--no-lazy-fetch",
         "-C", str(repo), *args], env=env, stderr=subprocess.PIPE)


def unique_pairs(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj


def invalid_constant(_):
    raise ValueError("non-finite JSON number")


def structure(path, text):
    if path.endswith(".py"):
        return ast.dump(ast.parse(text, type_comments=True), include_attributes=False)
    # Tag numbers to distinguish true from 1; preserve array order.
    def number(raw):
        return ("number", Decimal(raw))
    return json.loads(text, object_pairs_hook=unique_pairs, parse_int=number,
                      parse_float=number, parse_constant=invalid_constant)


def inspect_blob(repo, mode, oid):
    if mode == "000000":
        return {"status": "absent"}, None
    if mode == "160000":
        return {"status": "gitlink"}, None
    size = int(git(repo, "cat-file", "-s", oid))
    if size > 524288:
        return {"status": "oversize", "bytes": size}, None
    data = git(repo, "cat-file", "blob", oid)
    if b"\0" in data:
        return {"status": "NUL"}, None
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return {"status": "non-UTF8"}, None
    marks = []
    count = 0
    for line, value in enumerate(text.split("\n"), 1):
        for char in value:
            if unicodedata.category(char) == "Cf" or char in "\u2028\u2029":
                count += 1
                if count <= 16:
                    marks.append([line, "U+%04X" % ord(char)])
    return {"status": "UTF8", "bytes": size, "marks": count, "first_marks": marks,
            "encoded_runs": sum(1 for _ in re.finditer(
                r"[A-Za-z0-9+/]{100,}|(?:\\x[\da-fA-F]{2}){3,}", text))}, text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("base")
    parser.add_argument("tip")
    parser.add_argument("--inspect", action="append", default=[], metavar="EXACT_PATH")
    args = parser.parse_args()
    repo = args.repo.resolve(strict=True)
    if git(repo, "rev-parse", "--show-prefix").strip(b"\n"):
        parser.error("use the repository root")
    base, tip = [git(repo, "rev-parse", "--verify", "--end-of-options",
                     rev + "^{commit}").decode("ascii").strip()
                 for rev in (args.base, args.tip)]
    emit(kind="scope", repo=str(repo), base=base, tip=tip)
    raw = git(repo, "diff-tree", "-r", "--raw", "-z", "--no-commit-id",
              "--no-abbrev", "--no-renames", "--no-relative", "--no-ext-diff",
              "--no-textconv", "--ignore-submodules=none", base, tip, "--")
    records = raw.split(b"\0")
    if records.pop() or len(records) % 2:
        raise ValueError("incomplete raw diff")
    pending = set(args.inspect)
    for index in range(0, len(records), 2):
        old, new, before, after, status = records[index][1:].decode("ascii").split()
        path = records[index + 1].decode("utf-8", "surrogateescape")
        row = dict(kind="change", path=path, status=status, modes=[old, new],
                   objects=[before, after])
        if path in pending:
            pending.remove(path)
            left, a = inspect_blob(repo, old, before)
            right, b = inspect_blob(repo, new, after)
            row["scan"] = [left, right]
            if (a is not None and b is not None and path.endswith((".json", ".py"))
                    and old.startswith("100") and new.startswith("100")):
                try:
                    row["structure_equal"] = structure(path, a) == structure(path, b)
                except (ValueError, SyntaxError, RecursionError, ArithmeticError) as exc:
                    row["parse_error"] = type(exc).__name__
        emit(**row)
    emit(kind="end", changed=len(records) // 2, unmatched=sorted(pending))
    return int(bool(pending))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as exc:
        sys.exit("Git failed: " + ascii(exc.stderr[:500]))
    except (OSError, ValueError) as exc:
        sys.exit("Incomplete inventory: " + ascii(str(exc)))
