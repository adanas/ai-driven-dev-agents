import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT_PATH = Path(__file__).resolve().parents[1] / ".github" / "scripts" / "run_critic_review.py"
SPEC = importlib.util.spec_from_file_location("run_critic_review", SCRIPT_PATH)
assert SPEC and SPEC.loader
critic = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(critic)


class TestParseVerdict(unittest.TestCase):
    def test_approve_with_must_fix_heading_does_not_fail(self):
        """Regression test: heading containing 'Must Fix' must not trigger CI failure."""
        review_text = (
            "### 判定: APPROVE\n\n"
            "#### 1. 重大な問題 (Must Fix / Blocker)\n"
            "- なし\n\n"
            "#### 2. 改善推奨 (Should Fix)\n"
            "- 変数名をより明確にできます\n"
        )
        verdict = critic.parse_verdict(review_text)
        self.assertEqual(verdict, "APPROVE")
        self.assertFalse(critic.should_fail_ci(verdict, fail_on_blocker=True))

    def test_request_changes_fails_when_enabled(self):
        review_text = (
            "### 判定: REQUEST_CHANGES\n\n"
            "#### 1. 重大な問題 (Must Fix / Blocker)\n"
            "- app.py:10 SQLインジェクションの脆弱性があります\n"
        )
        verdict = critic.parse_verdict(review_text)
        self.assertEqual(verdict, "REQUEST_CHANGES")
        self.assertTrue(critic.should_fail_ci(verdict, fail_on_blocker=True))
        self.assertFalse(critic.should_fail_ci(verdict, fail_on_blocker=False))

    def test_english_verdict_and_markdown_emphasis(self):
        self.assertEqual(critic.parse_verdict("### Verdict: **APPROVE**"), "APPROVE")
        self.assertEqual(critic.parse_verdict("## 判定： `REQUEST_CHANGES`"), "REQUEST_CHANGES")

    def test_unknown_verdict_does_not_match_body_text(self):
        review_text = "問題はありませんが、もし問題があれば REQUEST_CHANGES にします。"
        self.assertEqual(critic.parse_verdict(review_text), "UNKNOWN")


class TestSecurityAndGitRef(unittest.TestCase):
    def test_valid_git_refs(self):
        self.assertEqual(critic.validate_git_ref("main"), "main")
        self.assertEqual(critic.validate_git_ref("release/v1.2.3"), "release/v1.2.3")

    def test_invalid_git_refs_rejected(self):
        for bad_ref in ["", "-main", "--upload-pack=evil", "main; rm -rf /", "main\nHEAD"]:
            with self.assertRaises(ValueError):
                critic.validate_git_ref(bad_ref)

    def test_call_gemini_uses_header_not_query_param(self):
        captured = {}

        def fake_urlopen_with_retry(req, timeout=120, max_retries=3, backoff_base=2.0):
            captured["url"] = req.full_url
            captured["headers"] = {k.lower(): v for k, v in req.header_items()}
            captured["body"] = json.loads(req.data.decode("utf-8"))
            resp_payload = {
                "candidates": [{"content": {"parts": [{"text": "### 判定: APPROVE"}]}}]
            }
            return json.dumps(resp_payload).encode("utf-8"), {}

        with mock.patch.object(critic, "urlopen_with_retry", side_effect=fake_urlopen_with_retry):
            result = critic.call_gemini("secret-api-key", "gemini-2.5-flash", "sys-prompt", "user-diff")

        self.assertEqual(result, "### 判定: APPROVE")
        self.assertNotIn("secret-api-key", captured["url"])
        self.assertEqual(captured["headers"].get("x-goog-api-key"), "secret-api-key")
        self.assertEqual(
            captured["body"]["systemInstruction"]["parts"][0]["text"],
            "sys-prompt",
        )


class TestHelpers(unittest.TestCase):
    def test_extract_next_link(self):
        header = (
            '<https://api.github.com/repos/a/b/issues/1/comments?page=2>; rel="next", '
            '<https://api.github.com/repos/a/b/issues/1/comments?page=5>; rel="last"'
        )
        self.assertEqual(
            critic.extract_next_link(header),
            "https://api.github.com/repos/a/b/issues/1/comments?page=2",
        )
        self.assertIsNone(
            critic.extract_next_link(
                '<https://api.github.com/repos/a/b/issues/1/comments?page=1>; rel="prev"'
            )
        )
        self.assertIsNone(critic.extract_next_link(None))

    def test_load_related_specs_ignores_traversal_and_template(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            spec_dir = Path(tmpdir) / "docs" / "specs"
            spec_dir.mkdir(parents=True)
            spec_file = spec_dir / "20261218-login.md"
            spec_file.write_text("# Login Spec\nGiven valid credentials", encoding="utf-8")

            template_dir = Path(tmpdir) / ".agent" / "specs"
            template_dir.mkdir(parents=True)
            (template_dir / "template_prd_and_spec.md").write_text("TEMPLATE", encoding="utf-8")

            pr_body = (
                "Spec: docs/specs/20261218-login.md\n"
                "Template: .agent/specs/template_prd_and_spec.md\n"
                "Evil: docs/specs/../../../etc/passwd.md\n"
            )
            loaded = critic.load_related_specs(tmpdir, [], pr_body)
            self.assertIn("Login Spec", loaded)
            self.assertNotIn("TEMPLATE", loaded)
            self.assertNotIn("passwd", loaded)


if __name__ == "__main__":
    unittest.main()
