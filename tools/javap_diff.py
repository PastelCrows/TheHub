# -*- coding: utf-8 -*-
"""Diff two javap disassemblies ignoring bytecode offsets and constant-pool indices.

A single inserted instruction renumbers every offset after it, so a raw diff of `javap -c`
output shows hundreds of changed lines for a one-line change. mega_showdown's NewMove looked
like 88 changed lines that way; nearly all of it was renumbering.

Normalising to "opcode + operand comment" makes the real insertions and deletions visible.

    python javap_diff.py A.txt B.txt
"""
import difflib
import io
import re
import sys


def norm(path):
    out = []
    for ln in io.open(path, encoding="utf-8", errors="replace"):
        s = ln.rstrip()
        m = re.match(r"^\s*(\d+): (.*)$", s)
        if not m:
            out.append(s.strip())
            continue
        body = m.group(2)
        body = re.sub(r"#\d+", "#", body)            # constant-pool indices shift too
        body = re.sub(r"\s+", " ", body).strip()
        # jump targets are offsets; keep the opcode, drop the number
        body = re.sub(r"^(goto|if\w+|jsr)\s+\d+$", r"\1 <t>", body)
        out.append(body)
    return out


def main():
    a, b = norm(sys.argv[1]), norm(sys.argv[2])
    diff = [l for l in difflib.unified_diff(a, b, "upstream", "kewz", n=3, lineterm="")
            if not l.startswith(("---", "+++", "@@"))]
    changed = [l for l in diff if l[:1] in "+-"]
    print("normalised: %d real changed lines (%d upstream, %d kewz)"
          % (len(changed), len(a), len(b)))
    for l in diff:
        print("  " + l)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
