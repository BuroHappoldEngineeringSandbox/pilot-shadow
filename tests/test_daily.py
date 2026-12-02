import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from daily_report import build_daily, render_daily  # noqa: E402
from lockstep import summarise as lockstep_summary  # noqa: E402
from oracle import attribute, carry_streaks, dependants, error_location  # noqa: E402
from schedule_health import lag_hours, missed_slots, slot_for  # noqa: E402
from series import branch_groups, depends_on_links, summarise as series_summary  # noqa: E402
from weekly_report import aggregate, render_weekly  # noqa: E402
from test_installer_order import step  # noqa: E402


def utc(text):
    return datetime.datetime.fromisoformat(text.replace("Z", "+00:00"))


class OracleTests(unittest.TestCase):
    MODULES = ["BHoM", "BHoM_Engine", "File_Toolkit", "OpenAI_Toolkit"]

    def test_error_location(self):
        self.assertEqual(error_location("OpenAI_Toolkit\\OpenAI_Engine\\Query.cs(3,1): error CS0246: x", self.MODULES),
                         "OpenAI_Toolkit")
        self.assertEqual(error_location("bhom_engine/Geometry_Engine/a.cs(1,1): error CS1", self.MODULES), "BHoM_Engine")
        self.assertIsNone(error_location("C:\\Program Files\\dotnet\\sdk\\x.targets(1,1): error NETSDK1004", self.MODULES))
        self.assertIsNone(error_location(None, self.MODULES))

    def test_own_change(self):
        result = attribute("OpenAI_Toolkit", "OpenAI_Toolkit", {"OpenAI_Toolkit"}, {"BHoM"}, True)
        self.assertEqual(result, {"kind": "own_change", "repos": ["OpenAI_Toolkit"]})

    def test_upstream(self):
        result = attribute("OpenAI_Toolkit", "OpenAI_Toolkit", {"BHoM", "Unrelated"}, {"BHoM", "File_Toolkit"}, True)
        self.assertEqual(result, {"kind": "upstream", "repos": ["BHoM"]})

    def test_unattributed_and_no_baseline_and_no_file(self):
        self.assertEqual(attribute("A", "A", set(), {"B"}, True), {"kind": "unattributed", "repos": []})
        self.assertEqual(attribute("A", "A", {"A"}, set(), False), {"kind": "no_baseline", "repos": []})
        self.assertEqual(attribute("A", None, {"A", "B", "C"}, {"B"}, True), {"kind": "no_file", "repos": ["A", "B"]})

    def test_dependants_is_reverse_closure(self):
        graph = {"App": {"Engine"}, "Engine": {"Core"}, "Other": {"Core"}, "Core": set()}
        self.assertEqual(dependants(graph, "Engine"), {"App"})
        self.assertEqual(dependants(graph, "Core"), {"App", "Engine", "Other"})

    def test_streaks_carry_and_recover(self):
        streaks, recovered = carry_streaks({"A": "2026-12-01T03:00:00+00:00", "B": "2026-12-02T03:00:00+00:00"},
                                           {"A": "pass", "B": "fail", "C": "fail"}, "2026-12-03T03:00:00+00:00")
        self.assertEqual(streaks, {"B": "2026-12-02T03:00:00+00:00", "C": "2026-12-03T03:00:00+00:00"})
        self.assertEqual(recovered, [{"repo": "A", "failing_since": "2026-12-01T03:00:00+00:00",
                                      "green_at": "2026-12-03T03:00:00+00:00", "hours_to_green": 48.0}])


TEMPLATE_BODY = """### NOTE: Depends on
<!-- Add links to PRs this one depends on, e.g. https://github.com/BHoM/BHoM/pull/1 -->
https://github.com/BHoM/BHoM_Engine/pull/3550
BHoM/BHoM#1700

### Issues addressed by this PR
Closes #12, mentions https://github.com/BHoM/File_Toolkit/pull/9
"""


