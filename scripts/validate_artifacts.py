"""Check build output against the allowlist before the publish job uses it.

Build jobs run untrusted code, so everything they hand on is data to be checked,
never run or imported. Exit 1 with one line per problem if anything is wrong.

The allowlist is a flat directory holding only:
- results.json: one entry or a list, each with a valid "module" name
- <module>.zip: one per module in results.json that produced output
- hashes.sha256: "<sha256>  <module>.zip" for every zip, required when any zip exists
"""

import hashlib
import json
import os
import re
import sys

MODULE_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")
RESULTS = "results.json"
HASHES = "hashes.sha256"
ZIP_SUFFIX = ".zip"


def is_allowed_name(name):
    if name in (RESULTS, HASHES):
        return True
    return name.endswith(ZIP_SUFFIX) and bool(MODULE_NAME.match(name[:-len(ZIP_SUFFIX)]))


def unsafe_entries(root):
    """Symlinks and paths resolving outside root, anywhere under it."""
    problems = []
    real_root = os.path.realpath(root)
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        for name in dirnames + filenames:
            path = os.path.join(dirpath, name)
            relative = os.path.relpath(path, root)
            if os.path.islink(path):
                problems.append(f"symlink: {relative} -> {os.readlink(path)}")
            elif os.path.commonpath([real_root, os.path.realpath(path)]) != real_root:
                problems.append(f"resolves outside the output: {relative}")
    return problems


def find_problems(root):
    if not os.path.isdir(root) or os.path.islink(root):
        return [f"artifact directory missing: {root}"]

    problems = unsafe_entries(root)
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        for name in dirnames + filenames:
            path = os.path.join(dirpath, name)
            relative = os.path.relpath(path, root)
            if os.path.islink(path):
                continue
            if dirpath != root or not is_allowed_name(name):
                problems.append(f"unexpected entry: {relative}")
            elif not os.path.isfile(path):
                problems.append(f"not a regular file: {relative}")

    if problems:
        return problems

    modules, results_problems = _check_results(os.path.join(root, RESULTS))
    problems.extend(results_problems)
    zips = sorted(n for n in os.listdir(root) if n.endswith(ZIP_SUFFIX))
    for name in zips:
        if name[:-len(ZIP_SUFFIX)] not in modules:
            problems.append(f"zip for a module not in results.json: {name}")
    problems.extend(_check_hashes(root, zips))
    return problems


def _check_results(path):
    if not os.path.isfile(path):
        return set(), ["results.json missing"]
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as error:
        return set(), [f"results.json unreadable: {error}"]
    entries = data if isinstance(data, list) else [data]
    modules, problems = set(), []
    for entry in entries:
        module = entry.get("module") if isinstance(entry, dict) else None
        if isinstance(module, str) and MODULE_NAME.match(module):
            modules.add(module)
        else:
            problems.append(f"invalid module name in results.json: {module!r}")
    return modules, problems


def _check_hashes(root, zips):
    path = os.path.join(root, HASHES)
    if not os.path.isfile(path):
        return ["hashes.sha256 missing"] if zips else []
    problems, listed = [], {}
    with open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            parts = line.rstrip("\n").split("  ")
            if len(parts) != 2 or not re.fullmatch(r"[0-9a-f]{64}", parts[0]) or parts[1] not in zips:
                problems.append(f"hashes.sha256 line {number} malformed or names no zip present")
                continue
            listed[parts[1]] = parts[0]
    for name in zips:
        if name not in listed:
            problems.append(f"zip missing from hashes.sha256: {name}")
        elif _sha256(os.path.join(root, name)) != listed[name]:
            problems.append(f"hash mismatch: {name}")
    return problems


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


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
