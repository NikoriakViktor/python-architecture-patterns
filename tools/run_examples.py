"""Check Markdown examples in isolated processes, optionally including py excerpts."""
import argparse
import collections
import concurrent.futures as cf
import os
import pathlib
import re
import subprocess
import sys
import tempfile


def blocks(p):
    out = []
    fence = None
    for line in p.read_text(encoding="utf-8").splitlines():
        if fence is None:
            match = re.match(r"(\s*)(`{3,})(\w*)", line)
            if match:
                indent, fence, kind = match.groups()
                lines = []
        elif line.strip() == fence:
            out.append((kind, "\n".join(lines)))
            fence = None
        else:
            lines.append(line.removeprefix(indent))
    return out


def norm(s):
    return "\n".join(line.rstrip() for line in s.strip().splitlines())


def run(code, want, prefix=""):
    with tempfile.TemporaryDirectory() as d:
        script = pathlib.Path(d, "main_example.py")
        if prefix:
            # Keep the state, but exclude earlier output from this comparison.
            code = prefix + '\nprint("__BOOK_BLOCK__")\n' + code
        script.write_text(code, encoding="utf-8")
        env = dict(os.environ, TMPDIR=d, TEMP=d, TMP=d, PYTHONUTF8="1")
        try:
            result = subprocess.run(
                [sys.executable, script.name], cwd=d, capture_output=True,
                text=True, encoding="utf-8", timeout=60, env=env,
            )
        except subprocess.TimeoutExpired:
            return "timeout"
        if result.returncode:
            return f"exit {result.returncode} {result.stderr[-900:]}"
        output = result.stdout
        if prefix:
            _, marker, output = output.partition("__BOOK_BLOCK__\n")
            if not marker:
                return "setup stopped before the example"
        if want is not None and norm(output) != norm(want):
            return f"expected {want[:400]!r}, got {output[:400]!r}"
        return None


def page(path, extended=False):
    items = blocks(path)
    previous = []
    for i, (kind, code) in enumerate(items):
        if kind != "python" and not (extended and kind == "py"):
            continue
        want = None
        if i + 1 < len(items) and items[i + 1][0] == "text":
            want = items[i + 1][1]
        prefix = "\n".join(previous)
        if kind == "python":
            error = run(code, want)
            if error and prefix:
                retry = run(code, want, prefix)
                error = f"{error}\nwith earlier blocks: {retry}" if retry else None
            previous.append(code)
        else:
            from example_context import prepare
            code, setup = prepare(path.name.split(".")[0], code, prefix, items)
            error = run(code, want, setup)
        yield path, i, kind, error


def check(args):
    return list(page(*args))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docs", type=pathlib.Path)
    parser.add_argument("--extended", action="store_true", help="include py blocks with optional dependencies")
    args = parser.parse_args()
    pages = sorted(args.docs.rglob("*.md"))
    counts = collections.Counter()
    failed = 0
    with cf.ThreadPoolExecutor(5) as pool:
        for results in pool.map(check, ((p, args.extended) for p in pages)):
            for path, i, kind, error in results:
                counts[kind] += 1
                if error:
                    failed += 1
                    print(path, "block", i, error, flush=True)
    print(dict(counts), "failed", failed)
    sys.exit(1 if failed or not counts["python"] or (args.extended and not counts["py"]) else 0)
