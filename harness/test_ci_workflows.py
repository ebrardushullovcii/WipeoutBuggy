"""Exercise the workflow's actual skip and required-check scripts with Git and Bash."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import yaml

from ci_rounds import PARTS

WORKFLOWS = Path(__file__).resolve().parents[1] / ".github" / "workflows"


def workflow(name):
    return yaml.load((WORKFLOWS / name).read_text(encoding="utf-8"), Loader=yaml.BaseLoader)


BUILD = workflow("build-check.yml")
JOBS = BUILD["jobs"]


def bash(script, cwd, **env):
    executable = "bash"
    if os.name == "nt":
        git = subprocess.check_output(["git", "--exec-path"], text=True).strip()
        executable = Path(git).parents[2] / "bin" / "bash.exe"
    return subprocess.run([executable, "-ec", script], cwd=cwd, env={**os.environ, **env}).returncode


class WorkflowTests(unittest.TestCase):
    def test_read_only_pinned_actions_and_no_event_interpolation(self):
        for flow in (BUILD, workflow("guardrails.yml")):
            self.assertEqual(flow["permissions"], {"contents": "read"})
            self.assertEqual(flow["concurrency"]["cancel-in-progress"], "${{ github.event_name == 'pull_request' }}")
            for job in flow["jobs"].values():
                self.assertEqual(job["runs-on"], "ubuntu-latest")
                self.assertNotIn("permissions", job)
                for step in job["steps"]:
                    self.assertNotIn("${{", step.get("run", ""))
                    if "uses" not in step:
                        continue
                    action = step["uses"]
                    self.assertRegex(action, r"^actions/(checkout|cache/(restore|save)|(?:up|down)load-artifact)@[a-f0-9]{40}$")
                    if action.startswith("actions/checkout@"):
                        self.assertEqual(step["with"]["persist-credentials"], "false")
                    if action.startswith("actions/cache/save@"):
                        self.assertTrue(step["if"].startswith(
                            "github.event_name == 'push' && github.ref == 'refs/heads/next' && "))

    def test_check_always_runs_and_requires_all_four_parts(self):
        for event in ("push", "pull_request"):
            self.assertEqual(BUILD["on"][event], {"branches": ["next", "main"]})
        self.assertEqual(JOBS["check"]["if"], "always()")
        self.assertCountEqual(JOBS["check"]["needs"], ["build", "tests", "smoke", "flyers", "play"])
        self.assertEqual(PARTS, 4)
        self.assertEqual(JOBS["play"]["strategy"]["matrix"]["part"], ["1", "2", "3", "4"])
        self.assertIn("ci_rounds.py collect", JOBS["check"]["steps"][-1]["run"])

    def test_only_an_explicit_skip_can_pass_with_skipped_jobs(self):
        script = JOBS["check"]["steps"][0]["run"]
        passed = "success success success success"
        skipped = "skipped skipped skipped skipped"
        for event, build, needed, results, ok in [
            ("pull_request", "success", "false", skipped, True),
            ("push", "success", "false", skipped, False),
            ("pull_request", "failure", "false", skipped, False),
            ("pull_request", "success", "", skipped, False),
            ("push", "success", "true", passed, True),
            ("pull_request", "success", "true", "success success success skipped", False),
            ("pull_request", "success", "true", "success failure success success", False),
        ]:
            with self.subTest(event=event, build=build, needed=needed, results=results):
                code = bash(script, WORKFLOWS, GITHUB_EVENT_NAME=event, BUILD=build, NEEDED=needed, RESULTS=results)
                self.assertEqual(code == 0, ok)

    def test_skip_uses_git_paths_including_deletions(self):
        script = next(step["run"] for step in JOBS["build"]["steps"] if step.get("id") == "scope")
        with tempfile.TemporaryDirectory() as tmp:
            def git(*args):
                subprocess.run(["git", "-c", "user.name=CI", "-c", "user.email=CI", *args], cwd=tmp, check=True)

            def needed(event="pull_request"):
                output = Path(tmp, "output")
                output.write_text("")
                self.assertEqual(bash(script, tmp, GITHUB_EVENT_NAME=event, GITHUB_OUTPUT="output", **BUILD["env"]), 0)
                return output.read_text().strip()

            git("init", "-q")
            for path in ("docs/guide", "Game/Friends/start", "art/plants/tree.blend",
                         "art/screens/fonts/OFL-test.txt", "harness/scenarios/test.txt",
                         ".github/workflows/build-check.yml", ".githooks/pre-commit"):
                file = Path(tmp, path)
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text("test")
                git("add", "--force", path)
                git("commit", "-qm", "test")
                if path == "docs/guide":
                    self.assertEqual(needed(), "needed=true")  # No parent. Fail closed.
                    file.write_text("changed")
                    git("commit", "-qam", "docs")
                    self.assertEqual(needed(), "needed=false")
                    self.assertEqual(needed("push"), "needed=true")
                else:
                    self.assertEqual(needed(), "needed=true", path)
            git("rm", "-q", ".githooks/pre-commit")
            git("commit", "-qm", "delete")
            self.assertEqual(needed(), "needed=true")