class SeriesTests(unittest.TestCase):
    def test_depends_on_section_only_and_comments_ignored(self):
        self.assertEqual(depends_on_links(TEMPLATE_BODY), ["BHoM/BHoM#1700", "BHoM/BHoM_Engine#3550"])

    def test_inline_depends_on_line(self):
        self.assertEqual(depends_on_links("Fix.\nDepends on https://github.com/BHoM/BHoM/pull/5 and BHoM/BHoM_UI#7"),
                         ["BHoM/BHoM#5", "BHoM/BHoM_UI#7"])

    def test_no_links(self):
        self.assertEqual(depends_on_links(None), [])
        self.assertEqual(depends_on_links("### NOTE: Depends on\n\n### Issues addressed by this PR\n"), [])

    def test_branch_groups_need_two_repos_and_skip_default_branches(self):
        changes = [{"repo": "BHoM/A", "pr": 1, "head_ref": "BHoM-#5-Fix"}, {"repo": "BHoM/B", "pr": 2, "head_ref": "BHoM-#5-Fix"},
                   {"repo": "BHoM/C", "pr": 3, "head_ref": "solo"}, {"repo": "BHoM/D", "pr": 4, "head_ref": "develop"},
                   {"repo": "BHoM/E", "pr": 5, "head_ref": "develop"}]
        self.assertEqual(branch_groups(changes), {"BHoM-#5-Fix": ["BHoM/A#1", "BHoM/B#2"]})

    def test_summary_counts_overlap_and_bursts(self):
        changes = [{"repo": "BHoM/A", "pr": 1, "head_ref": "x", "depends_on": ["BHoM/B#2"]},
                   {"repo": "BHoM/B", "pr": 2, "head_ref": "x", "depends_on": []},
                   {"repo": "BHoM/C", "pr": 3, "head_ref": "y", "depends_on": ["BHoM/Z#9"]}]
        changes += [{"repo": f"BHoM/R{i}", "pr": i, "head_ref": "fleet", "depends_on": []} for i in range(10, 22)]
        summary = series_summary(changes)
        self.assertEqual(summary["explicit_links"], 2)
        self.assertEqual(summary["explicit_links_both_in_window"], 1)
        self.assertEqual(summary["overlap_links_in_same_branch_group"], 1)
        self.assertEqual([g["branch"] for g in summary["branch_groups"]], ["x"])
        self.assertEqual([g["branch"] for g in summary["bursts"]], ["fleet"])


class LockstepTests(unittest.TestCase):
    def test_lockstep_set_is_packages_at_core_version(self):
        search = [{"id": "BHoM", "version": "10.0.0-alpha.4.0", "projectUrl": "https://github.com/BHoM/BHoM"},
                  {"id": "BHoM.Engine", "version": "10.0.0-alpha.4.0", "projectUrl": "https://github.com/BHoM/BHoM_Engine"},
                  {"id": "BHoM.Interop.SQL", "version": "10.0.0-alpha.4.0", "projectUrl": "https://github.com/BHoM/SQL_Toolkit"},
                  {"id": "BHoM.Interop.XML", "version": "4.3.0-beta", "projectUrl": "https://github.com/BHoM/XML_Toolkit"}]
        summary = lockstep_summary(search, "2026-11-20T05:19:17.58+00:00",
                                   ["BHoM/BHoM", "BHoM/BHoM_Engine", "BHoM/XML_Toolkit"], utc("2026-12-03T10:00:00Z"))
        self.assertEqual(summary["version"], "10.0.0-alpha.4.0")
        self.assertEqual(summary["fleet_repos_covered"], ["BHoM/BHoM", "BHoM/BHoM_Engine"])
        self.assertEqual(summary["outside_fleet"], ["BHoM/SQL_Toolkit"])
        self.assertEqual(summary["age_days"], 13.2)
        self.assertFalse(summary["published_today"])


class ScheduleTests(unittest.TestCase):
    def test_slot_and_lag(self):
        self.assertEqual(slot_for(utc("2026-12-04T00:28:41Z")), utc("2026-12-03T03:17:00Z"))
        self.assertEqual(slot_for(utc("2026-12-03T03:17:00Z")), utc("2026-12-03T03:17:00Z"))
        self.assertEqual(lag_hours(utc("2026-12-04T00:28:41Z")), 21.19)

    def test_missed_slots(self):
        runs = [utc("2026-12-03T22:00:00Z"), utc("2026-12-05T23:00:00Z")]
        self.assertEqual(missed_slots(runs, datetime.date(2026, 12, 3), datetime.date(2026, 12, 6)), ["2026-12-04"])


