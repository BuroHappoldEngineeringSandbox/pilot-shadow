"""Read the installer's repository set and build configurations.

usage: fleet_repos.py <out.json> [<installer-ref>]

The set is the union of BHoM/BHoM_Installer IncludedRepos/*.txt (except the
two config files) at the given ref, default develop. Configurations per repo
are Release plus the Release* entries of altConfigs.txt and alphaConfigs.txt,
which is what the installer builds.
"""

import base64
import json
import sys

from github_api import request

INSTALLER = "BHoM/BHoM_Installer"
CONFIG_FILES = ("altConfigs.txt", "alphaConfigs.txt")


def parse_lines(text):
    lines = []
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            lines.append(line)
    return lines


def fleet_from_files(files):
    """files: {file name: text}. Returns repos (sorted), per-file membership and configs."""
    membership, configs = {}, {}
    for name, text in sorted(files.items()):
        if name in CONFIG_FILES:
            continue
        for repo in parse_lines(text):
            membership.setdefault(repo, []).append(name)
    for repo in membership:
        configs[repo] = ["Release"]
    unknown = []
    for name in CONFIG_FILES:
        for entry in parse_lines(files.get(name, "")):
            owner, repo, config = entry.split("/", 2)
            full = f"{owner}/{repo}"
            if not config.startswith("Release"):
                continue
            if full not in configs:
                unknown.append(entry)
                continue
            if config not in configs[full]:
                configs[full].append(config)
    return {
        "repos": sorted(membership),
        "membership": {r: membership[r] for r in sorted(membership)},
        "configs": {r: configs[r] for r in sorted(configs)},
        "configs_for_repos_outside_set": unknown,
    }


def main(argv):
    if len(argv) not in (2, 3):
        print(__doc__, file=sys.stderr)
        return 2
    fleet = read_fleet(argv[2] if len(argv) == 3 else "develop")
    with open(argv[1], "w", encoding="utf-8") as handle:
        json.dump(fleet, handle, indent=2)
    print(f"{len(fleet['repos'])} repos from {INSTALLER}@{fleet['installer']['sha'][:7]}")
    return 0


def read_fleet(ref):
    listing = request("GET", f"repos/{INSTALLER}/contents/IncludedRepos?ref={ref}")
    files = {}
    for entry in listing:
        if entry["type"] == "file" and entry["name"].endswith(".txt"):
            data = request("GET", f"repos/{INSTALLER}/contents/IncludedRepos/{entry['name']}?ref={ref}")
            files[entry["name"]] = base64.b64decode(data["content"]).decode("utf-8-sig")
    head = request("GET", f"repos/{INSTALLER}/commits/{ref}")["sha"]
    fleet = fleet_from_files(files)
    fleet["installer"] = {"repo": INSTALLER, "ref": ref, "sha": head, "files": sorted(files),
                          "lists": {name: parse_lines(text) for name, text in sorted(files.items())}}
    return fleet


if __name__ == "__main__":
    sys.exit(main(sys.argv))
