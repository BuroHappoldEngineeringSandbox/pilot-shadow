import datetime
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from daily_report import build_daily, render_daily  # noqa: E402
from lockstep import first_run_after_publish, summarise as lockstep_summary  # noqa: E402
from oracle import attribute, carry_streaks, dependants, error_location  # noqa: E402
from rederive_daily import rederive  # noqa: E402
from schedule_health import slot_statuses  # noqa: E402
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

    def test_a_link_is_counted_once_per_pull_request_pair(self):
        # 2026-12-05: Clipper_Toolkit#107 had 27 commits, each carrying the PR's one "Depends on" link.
        changes = [{"repo": "BHoM/Clipper_Toolkit", "pr": 107, "head_ref": "Clipper_Toolkit-#104-CodeCleanUp2",
                    "depends_on": ["BHoM/BHoM_Engine#3661"]} for _ in range(27)]
        changes += [{"repo": "BHoM/BHoM_Engine", "pr": 3661, "head_ref": "Clipper_Toolkit-#104-CodeCleanUp2",
                     "depends_on": []} for _ in range(18)]
        summary = series_summary(changes)
        self.assertEqual(summary["explicit_links"], 1)
        self.assertEqual(summary["explicit_links_both_in_window"], 1)
        self.assertEqual(summary["overlap_links_in_same_branch_group"], 1)
        self.assertEqual(summary["links"], [{"from": "BHoM/Clipper_Toolkit#107", "to": "BHoM/BHoM_Engine#3661",
                                             "target_in_window": True}])

    def test_series_changes_count_merged_changes_not_commits(self):
        # 2026-12-05: two PRs with 45 commits between them were reported as 45 series changes.
        changes = [{"repo": "BHoM/Clipper_Toolkit", "sha": f"c{i}", "pr": 107, "head_ref": "b", "depends_on": []}
                   for i in range(27)]
        changes += [{"repo": "BHoM/BHoM_Engine", "sha": f"e{i}", "pr": 3661, "head_ref": "b", "depends_on": []}
                    for i in range(18)]
        changes += [{"repo": "BHoM/BHoM", "sha": "d1", "pr": None, "head_ref": None, "depends_on": []},
                    {"repo": "BHoM/BHoM", "sha": "d1", "note": "develop is diverged from the baseline head"}]
        summary = series_summary(changes)
        self.assertEqual(summary["changes"], 3)
        self.assertEqual(summary["commits_in_those_prs"], 46)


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
        self.assertNotIn("published_today", summary)

    def test_first_run_after_publish(self):
        # alpha.5.0 was published 35 min after the 2026-12-04 run; the 2026-12-05 run is the first after it.
        lockstep = {"version": "10.0.0-alpha.5.0", "published": "2026-12-04T05:16:34.59+00:00"}
        self.assertEqual(first_run_after_publish(lockstep, "2026-12-04T04:27:36Z", "2026-12-05T12:06:52Z"),
                         {"first_run_after_publish": True, "hours_after_publish": 30.84})
        self.assertEqual(first_run_after_publish(lockstep, "2026-12-05T12:06:52Z", "2026-12-06T12:03:56Z"),
                         {"first_run_after_publish": False, "hours_after_publish": None})
        self.assertTrue(first_run_after_publish(lockstep, None, "2026-12-05T12:06:52Z")["first_run_after_publish"])
        self.assertFalse(first_run_after_publish({}, None, "2026-12-05T12:06:52Z")["first_run_after_publish"])


SCHEDULED_2026_12 = [{"id": 47266721936, "created_at": "2026-12-04T04:27:36Z"},
                     {"id": 47517906960, "created_at": "2026-12-05T12:06:52Z"},
                     {"id": 47647151388, "created_at": "2026-12-06T12:03:56Z"}]


