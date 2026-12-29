# -*- coding: utf-8 -*-
"""Parse every config file in an instance and report the ones that are malformed.

WHY THIS AND NOT A SERVER BOOT. A dedicated server cannot validate this pack's configs. Most
of them are CLIENT side - FancyMenu, Xaero, Jade, Iris, sodium-extra - and a headless server
never reads them. It cannot even start with the rendering stack installed: Sodium runs an
LWJGL check at the transformation-service layer and dies with NoClassDefFoundError before mod
loading begins. So the honest check for "did copying configs break anything" is to parse them.

A malformed config is the failure mode that actually hard-stops a launch. A config with
wrong-but-valid values only changes behaviour, and no static check can catch that.

THE PARSERS HAVE TO BE REAL, or the report is noise. Two earlier attempts produced pure
false positives:

  * json.loads on .json5 flagged eight files for unquoted keys and trailing commas, both of
    which are legal JSON5.
  * masking-free regex transforms then flagged all eleven dreamdisplays lang files, because
    the line `"displayListEntry": "... Owner: {1}, Location: [{2}...], URL: {5}"` contains
    ", Location:" INSIDE a string value and the bare-key regex rewrote it.

So string literals are masked out before any transform runs. A checker that invents failures
is worse than no checker at all.

    python validate_configs.py "Cobblemon NeoForge"
    python validate_configs.py                        # every instance
"""
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

try:
    import tomllib
except ImportError:
    tomllib = None

PRISM = os.path.expandvars(os.path.join("%APPDATA%", "PrismLauncher", "instances"))
EXTS = (".json", ".jsonc", ".json5", ".toml", ".properties", ".cfg")
MARK = "␄LIT%d␄"
MARK_RE = re.compile("␄LIT(\\d+)␄")


def json5_to_json(text):
    """Strip comments, quote bare keys, drop trailing commas - outside strings only."""
    lits = []
    out = []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c == '"' or c == "'":
            quote = c
            j = i + 1
            esc = False
            while j < n:
                if esc:
                    esc = False
                elif text[j] == "\\":
                    esc = True
                elif text[j] == quote:
                    break
                j += 1
            body = text[i + 1:j]
            if quote == "'":
                body = body.replace('"', '\\"')
            lits.append('"' + body + '"')
            out.append(MARK % (len(lits) - 1))
            i = j + 1
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] != "\n":
                i += 1
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "*":
            k = text.find("*/", i + 2)
            i = n if k < 0 else k + 2
            continue
        out.append(c)
        i += 1
    s = "".join(out)
    s = re.sub(r",(\s*[}\]])", r"\1", s)
    s = re.sub(r"([{,]\s*)([A-Za-z_$][\w$\-]*)(\s*:)", r'\1"\2"\3', s)
    return MARK_RE.sub(lambda m: lits[int(m.group(1))], s)


def check(path):
    """None if the file parses, else a short reason."""
    low = path.lower()
    try:
        raw = io.open(path, encoding="utf-8-sig", errors="strict").read()
    except UnicodeDecodeError:
        return None                        # binary-ish, not ours to judge
    if not raw.strip():
        return "empty file"
    try:
        if low.endswith((".json", ".jsonc", ".json5")):
            json.loads(json5_to_json(raw))
        elif low.endswith(".toml"):
            if tomllib:
                tomllib.loads(raw)
        elif low.endswith((".properties", ".cfg")):
            # A .cfg is not always key=value. Placebo/Apotheosis use a BRACE-BLOCK format -
            # `general {` ... `}` - which is valid for those mods and flagged 55 files as
            # malformed across the instances before this was handled. Treat brace structure
            # as legitimate and only fault a line that is neither.
            depth, in_list = 0, False
            for ln in raw.split("\n"):
                ln = ln.strip()
                if not ln or ln[0] in "#![" or ln.startswith("//"):
                    continue
                # Forge's old LIST syntax: `S:someList <` then bare entries then `>`.
                # Entries are values, not key=value, and flagged 10 more files as malformed.
                if in_list:
                    if ln == ">":
                        in_list = False
                    continue
                if ln.endswith("<"):
                    in_list = True
                    continue
                if ln.endswith("{"):
                    depth += 1
                    continue
                if ln in ("}", "},"):
                    depth -= 1
                    continue
                if "=" not in ln and ":" not in ln:
                    return "line without separator: " + ln[:48]
            if depth != 0:
                return "unbalanced braces (depth %d at end)" % depth
    except Exception as ex:
        return str(ex)[:90]
    return None


def main():
    want = [a for a in sys.argv[1:] if not a.startswith("--")]
    insts = want or sorted(d for d in os.listdir(PRISM)
                           if os.path.isdir(os.path.join(PRISM, d, "minecraft", "config")))
    grand = 0
    for inst in insts:
        root = os.path.join(PRISM, inst, "minecraft", "config")
        if not os.path.isdir(root):
            print("%-24s no config dir" % inst)
            continue
        bad, total = [], 0
        for dirpath, _, files in os.walk(root):
            for f in files:
                if not f.lower().endswith(EXTS):
                    continue
                p = os.path.join(dirpath, f)
                total += 1
                why = check(p)
                if why:
                    bad.append((os.path.relpath(p, root), why))
        grand += len(bad)
        print("%-24s %4d parsed, %d malformed" % (inst, total, len(bad)))
        for rel, why in bad:
            print("      %-48s %s" % (rel[:48], why))
    print("\n%d malformed config file(s) in total" % grand)
    return 1 if grand else 0


if __name__ == "__main__":
    raise SystemExit(main())
