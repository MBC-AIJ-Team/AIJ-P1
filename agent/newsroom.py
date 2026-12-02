"""Sequential newsroom orchestration: explicit role boundaries, no AI approval."""
import hashlib
import json
from pathlib import Path
from time import perf_counter
from tools import get_election_results
from news_tools import generate_news_article, validate_news_article, AGENT_ARTICLE_DIR
from article_generator import generate_article

class ResearchAgent:
    def run(self, step):
        if type(step) is not int or not 1 <= step <= 10:
            raise ValueError("개표 단계는 1~10 정수입니다.")
        election = get_election_results(step)
        source = generate_article(step_number=step)
        if source["timestamp"] != election["timestamp"] or source["source_id"] not in election["source_ids"]:
            raise ValueError("자료 기준 불일치")
        return {"election": election, "source": source}

class WriterAgent:
    def run(self, step, research):
        return generate_news_article(step, research=research)

class FactCheckAgent:
    def run(self, article_id):
        return validate_news_article(article_id)

def passed(result):
    return result.get("status") == "success" and result.get("validation_status") == "PASS" and all(
        result.get(k) is True for k in ("basic_validation", "source_validation", "rag_validation")
    )

def read_verified_original(article_id, expected_hash):
    import re
    if not isinstance(article_id, str) or not re.fullmatch(r"ai_article_step_(0[1-9]|10)_[0-9a-f]{32}", article_id):
        raise ValueError("기사 ID 오류")
    path = (AGENT_ARTICLE_DIR / (article_id + ".json")).resolve()
    if path.parent != AGENT_ARTICLE_DIR.resolve():
        raise ValueError("기사 경로 오류")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_hash:
        raise ValueError("검증 이후 기사 변경")
    data = json.loads(raw.decode("utf-8-sig"))
    if data["article_id"] != article_id:
        raise ValueError("기사 ID 불일치")
    return data

class SupervisorAgent:
    """Deterministic coordinator; research/check are tool-based specialists."""
    def __init__(self, research=None, writer=None, factcheck=None):
        self.research = research or ResearchAgent()
        self.writer = writer or WriterAgent()
        self.factcheck = factcheck or FactCheckAgent()

    def run(self, step):
        start = perf_counter()
        trace = []
        output = {"status": "error", "step": step, "trace": trace, "human_review_required": True}
        try:
            research = self.research.run(step)
            trace.append({"role": "Research", "status": "success"})
            draft = self.writer.run(step, research)
            output["generation"] = draft
            trace.append({"role": "Writer", "status": draft.get("status")})
            if draft.get("status") != "success":
                return output
            article_id = draft["article_id"]
            validation = self.factcheck.run(article_id)
            output["validation"] = validation
            trace.append({"role": "FactCheck", "status": validation.get("validation_status", "ERROR")})
            if validation.get("article_id") != article_id or not passed(validation):
                output["status"] = "blocked"
                return output
            original = read_verified_original(article_id, validation["article_hash"])
            output["article"] = original["article"]
            output["status"] = "review_required"
            return output
        except Exception as exc:
            output["error_type"] = type(exc).__name__
            return output
        finally:
            output["elapsed_seconds"] = round(perf_counter() - start, 3)

def run_newsroom(step):
    return SupervisorAgent().run(step)
