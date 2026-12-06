"""The NuGet lockstep baseline (pilot-plan section 5.2), from public nuget.org data.

BHoM publishes a set of packages at one shared version. The lockstep version is
the core package's latest; the set is every package owned by BHoM at that
version; the repos are their project URLs. Public outputs name only nuget.org
versions, not how they are published.
"""

import datetime
import gzip
import json
import urllib.request

SEARCH = "https://azuresearch-usnc.nuget.org/query?q=owner:BHoM&prerelease=true&semVerLevel=2.0.0&take=200"
REGISTRATION = "https://api.nuget.org/v3/registration5-gz-semver2/{id}/index.json"
CORE = "BHoM"


def _get(url):
    request = urllib.request.Request(url, headers={"Accept-Encoding": "gzip", "User-Agent": "pilot-shadow"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read()
        if response.headers.get("Content-Encoding") == "gzip" or data[:2] == b"\x1f\x8b":
            data = gzip.decompress(data)
    return json.loads(data)


def published_date(package_id, version):
    index = _get(REGISTRATION.format(id=package_id.lower()))
    for page in index["items"]:
        items = page.get("items") or _get(page["@id"])["items"]
        for item in items:
            entry = item["catalogEntry"]
            if entry["version"].lower() == version.lower():
                return entry["published"]
    return None


def repo_of(project_url):
    if not project_url or "github.com/" not in project_url:
        return None
    parts = project_url.split("github.com/", 1)[1].strip("/").split("/")
    return "/".join(parts[:2]) if len(parts) >= 2 else None


def summarise(search, published, fleet_repos, now):
    """search: [{id, version, projectUrl}]; published: ISO date of the core version."""
    core = next(p for p in search if p["id"] == CORE)
    version = core["version"]
    members = sorted((p for p in search if p["version"] == version), key=lambda p: p["id"].lower())
    repos = sorted({repo_of(p.get("projectUrl")) for p in members} - {None})
    fleet = set(fleet_repos)
    when = datetime.datetime.fromisoformat(published) if published else None
    return {
        "version": version,
        "published": published,
        "age_days": round((now - when).total_seconds() / 86400, 1) if when else None,
        "packages": [{"id": p["id"], "repo": repo_of(p.get("projectUrl"))} for p in members],
        "fleet_repos_covered": [r for r in repos if r in fleet],
        "outside_fleet": [r for r in repos if r not in fleet],
    }


def first_run_after_publish(lockstep, previous_created_at, created_at):
    """Whether this run is the first daily run after the lockstep version was published, and how long after.

    previous_created_at: the previous daily run's created_at, or None for the first record.
    """
    if not lockstep.get("published"):
        return {"first_run_after_publish": False, "hours_after_publish": None}
    published = datetime.datetime.fromisoformat(lockstep["published"].replace("Z", "+00:00"))
    created = datetime.datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    previous = datetime.datetime.fromisoformat(previous_created_at.replace("Z", "+00:00")) if previous_created_at else None
    first = published <= created and (previous is None or published > previous)
    return {"first_run_after_publish": first,
            "hours_after_publish": round((created - published).total_seconds() / 3600, 2) if first else None}


def fetch(fleet_repos, now):
    search = [{"id": p["id"], "version": p["version"], "projectUrl": p.get("projectUrl")}
              for p in _get(SEARCH)["data"]]
    core = next(p for p in search if p["id"] == CORE)
    return summarise(search, published_date(CORE, core["version"]), fleet_repos, now)
