"""Copy the allowlisted build outputs into a fresh directory for upload.

actions/upload-artifact follows symlinks, so a link in the build output would
upload whatever it points at. This refuses any symlink or outside path in the
output, copies only allowlisted names into an empty directory, then checks the
staged set. Exit 1 with one line per problem if anything is wrong.

This runs in the build job, after untrusted code, so it is a first line only:
the publish job validates the downloaded artifact against the same allowlist.
"""

import os
import shutil
import sys

from validate_artifacts import find_problems, is_allowed_name, unsafe_entries


def stage(source, destination, profile="build"):
    if not os.path.isdir(source) or os.path.islink(source):
        return [f"build output missing: {source}"]
    if os.path.lexists(destination) and (os.path.islink(destination) or os.listdir(destination)):
        return [f"staging directory not fresh: {destination}"]

    problems = unsafe_entries(source)
    if problems:
        return problems

    os.makedirs(destination, exist_ok=True)
    for name in sorted(os.listdir(source)):
        path = os.path.join(source, name)
        if is_allowed_name(name, profile) and os.path.isfile(path):
            shutil.copyfile(path, os.path.join(destination, name))
        else:
            print(f"::notice::not staged: {name}")
    return find_problems(destination, profile)


def main(argv):
    if len(argv) not in (3, 4):
        print("usage: stage_artifacts.py <build-output> <fresh-staging-directory> [build|map]", file=sys.stderr)
        return 2
    problems = stage(argv[1], argv[2], argv[3] if len(argv) == 4 else "build")
    for problem in problems:
        print(f"::error::{problem}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