def results_fixture():
    modules = [step("BHoM", 1, "Release"),
               step("File_Toolkit", 2, "Release"),
               step("OpenAI_Toolkit", 3, "Release", status="fail",
                    error="OpenAI_Toolkit\\OpenAI_Engine\\Query.cs(3,1): error CS0246: File_Engine missing")]
    return {"modules": modules, "started_at": "2026-12-03T03:20:00+00:00", "finished_at": "2026-12-03T03:35:00+00:00",
            "runner": {"image": "win25", "msbuild": "18", "nuget": "NuGet 8"}, "programdata_final": {},
            "map": {"edges": [{"from": "BHoM/File_Toolkit", "to": "BHoM/BHoM"}, {"from": "BHoM/OpenAI_Toolkit", "to": "BHoM/BHoM"},
                              {"from": "BHoM/OpenAI_Toolkit", "to": "BHoM/File_Toolkit"}],
                    "checks": {"one_version_packages": [{"package": "P", "versions": {}}], "one_version_committed_dlls": [],
                               "undeclared_build_order_risk": [{"from": "BHoM/OpenAI_Toolkit", "to": "BHoM/File_Toolkit"}]}}}


def plan_fixture(previous_heads=True):
    return {"date": "2026-12-03", "run": {"id": 1, "event": "workflow_dispatch", "created_at": "2026-12-03T03:19:00Z",
                                          "url": "https://example/run/1"},
            "fleet": {"repos": ["BHoM/BHoM", "BHoM/File_Toolkit", "BHoM/OpenAI_Toolkit"], "installer_sha": "i" * 40},
            "heads": {"BHoM/BHoM": "a2", "BHoM/File_Toolkit": "b1", "BHoM/OpenAI_Toolkit": "c2"},
            "baseline": {"source": "results/daily/2026-12-02.json", "heads": {"BHoM/BHoM": "a1", "BHoM/File_Toolkit": "b1",
                                                                              "BHoM/OpenAI_Toolkit": "c1"}} if previous_heads else None,
            "changes": {"BHoM/BHoM": [{"sha": "a2", "pr": 10, "head_ref": "core-fix", "depends_on": []}],
                        "BHoM/OpenAI_Toolkit": [{"sha": "c2", "pr": 20, "head_ref": "core-fix", "depends_on": ["BHoM/BHoM#10"]}]},
            "lockstep": {"version": "10.0.0-alpha.4.0", "published": "2026-11-20T05:19:17+00:00", "age_days": 13.0,
                         "published_today": False, "fleet_repos_covered": ["BHoM/BHoM", "BHoM/File_Toolkit"],
                         "outside_fleet": [], "packages": []}}