class ScheduleTests(unittest.TestCase):
    def statuses(self, as_of, runs=SCHEDULED_2026_12):
        return {s["slot"]: s for s in slot_statuses(runs, "2026-12-03", utc(as_of))["slots"]}

    def test_queue_model_on_the_first_week(self):
        derived = slot_statuses(SCHEDULED_2026_12, "2026-12-03", utc("2026-12-06T14:50:00Z"))
        self.assertEqual([(r["slot"], r["lag_hours"]) for r in derived["runs"]],
                         [("2026-12-03", 25.18), ("2026-12-05", 8.83), ("2026-12-06", 8.78)])
        self.assertEqual([(s["slot"], s["status"]) for s in derived["slots"]],
                         [("2026-12-03", "arrived"), ("2026-12-04", "missed"), ("2026-12-05", "arrived"),
                          ("2026-12-06", "arrived")])

    def test_unfilled_slot_is_pending_for_36_hours(self):
        slots = self.statuses("2026-12-08T15:00:00Z")
        self.assertEqual(slots["2026-12-07"], {"slot": "2026-12-07", "status": "pending",
                                               "missed_at": "2026-12-08T15:17:00+00:00"})
        self.assertEqual(self.statuses("2026-12-08T15:17:01Z")["2026-12-07"]["status"], "missed")

    def test_run_more_than_36_hours_late_still_counts_as_missed(self):
        slots = self.statuses("2026-12-06T00:00:00Z", [{"id": 1, "created_at": "2026-12-04T16:00:00Z"}])
        self.assertEqual(slots["2026-12-03"]["status"], "missed")
        self.assertEqual(slots["2026-12-03"]["lag_hours"], 36.72)
        self.assertEqual(slots["2026-12-04"]["status"], "missed")
        self.assertEqual(slots["2026-12-05"]["status"], "pending")

    def test_run_before_the_waited_slot_is_reported_not_assigned(self):
        derived = slot_statuses([{"id": 1, "created_at": "2026-12-02T23:00:00Z"}], "2026-12-03",
                                utc("2026-12-03T04:00:00Z"))
        self.assertEqual(derived["early_runs"], [{"id": 1, "created_at": "2026-12-02T23:00:00Z"}])
        self.assertEqual(derived["slots"], [{"slot": "2026-12-03", "status": "pending",
                                             "missed_at": "2026-12-04T15:17:00+00:00"}])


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
                         "fleet_repos_covered": ["BHoM/BHoM", "BHoM/File_Toolkit"],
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
        self.assertEqual(daily["series"]["changes"], daily["changes"]["count"])
        self.assertEqual(daily["series"]["commits_in_those_prs"], daily["changes"]["commits"])

    def test_dispatch_note_is_reported(self):
        plan = plan_fixture()
        plan["run"]["note"] = "missed slot 2026-12-05"
        daily = build_daily(plan, results_fixture(), None, {"event": "workflow_dispatch"})
        self.assertIn("Note: missed slot 2026-12-05.", render_daily(daily))
        week = aggregate([daily], "2026-12-03", "2026-12-04", utc("2026-12-04T00:00:00Z"))
        self.assertEqual(week["runs"][0]["note"], "missed slot 2026-12-05")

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

    def test_render_survives_a_sorted_key_round_trip(self):
        # Records are stored with sorted keys and re-rendered by rederive_daily.py.
        stored = json.loads(json.dumps(self.daily, sort_keys=True))
        self.assertEqual(render_daily(stored), render_daily(self.daily))


def daily_for(run_id, event, created_at, failures=0, changes=1, scheduled_runs=()):
    plan = plan_fixture()
    plan["date"] = created_at[:10]
    plan["run"] = {"id": run_id, "event": event, "created_at": created_at, "url": f"https://example/run/{run_id}"}
    health = {"event": event, "created_at": created_at, "schedule_start": "2026-12-03",
              "scheduled_runs": list(scheduled_runs)}
    daily = build_daily(plan, results_fixture(), None, health)
    daily["failures"] = daily["failures"][:failures]
    daily["changes"] = dict(daily["changes"], count=changes)
    return daily


