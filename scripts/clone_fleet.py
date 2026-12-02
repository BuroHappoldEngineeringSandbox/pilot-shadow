"""Shallow-clone the fleet, at develop or at given commits.

usage: clone_fleet.py <fleet.json|plan.json> <clones-dir>

With fleet.json ({"repos": [...]}) each repo is cloned at the tip of develop.
With a plan ({"repos": [{"repo": ..., "head": ...}]}) each is cloned at its
head, fetched by commit if develop has moved. Public repos only; no token.
Exit 1 if any clone fails, after trying them all.
"""

import concurrent.futures
import json
import os
import subprocess
import sys


def run(*args):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")


def clone(repo, head, clones):
    target = os.path.join(clones, repo.split("/", 1)[1])
    url = f"https://github.com/{repo}.git"
    result = run("git", "clone", "-q", "--depth", "1", "--single-branch", "--branch", "develop", url, target)
    if result.returncode != 0:
        return repo, f"clone failed: {result.stderr.strip()[-300:]}"
    if head:
        current = run("git", "-C", target, "rev-parse", "HEAD").stdout.strip()
        if current != head:
            fetch = run("git", "-C", target, "fetch", "-q", "--depth", "1", "origin", head)
            checkout = run("git", "-C", target, "checkout", "-q", head) if fetch.returncode == 0 else fetch
            if checkout.returncode != 0:
                return repo, f"could not check out {head}: {checkout.stderr.strip()[-300:]}"
    return repo, None


def main(argv):
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as handle:
        data = json.load(handle)
    wanted = []
    for r in data["repos"]:
        item = (r, None) if isinstance(r, str) else (r["repo"], r.get("head"))
        if item[0] not in {w[0] for w in wanted}:
            wanted.append(item)
    os.makedirs(argv[2], exist_ok=True)
    failures = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for repo, error in pool.map(lambda w: clone(w[0], w[1], argv[2]), wanted):
            if error:
                failures += 1
                print(f"::error::{repo}: {error}")
    print(f"{len(wanted) - failures} of {len(wanted)} cloned")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