class DailyTests(unittest.TestCase):
    def setUp(self):
        previous = {"date": "2026-12-02", "fleet": {"repos": ["BHoM/BHoM", "BHoM/File_Toolkit", "BHoM/OpenAI_Toolkit", "BHoM/Gone"]},
                    "streaks": {"File_Toolkit": "2026-12-01T03:20:00+00:00"}, "map_summary": {"one_version": 0}}
        health = {"event": "workflow_dispatch", "lag_hours": None, "scheduled_runs": [], "missed_slots": [],
                  "schedule_start": None}
        self.daily = build_daily(plan_fixture(), results_fixture(), previous, health)

    def test_records_and_attribution(self):
        failing = self.daily["failures"]
        self.assertEqual(len(failing), 1)
        self.assertEqual(failing[0]["repo"], "OpenAI_Toolkit")
        self.assertEqual(failing[0]["attribution"], {"kind": "own_change", "repos": ["OpenAI_Toolkit"]})
        self.assertEqual(failing[0]["drop_bound"], 1)
        self.assertEqual(self.daily["counts"], {"pass": 2, "fail": 1, "not_attempted": 0})

    def test_time_to_green_and_fleet_change(self):
        self.assertEqual(self.daily["recovered"][0]["repo"], "File_Toolkit")
        self.assertEqual(self.daily["streaks"], {"OpenAI_Toolkit": "2026-12-03T03:20:00+00:00"})
        self.assertEqual(self.daily["fleet_change"], {"added": [], "removed": ["BHoM/Gone"]})

    def test_changes_series_and_lockstep(self):
        self.assertEqual(self.daily["changes"]["count"], 2)
        self.assertEqual(self.daily["changes"]["repos_changed"], ["BHoM", "OpenAI_Toolkit"])
        self.assertEqual(self.daily["series"]["explicit_links_both_in_window"], 1)
        self.assertEqual(self.daily["lockstep"]["covered_status"], {"BHoM": "pass", "File_Toolkit": "pass"})

    def test_a_pull_request_with_several_commits_is_one_change(self):
        plan = plan_fixture()
        plan["changes"]["BHoM/BHoM"] = [{"sha": "a1x", "pr": 10, "head_ref": "core-fix", "depends_on": []},
                                        {"sha": "a2", "pr": 10, "head_ref": "core-fix", "depends_on": []},
                                        {"sha": "a3", "pr": None, "head_ref": None, "depends_on": []},
                                        {"sha": "a2", "note": "develop is diverged from the baseline head"}]
        daily = build_daily(plan, results_fixture(), None, {"event": "workflow_dispatch"})
        self.assertEqual(daily["changes"]["count"], 3)
        self.assertEqual(daily["changes"]["commits"], 4)

    def test_dispatch_note_is_reported(self):
        plan = plan_fixture()
        plan["run"]["note"] = "missed slot 2026-12-05"
        daily = build_daily(plan, results_fixture(), None, {"event": "workflow_dispatch"})
        self.assertIn("Note: missed slot 2026-12-05.", render_daily(daily))
        self.assertEqual(aggregate([daily])["runs"][0]["note"], "missed slot 2026-12-05")

    def test_no_baseline(self):
        daily = build_daily(plan_fixture(previous_heads=False), results_fixture(), None,
                            {"event": "workflow_dispatch", "lag_hours": None, "scheduled_runs": [], "missed_slots": [],
                             "schedule_start": None})
        self.assertEqual(daily["failures"][0]["attribution"]["kind"], "no_baseline")

    def test_render(self):
        text = render_daily(self.daily)
        for heading in ("# Daily fleet build 2026-12-03", "## Failures", "## Changes since the baseline",
                        "## Lockstep baseline", "## Pilot health"):
            self.assertIn(heading, text)
        self.assertNotIn("\u2014", text)


class WeeklyTests(unittest.TestCase):
    def test_aggregate(self):
        health = {"event": "schedule", "lag_hours": 20.5, "scheduled_runs": [], "missed_slots": [], "schedule_start": None}
        first = build_daily(plan_fixture(), results_fixture(), None, health)
        second = dict(first, date="2026-12-04", failures=[], counts={"pass": 3, "fail": 0, "not_attempted": 0},
                      recovered=[{"repo": "OpenAI_Toolkit", "failing_since": "x", "green_at": "y", "hours_to_green": 24.0}],
                      health=dict(health, lag_hours=22.5, missed_slots=["2026-12-02"]))
        week = aggregate([first, second])
        self.assertEqual(week["days"], 2)
        self.assertEqual(week["repo_days"], 6)
        self.assertEqual(week["failing_repo_days"], 1)
        self.assertEqual(week["break_rate_per_repo_day"], 0.167)
        self.assertEqual(week["attribution"], {"own_change": 1})
        self.assertEqual(week["time_to_green_hours"], [24.0])
        self.assertEqual(week["health"]["lag_hours"], {"median": 21.5, "max": 22.5})
        self.assertEqual(week["health"]["missed_slots"], ["2026-12-02"])
        self.assertIn("# Weekly fleet build report", render_weekly(week))


if __name__ == "__main__":
    unittest.main()
