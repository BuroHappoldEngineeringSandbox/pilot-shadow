"""Commit files to a branch in one commit through the Git Data API.

usage: commit_files.py <branch> <message> <repo-path>=<local-path> [...]

Needs GH_TOKEN with contents: write and REPO (owner/name). The ref update is
not forced, so a concurrent push makes it fail with 422; the commit is then
rebuilt on the new head, up to ATTEMPTS times. No git credentials are written.
"""

import base64
import os
import sys
import time

from github_api import ApiError, request

ATTEMPTS = 5


def commit(repo, branch, message, files):
    blobs = {}
    for path, local in files.items():
        with open(local, "rb") as handle:
            content = base64.b64encode(handle.read()).decode()
        blobs[path] = request("POST", f"repos/{repo}/git/blobs", {"content": content, "encoding": "base64"})["sha"]
    for attempt in range(1, ATTEMPTS + 1):
        head = request("GET", f"repos/{repo}/git/ref/heads/{branch}")["object"]["sha"]
        base_tree = request("GET", f"repos/{repo}/git/commits/{head}")["tree"]["sha"]
        tree = request("POST", f"repos/{repo}/git/trees", {
            "base_tree": base_tree,
            "tree": [{"path": p, "mode": "100644", "type": "blob", "sha": s} for p, s in sorted(blobs.items())],
        })["sha"]
        if tree == base_tree:
            print(f"no change to commit on {branch}")
            return head
        new = request("POST", f"repos/{repo}/git/commits", {"message": message, "tree": tree, "parents": [head]})["sha"]
        try:
            request("PATCH", f"repos/{repo}/git/refs/heads/{branch}", {"sha": new, "force": False})
            print(f"committed {new[:7]} to {branch}")
            return new
        except ApiError as error:
            if error.status != 422 or attempt == ATTEMPTS:
                raise
            print(f"::warning::{branch} moved, rebuilding the commit (attempt {attempt})")
            time.sleep(attempt)
    raise AssertionError("unreachable")


def main(argv):
    if len(argv) < 4 or any("=" not in a for a in argv[3:]):
        print(__doc__, file=sys.stderr)
        return 2
    files = dict(a.split("=", 1) for a in argv[3:])
    commit(os.environ["REPO"], argv[1], argv[2], files)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
