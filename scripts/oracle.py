"""Attribution of daily build failures (pilot-plan section 5.1) and failure streaks.

The oracle is deterministic: a compile error whose file lies in a repo changed
since the last run is attributed to that repo's changes; an error in an
unchanged repo is attributed upstream, to the changed repos in the failing
repo's map closure. Revert and fix commits are a second signal, not the test.
"""

import datetime
import re

from fleet_map import closure

PATH_PREFIX = re.compile(r"^\s*([^\s(:\[]+?)[\\/]")


def error_location(first_error, modules):
    """The fleet repo whose file the error names, or None (no file, or a file outside the clones)."""
    if not first_error:
        return None
    match = PATH_PREFIX.match(first_error)
    if not match:
        return None
    first = match.group(1)
    by_lower = {m.lower(): m for m in modules}
    return by_lower.get(first.lower())


def attribute(failing_repo, error_repo, changed, upstream, has_baseline):
    """{"kind", "repos"} for one failure.

    kinds: no_baseline, own_change, upstream, unattributed, and no_file when the
    error names no file in a fleet repo (restore, SDK or MSBuild errors); then
    the candidates are the changed repos among the failing repo and its closure.
    """
    if not has_baseline:
        return {"kind": "no_baseline", "repos": []}
    if error_repo is None:
        return {"kind": "no_file", "repos": sorted(changed & ({failing_repo} | set(upstream)))}
    if error_repo in changed:
        return {"kind": "own_change", "repos": [error_repo]}
    suspects = sorted(changed & set(upstream))
    return {"kind": "upstream" if suspects else "unattributed", "repos": suspects}


def dependants(graph, repo):
    """Repos whose map closure contains repo: what a drop of repo would also remove."""
    return {other for other in graph if other != repo and repo in closure(graph, other)}


def carry_streaks(previous, statuses, started_at):
    """Failing-since per repo, carried from the previous run; and repos back to green.

    previous: {repo: failing_since}; statuses: {repo: status} today.
    """
    streaks, recovered = {}, []
    for repo, status in sorted(statuses.items()):
        if status == "pass":
            if repo in previous:
                since = previous[repo]
                hours = (datetime.datetime.fromisoformat(started_at) - datetime.datetime.fromisoformat(since)).total_seconds() / 3600
                recovered.append({"repo": repo, "failing_since": since, "green_at": started_at,
                                  "hours_to_green": round(hours, 1)})
        else:
            streaks[repo] = previous.get(repo, started_at)
    return streaks, recovered
