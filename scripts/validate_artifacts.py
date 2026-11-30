"""Reject build output that could reach outside its download directory.

Build jobs run untrusted code, so everything they hand on is data to be checked,
never run or imported. Exit 1 with one line per problem if anything is wrong.
"""

import json
import os
import re
import sys

MODULE_NAME = re.compile(r"^[A-Za-z0-9_.-]+$")


def find_problems(root):
    problems = []
    real_root = os.path.realpath(root)
    if not os.path.isdir(real_root):
        return [f"artifact directory missing: {root}"]

    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        for name in dirnames + filenames:
            path = os.path.join(dirpath, name)
            relative = os.path.relpath(path, root)
            if os.path.islink(path):
                problems.append(f"symlink: {relative} -> {os.readlink(path)}")
                continue
            resolved = os.path.realpath(path)
            if os.path.commonpath([real_root, resolved]) != real_root:
                problems.append(f"resolves outside the artifact: {relative}")
                continue
            if name in filenames and not os.path.isfile(path):
                problems.append(f"not a regular file: {relative}")

    results = os.path.join(root, "results.json")
    if os.path.isfile(results) and not os.path.islink(results):
        problems.extend(_check_results(results))
    elif not problems:
        problems.append("results.json missing")
    return problems


def _check_results(path):
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as error:
        return [f"results.json unreadable: {error}"]
    entries = data if isinstance(data, list) else [data]
    problems = []
    for entry in entries:
        module = entry.get("module") if isinstance(entry, dict) else None
        if not isinstance(module, str) or not MODULE_NAME.match(module):
            problems.append(f"invalid module name in results.json: {module!r}")
    return problems


def main(argv):
    if len(argv) != 2:
        print("usage: validate_artifacts.py <artifact-directory>", file=sys.stderr)
        return 2
    problems = find_problems(argv[1])
    for problem in problems:
        print(f"::error::{problem}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