class WeeklyTests(unittest.TestCase):
    AS_OF = utc("2026-12-06T14:50:00Z")

    def week(self):
        listed = SCHEDULED_2026_12
        runs = [daily_for(47266721936, "schedule", "2026-12-04T04:27:36Z", failures=1, changes=8, scheduled_runs=listed[:1]),
                daily_for(47517906960, "schedule", "2026-12-05T12:06:52Z", changes=6, scheduled_runs=listed[:2]),
                daily_for(47647151388, "schedule", "2026-12-06T12:03:56Z", changes=2, scheduled_runs=listed),
                daily_for(47663613770, "workflow_dispatch", "2026-12-06T14:54:14Z", failures=1, changes=3,
                          scheduled_runs=listed)]
        runs[3]["run"]["note"] = "missed slot 2026-12-04"
        return aggregate(runs, "2026-12-03", "2026-12-07", self.AS_OF)

    def test_every_run_is_kept_and_marked(self):
        # The make-up run shares a date with the 12-06 scheduled run. Both are data.
        week = self.week()
        self.assertEqual([(r["run"], r["kind"]) for r in week["runs"]],
                         [(47266721936, "scheduled"), (47517906960, "scheduled"), (47647151388, "scheduled"),
                          (47663613770, "manual")])
        self.assertEqual(week["changes"], 19)
        self.assertEqual(week["failing_repo_runs"], 2)
        self.assertEqual(week["repo_runs"], 12)
        self.assertEqual(week["attribution"], {"own_change": 2})

    def test_lag_and_missed_come_from_scheduled_runs_only(self):
        week = self.week()
        self.assertEqual((week["health"]["scheduled"], week["health"]["manual"]), (3, 1))
        self.assertEqual(week["health"]["lag_hours"], {"median": 8.83, "max": 25.18})
        self.assertEqual(week["health"]["missed_slots"], ["2026-12-04"])
        self.assertIsNone(week["runs"][3]["slot"])
        self.assertIsNone(week["runs"][3]["lag_hours"])
        self.assertEqual(week["runs"][0]["slot"], "2026-12-03")

    def test_a_scheduled_run_with_no_record_still_fills_its_slot(self):
        runs = [daily_for(47647151388, "schedule", "2026-12-06T12:03:56Z", scheduled_runs=SCHEDULED_2026_12)]
        week = aggregate(runs, "2026-12-03", "2026-12-07", self.AS_OF)
        self.assertEqual(week["health"]["missed_slots"], ["2026-12-04"])
        self.assertEqual(len(week["runs"]), 1)

    def test_render(self):
        text = render_weekly(self.week())
        self.assertIn("# Weekly fleet build report", text)
        self.assertIn("4 runs (3 scheduled, 1 manual)", text)
        self.assertNotIn("2014", text)


class RederiveTests(unittest.TestCase):
    def test_rederive_fixes_links_health_and_lockstep(self):
        previous = daily_for(47266721936, "schedule", "2026-12-04T04:27:36Z")
        daily = daily_for(47517906960, "schedule", "2026-12-05T12:06:52Z", scheduled_runs=SCHEDULED_2026_12[:2])
        item = {"repo": "BHoM/Clipper_Toolkit", "sha": "s", "date": "d", "pr": 107, "title": "t",
                "head_ref": "b", "depends_on": ["BHoM/BHoM_Engine#3661"], "note": None}
        daily["changes"]["items"] = [item] * 27
        daily["series"] = dict(daily["series"], explicit_links=27)
        daily["health"] = dict(daily["health"], slot="2026-12-05T03:17:00+00:00", lag_hours=8.83,
                               missed_slots=["2026-12-03"])
        daily["lockstep"] = dict(daily["lockstep"], version="10.0.0-alpha.5.0",
                                 published="2026-12-04T05:16:34.59+00:00", published_today=False)
        result = rederive(daily, previous)
        self.assertEqual(result["series"]["explicit_links"], 1)
        self.assertEqual(sorted(result["health"]), ["created_at", "event", "schedule_start", "scheduled_runs"])
        self.assertNotIn("published_today", result["lockstep"])
        self.assertEqual(result["lockstep"]["hours_after_publish"], 30.84)
        self.assertEqual(result["counts"], daily["counts"])


if __name__ == "__main__":
    unittest.main()
