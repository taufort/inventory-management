#!/usr/bin/env python3
"""Mechanical inventory of Vue single-file components, used as evidence by the
vue-component-analysis skill.

Reads the .vue and .js files under the given paths (default: client/src).
Writes nothing, runs nothing, makes no network call. Prints, on stdout:
  1. per .vue file: line counts per block, script style, imported composables
     and child components;
  2. template signals with line numbers (v-for without :key, index used as key,
     v-if on the same tag as v-for, deep watchers);
  3. blocks of near-identical code found in two places or more.

The output is a list of leads, never findings: every lead must be confirmed by
reading the code. Usage: python3 inventory.py [path ...] [--window N]
Exit codes: 0 ok, 2 usage error (path not found).
"""
import argparse
import hashlib
import re
import sys
from collections import defaultdict
from pathlib import Path

BLOCK_RE = re.compile(r"^<(template|script|style)\b[^>]*>", re.IGNORECASE)
IMPORT_RE = re.compile(r"""import\s+(?:\{([^}]*)\}|(\w+))\s+from\s+['"]([^'"]+)['"]""")
VFOR_RE = re.compile(r"\bv-for\s*=\s*\"([^\"]*)\"")
INDEX_KEY_RE = re.compile(r":key\s*=\s*\"\s*(index|idx|i)\s*\"")
# Lines too generic to signal duplication on their own.
TRIVIAL_RE = re.compile(r"^[\s{}()\[\];,]*$|^(</?\w+>|return|else|\}\s*else\s*\{|//.*|/\*.*|\*.*)$")


def iter_files(paths):
    for raw in paths:
        p = Path(raw)
        if not p.exists():
            print(f"error: path not found: {raw}", file=sys.stderr)
            sys.exit(2)
        if p.is_file():
            yield p
        else:
            for f in sorted(p.rglob("*")):
                if f.suffix in (".vue", ".js") and "node_modules" not in f.parts:
                    yield f


def block_counts(lines):
    """Count lines per top-level SFC block."""
    counts = defaultdict(int)
    current = None
    for line in lines:
        m = BLOCK_RE.match(line)
        if m and current is None:
            current = m.group(1).lower()
            continue
        if current and line.strip().lower() == f"</{current}>":
            current = None
            continue
        if current:
            counts[current] += 1
    return counts


def script_style(text):
    """Which API style the component uses."""
    if re.search(r"<script\b[^>]*\bsetup\b", text):
        return "script setup"
    if re.search(r"\bsetup\s*\(", text):
        return "setup()"
    return "options API" if "<script" in text else "no script"


def imports(text):
    composables, components = [], []
    for named, default, source in IMPORT_RE.findall(text):
        if source.endswith(".vue"):
            components.append(default or named.strip())
        elif "composables" in source:
            composables.extend(n.strip() for n in (named or default).split(",") if n.strip())
    return composables, components


def template_signals(lines):
    """Leads from the template and watchers, as (line_number, message)."""
    signals = []
    for n, line in enumerate(lines, 1):
        vfor = VFOR_RE.search(line)
        if vfor:
            # A tag can span several lines: look at the next few for :key.
            tag = " ".join(lines[n - 1:n + 4])
            tag = tag.split(">", 1)[0]
            if ":key" not in tag and "v-bind:key" not in tag:
                signals.append((n, f'v-for without :key nearby: v-for="{vfor.group(1)}"'))
            elif INDEX_KEY_RE.search(tag):
                signals.append((n, "index used as :key"))
            if re.search(r"\bv-if\s*=", tag):
                signals.append((n, "v-if on the same element as v-for"))
        if re.search(r"\bdeep\s*:\s*true", line):
            signals.append((n, "deep watcher"))
    return signals


def normalize(line):
    return re.sub(r"\s+", " ", line.strip())


def duplicates(files_lines, window):
    """Find runs of `window` meaningful lines that occur in two places or more."""
    seen = defaultdict(list)  # hash -> [(file, first_line_number)]
    for path, lines in files_lines.items():
        meaningful = [(n, normalize(l)) for n, l in enumerate(lines, 1)
                      if len(normalize(l)) >= 12 and not TRIVIAL_RE.match(normalize(l))]
        for i in range(len(meaningful) - window + 1):
            chunk = meaningful[i:i + window]
            digest = hashlib.sha1("\n".join(t for _, t in chunk).encode()).hexdigest()
            seen[digest].append((path, chunk[0][0], chunk[-1][0]))
    # Merge overlapping windows of the same pair of places into one range.
    groups = defaultdict(list)
    for occ in seen.values():
        if len(occ) < 2:
            continue
        key = tuple(sorted({str(p) for p, _, _ in occ}))
        groups[key].append(occ)
    results = []
    for key, occs in groups.items():
        occs.sort(key=lambda o: (str(o[0][0]), o[0][1]))
        merged = []
        for occ in occs:
            if merged and all(
                str(a[0]) == str(b[0]) and b[1] <= a[2] + 1
                for a, b in zip(merged[-1], occ)
            ) and len(merged[-1]) == len(occ):
                merged[-1] = [(a[0], a[1], max(a[2], b[2])) for a, b in zip(merged[-1], occ)]
            else:
                merged.append(list(occ))
        results.extend(merged)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("paths", nargs="*", default=["client/src"])
    parser.add_argument("--window", type=int, default=6,
                        help="minimum run of meaningful identical lines (default 6)")
    args = parser.parse_args()

    files_lines = {f: f.read_text(encoding="utf-8").splitlines() for f in iter_files(args.paths)}

    print("## Components")
    for path, lines in files_lines.items():
        if path.suffix != ".vue":
            continue
        c = block_counts(lines)
        text = "\n".join(lines)
        composables, components = imports(text)
        print(f"- {path}: {len(lines)} lines (template {c['template']}, script {c['script']}, "
              f"style {c['style']}); {script_style(text)}; composables: {', '.join(composables) or '-'}; "
              f"child components: {', '.join(components) or '-'}")

    print("\n## Template and watcher leads")
    any_signal = False
    for path, lines in files_lines.items():
        if path.suffix != ".vue":
            continue
        for n, msg in template_signals(lines):
            any_signal = True
            print(f"- {path}:{n}: {msg}")
    if not any_signal:
        print("- none")

    print(f"\n## Duplicated blocks (>= {args.window} meaningful identical lines)")
    dups = duplicates(files_lines, args.window)
    if not dups:
        print("- none")
    for occ in sorted(dups, key=lambda o: -(o[0][2] - o[0][1])):
        print("- " + " | ".join(f"{p}:{a}-{b}" for p, a, b in occ))


if __name__ == "__main__":
    main()
