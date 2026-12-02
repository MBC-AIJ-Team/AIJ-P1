"""Offline tests for generation, source checks and human decisions."""

import json
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from types import SimpleNamespace
from unittest.mock import Mock, patch

import news_tools
import newsroom
import review_service
from article_storage import read_article
from config import BASE_DIR
from newsroom import ResearchAgent, passed
from tool_executor import execute_tool
from tools import get_candidate_info, get_election_results, search_policy_documents


class NewsValidationTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        folder = Path(stack.enter_context(TemporaryDirectory()))
        self.drafts = folder / "agent_articles"
        self.approved = folder / "approved"
        self.rejected = folder / "rejected"
        self.log = folder / "approval_log.jsonl"
        for module in (news_tools, newsroom, review_service):
            stack.enter_context(patch.object(module, "AGENT_ARTICLE_DIR", self.drafts))
        stack.enter_context(patch.multiple(
            review_service, APPROVED_DIR=self.approved, REJECTED_DIR=self.rejected, LOG_PATH=self.log
        ))
        self.reference = json.loads(
            (BASE_DIR / "rag/articles/ai_article_step_05.json").read_text(encoding="utf-8-sig")
        )["article"]
        self.client = stack.enter_context(patch.object(news_tools, "get_client", return_value=Mock())).return_value
        self.client.responses.create.return_value = SimpleNamespace(
            status="completed", output_text=self.reference, model="mock-newsroom",
            usage=SimpleNamespace(input_tokens=125, output_tokens=75, total_tokens=200),
        )

    def generate(self, text=None):
        if text is not None:
            self.client.responses.create.return_value.output_text = text
        result = execute_tool("generate_news_article", {"step": 5})
        article_id = result["generation"]["article_id"]
        path = self.drafts / f"{article_id}.json"
        return result, article_id, path

    def test_verified_tool_output_matches_saved_article_and_usage(self):
        result, article_id, path = self.generate()
        original, digest = read_article(path)
        self.assertEqual(result["status"], "review_required")
        self.assertEqual(result["article"], self.reference)
        self.assertEqual(result["article"], original["article"])
        self.assertEqual(result["validation"]["article_hash"], digest)
        self.assertEqual(result["generation"]["usage"],
                         dict(api_calls=1, input_tokens=125, output_tokens=75, total_tokens=200))
        self.client.responses.create.assert_called_once()
        self.assertFalse(self.approved.exists())

    def test_rag_mismatch_blocks_output_and_approval_and_allows_rejection(self):
        result, article_id, path = self.generate(self.reference.replace("(DOC-002)", "(DOC-003)"))
        self.assertEqual(result["status"], "blocked")
        self.assertNotIn("article", result)
        self.assertNotIn("article", result["generation"])
        self.assertFalse(result["validation"]["rag_validation"])
        _, digest = read_article(path)
        with self.assertRaisesRegex(ValueError, "승인이 차단"):
            review_service.decision(article_id, digest, "편집자", "승인 요청", True, True)
        self.assertFalse(self.approved.exists())
        self.assertEqual(review_service.decision(article_id, digest, "편집자", "근거 불일치", False, False), "반려")
        status, history = review_service.review_state(path, digest)
        self.assertEqual(status, "반려")
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["reason"], "근거 불일치")
        self.assertTrue(history[0]["validation_errors"])
        with self.assertRaisesRegex(ValueError, "이미 결정"):
            review_service.decision(article_id, digest, "편집자", "다시 반려", False, False)

    def test_source_mismatch_blocks_article(self):
        wrong = self.reference.replace("49.85%", "50.85%")
        self.assertNotEqual(wrong, self.reference)
        result, _, _ = self.generate(wrong)
        self.assertFalse(result["validation"]["source_validation"])
        self.assertEqual(result["status"], "blocked")

    def test_generation_error_preserves_usage_without_writing_a_draft(self):
        self.client.responses.create.return_value.status = "incomplete"
        result = newsroom.run_newsroom(5)
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["generation"]["usage"]["total_tokens"], 200)
        self.assertNotIn("validation", result)
        self.client.responses.create.side_effect = TimeoutError
        result = newsroom.run_newsroom(5)
        self.assertEqual(result["generation"]["usage"], {"api_calls": 1})
        self.assertFalse(self.drafts.exists())

    def test_human_confirmation_and_duplicate_approval(self):
        _, article_id, path = self.generate()
        _, digest = read_article(path)
        with self.assertRaisesRegex(ValueError, "직접 검토"):
            review_service.decision(article_id, digest, "편집자", "확인", True, False)
        self.assertEqual(review_service.decision(article_id, digest, "편집자", "확인", True, True), "승인")
        self.assertEqual(review_service.get_article_status(path), "승인")
        approved_path = self.approved / f"approved_{path.name}"
        previous = approved_path.read_bytes()
        self.assertEqual(json.loads(previous)["article"], self.reference)
        with self.assertRaisesRegex(ValueError, "이미 결정"):
            review_service.decision(article_id, digest, "편집자 2", "중복", True, True)
        self.assertEqual(approved_path.read_bytes(), previous)
        path.write_bytes(path.read_bytes() + b"\n")
        self.assertEqual(review_service.get_article_status(path), "기존 결정과 원문 불일치")

    def test_change_after_human_read_blocks_approval(self):
        _, article_id, path = self.generate()
        _, digest = read_article(path)
        path.write_bytes(path.read_bytes() + b"\n")
        with self.assertRaisesRegex(ValueError, "원문이 변경"):
            review_service.decision(article_id, digest, "편집자", "확인", True, True)
        self.assertFalse(self.approved.exists())

    def test_change_after_validation_blocks_publication(self):
        _, article_id, path = self.generate()
        _, digest = read_article(path)

        def validate_then_change(article_id):
            result = news_tools.validate_news_article(article_id)
            self.assertTrue(passed(result))
            path.write_bytes(path.read_bytes() + b"\n")
            return result

        with patch.object(review_service, "validate_news_article", side_effect=validate_then_change):
            with self.assertRaisesRegex(ValueError, "원문이 변경"):
                review_service.decision(article_id, digest, "편집자", "확인", True, True)
        self.assertEqual(list(self.approved.glob("*.json")), [])
        self.assertEqual(list(self.approved.glob("*.tmp")), [])

    def test_concurrent_decision_cannot_override_in_progress_decision(self):
        _, article_id, path = self.generate()
        _, digest = read_article(path)
        started = Event()
        proceed = Event()

        def pause_validation(article_id):
            started.set()
            if not proceed.wait(timeout=5):
                raise TimeoutError
            return news_tools.validate_news_article(article_id)

        with patch.object(review_service, "validate_news_article", side_effect=pause_validation):
            with ThreadPoolExecutor(max_workers=1) as executor:
                first = executor.submit(review_service.decision, article_id, digest, "편집자", "확인", True, True)
                try:
                    self.assertTrue(started.wait(timeout=5))
                    with self.assertRaisesRegex(ValueError, "기록 중"):
                        review_service.decision(article_id, digest, "다른 편집자", "반려 요청", False, False)
                finally:
                    proceed.set()
                self.assertEqual(first.result(timeout=5), "승인")
        self.assertEqual(review_service.get_article_status(path), "승인")

    def test_legacy_rejection_history_remains_readable(self):
        _, _, path = self.generate()
        _, digest = read_article(path)
        record = dict(article_file=path.name, article_hash=digest, status="반려", reason="기존 반려")
        self.log.write_text(json.dumps(record, ensure_ascii=False) + "\n", encoding="utf-8")
        self.assertEqual(review_service.review_state(path, digest), ("반려", [record]))


