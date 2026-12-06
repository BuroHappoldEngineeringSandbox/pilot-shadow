"""Series detection (pilot-plan section 5.3): detection and reporting only.

Two groupings, neither with a ground truth:
- explicit "Depends on" links in a PR body, matched exactly: links under the
  PR template's "Depends on" heading, or on a line that starts "Depends on";
- same head-branch-name groups across the fleet repos. A group of more than
  BURST changes is a burst (a fleet-wide sweep) and is reported apart.
Overlap is counted, and is not accuracy.
"""

import re

BURST = 10
DEFAULT_BRANCHES = {"develop", "main", "master"}
PR_URL = re.compile(r"https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)/pull/(\d+)")
PR_REF = re.compile(r"(?<![\w/.-])([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)#(\d+)")
COMMENT = re.compile(r"<!--.*?-->", re.S)


def _links(text):
    found = {f"{o}/{r}#{n}" for o, r, n in PR_URL.findall(text)}
    found |= {f"{o}/{r}#{n}" for o, r, n in PR_REF.findall(text)}
    return found


def depends_on_links(body):
    if not body:
        return []
    text = COMMENT.sub("", body)
    found, in_section = set(), False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            in_section = "depends on" in stripped.lower()
            continue
        if in_section or stripped.lower().startswith("depends on"):
            found |= _links(stripped)
    return sorted(found)


def branch_groups(changes, minimum=2):
    groups = {}
    for change in changes:
        ref = change.get("head_ref")
        if not ref or ref in DEFAULT_BRANCHES or change.get("pr") is None:
            continue
        groups.setdefault(ref, set()).add((change["repo"], change["pr"]))
    return {ref: [f"{r}#{n}" for r, n in sorted(members)] for ref, members in sorted(groups.items())
            if len({r for r, _ in members}) >= minimum}


def merged_changes(changes):
    """A merged change is a pull request, or a direct commit with none. Note entries are not commits."""
    return (len({(c["repo"], c["pr"]) for c in changes if c.get("pr") is not None})
            + sum(1 for c in changes if c.get("pr") is None and c.get("sha") and not c.get("note")))


def commits(changes):
    return sum(1 for c in changes if not c.get("note"))


def summarise(changes):
    """changes: [{repo, pr, head_ref, depends_on}] for the merged changes in the window."""
    in_window = {f"{c['repo']}#{c['pr']}" for c in changes if c.get("pr") is not None}
    # Every commit of a PR carries the PR's links, so a link is a distinct PR pair.
    links = sorted({(f"{c['repo']}#{c['pr']}", target) for c in changes if c.get("pr") is not None
                    for target in c.get("depends_on") or []})
    groups = branch_groups(changes)
    bursts = {ref: members for ref, members in groups.items() if len(members) > BURST}
    ordinary = {ref: members for ref, members in groups.items() if len(members) <= BURST}
    group_of = {member: ref for ref, members in groups.items() for member in members}
    both = [(a, b) for a, b in links if b in in_window]
    return {
        "changes": merged_changes(changes),
        "commits_in_those_prs": commits(changes),
        "with_pr": len(in_window),
        "explicit_links": len(links),
        "explicit_links_both_in_window": len(both),
        "links": [{"from": a, "to": b, "target_in_window": b in in_window} for a, b in links],
        "branch_groups": [{"branch": ref, "members": members} for ref, members in ordinary.items()],
        "bursts": [{"branch": ref, "changes": len(members)} for ref, members in bursts.items()],
        "overlap_links_in_same_branch_group": sum(1 for a, b in both if group_of.get(a) and group_of.get(a) == group_of.get(b)),
    }
