"""Offline regression tests for the Streamlit question panel."""

import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from agent import VerifiedArticle


class QuestionPanelTests(unittest.TestCase):
    def submit_answer(self, answer):
        app = AppTest.from_string("from web_app import question_panel\nquestion_panel()")
        with patch("web_app.run_agent", return_value=answer) as run:
            app.run()
            app.text_input[0].set_value("개표 5단계")
            app.button[0].click().run()
            run.assert_called_once()
        self.assertFalse(app.exception)
        return app

    def test_plain_answer_uses_markdown_with_raw_html_disabled(self):
        answer = "**이몽룡** 후보가 선두입니다.\n\n- 개표율 49.85%"
        app = self.submit_answer(answer)
        self.assertEqual(len(app.markdown), 1)
        self.assertEqual(app.markdown[0].value, answer)
        self.assertFalse(app.markdown[0].proto.allow_html)
        self.assertFalse(app.text)

    def test_verified_article_keeps_literal_markdown(self):
        article = VerifiedArticle("[가상 선거] 제목\n\n**개표율 49.85%**")
        app = self.submit_answer(article)
        self.assertFalse(app.markdown)
        self.assertEqual(app.text[0].value, article)