class ElectionSourceTests(unittest.TestCase):
    def test_all_ten_steps_match_source(self):
        summary = json.loads((BASE_DIR / "data/STEP2_Data/election_summary.json").read_text(encoding="utf-8-sig"))
        self.assertEqual([s["step"] for s in summary["steps"]], list(range(1, 11)))
        for stage in summary["steps"]:
            with self.subTest(step=stage["step"]):
                research = ResearchAgent().run(stage["step"])
                election = research["election"]
                self.assertEqual(election["timestamp"], stage["timestamp"])
                self.assertEqual(election["total_valid_votes"], stage["valid_votes"])
                self.assertEqual(len(set(election["evidence_ids"])), 15)
                self.assertEqual(set(research["source"]["evidence_ids"]), {"DOC-002", "DOC-003", "DOC-004"})
                self.assertEqual(election["source_ids"], [summary["source_id"]])
                for actual, expected in zip(election["candidates"], stage["candidate_results"]):
                    self.assertEqual(actual["candidate_id"], expected["candidate_id"])
                    self.assertEqual(actual["votes"], expected["votes"])
                    self.assertEqual(actual["rank"], expected["rank"])
                    self.assertAlmostEqual(actual["vote_share_pct"], expected["vote_share_pct"], delta=0.0051)
        self.assertEqual(get_election_results(5)["total_valid_votes"], 172710)
        self.assertAlmostEqual(summary["steps"][4]["count_progress_pct"], 49.85, places=2)

    def test_invalid_inputs_do_not_reach_writer(self):
        with patch.object(news_tools, "get_client") as client:
            for value in (False, True, None, "5", 5.0, [], 0, 11):
                with self.subTest(value=value):
                    self.assertIn("error", get_election_results(value))
                    self.assertEqual(newsroom.run_newsroom(value)["status"], "error")
            self.assertEqual(search_policy_documents(" ", 1)["status"], "invalid_input")
            self.assertEqual(search_policy_documents("공약", 1.0)["status"], "invalid_input")
            self.assertEqual(get_candidate_info(None)["status"], "invalid_input")
            self.assertEqual(news_tools.validate_news_article("../invalid.json")["status"], "invalid_input")
            client.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
