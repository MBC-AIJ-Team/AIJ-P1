import unittest
from unittest.mock import Mock, patch
from newsroom import SupervisorAgent, passed

class NewsroomTests(unittest.TestCase):
    def setUp(self):
        self.research = Mock()
        self.writer = Mock()
        self.check = Mock()
        self.research.run.return_value = {"source": {}, "election": {}}
        self.writer.run.return_value = {"status": "success", "article_id": "draft", "article": "unverified"}
        self.check.run.return_value = dict(status="success", article_id="draft", validation_status="PASS",
            basic_validation=True, source_validation=True, rag_validation=True, article_hash="hash")
        self.supervisor = SupervisorAgent(self.research, self.writer, self.check)

    @patch("newsroom.read_verified_original", return_value={"article": "exact original", "step": 5})
    def test_pass_exact_original(self, read):
        result = self.supervisor.run(5)
        self.assertEqual(result["status"], "review_required")
        self.assertEqual(result["article"], "exact original")
        self.assertNotIn("article", result["generation"])
        self.check.run.assert_called_once_with("draft")
        read.assert_called_once_with("draft", "hash")
        self.assertTrue(result["human_review_required"])

    def test_failed_validation_blocks(self):
        self.check.run.return_value["rag_validation"] = False
        result = self.supervisor.run(5)
        self.assertEqual(result["status"], "blocked")
        self.assertNotIn("article", result)
        self.assertNotIn("article", result["generation"])

    def test_wrong_id_blocks(self):
        self.check.run.return_value["article_id"] = "other"
        self.assertEqual(self.supervisor.run(5)["status"], "blocked")

    def test_generation_failure_stops(self):
        self.writer.run.return_value = {"status": "error"}
        self.assertEqual(self.supervisor.run(5)["status"], "error")
        self.check.run.assert_not_called()

    def test_research_failure_stops(self):
        self.research.run.side_effect = ValueError()
        self.assertEqual(self.supervisor.run(5)["status"], "error")
        self.writer.run.assert_not_called()

    @patch("newsroom.read_verified_original", side_effect=ValueError("changed"))
    def test_hash_failure_stops(self, read):
        self.assertEqual(self.supervisor.run(5)["status"], "error")

    def test_success_is_not_pass(self):
        self.assertFalse(passed({"status": "success"}))

if __name__ == "__main__":
    unittest.main(verbosity=2)
