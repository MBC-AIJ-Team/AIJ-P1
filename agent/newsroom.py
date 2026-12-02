"""Sequential newsroom orchestration: explicit role boundaries, no AI approval."""
from time import perf_counter
from article_storage import article_path, read_article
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
    if not isinstance(expected_hash, str) or len(expected_hash) != 64:
        raise ValueError("검증 해시 오류")
    data, _ = read_article(article_path(article_id, AGENT_ARTICLE_DIR), expected_hash)
    return data

class SupervisorAgent:
    """Deterministic coordinator; research/check are tool-based specialists."""
    def __init__(self, research=None, writer=None, factcheck=None):
        self.research = research or ResearchAgent()
        self.writer = writer or WriterAgent()
        self.factcheck = factcheck or FactCheckAgent()

    def run(self, step, on_progress=None):
        start = perf_counter()
        trace = []
        output = {"status": "error", "step": step, "trace": trace, "human_review_required": True}
        role = "Research"

        def notify(status):
            if status != "running":
                trace.append({"role": role, "status": status})
            if on_progress is not None:
                on_progress(role, status)

        try:
            notify("running")
            research = self.research.run(step)
            notify("success")
            role = "Writer"
            notify("running")
            draft = self.writer.run(step, research)
            output["generation"] = {key: value for key, value in draft.items() if key != "article"}
            notify(draft.get("status", "error"))
            if draft.get("status") != "success":
                return output
            article_id = draft["article_id"]
            role = "FactCheck"
            notify("running")
            validation = self.factcheck.run(article_id)
            output["validation"] = validation
            if validation.get("article_id") != article_id or not passed(validation):
                notify("FAIL" if validation.get("validation_status") == "FAIL" else "error")
                output["status"] = "blocked"
                return output
            original = read_verified_original(article_id, validation["article_hash"])
            if original.get("step") != step:
                raise ValueError("요청 단계와 기사 단계가 일치하지 않습니다.")
            notify("PASS")
            output["article"] = original["article"]
            output["status"] = "review_required"
            return output
        except Exception as exc:
            notify("error")
            output["error_type"] = type(exc).__name__
            return output
        finally:
            output["elapsed_seconds"] = round(perf_counter() - start, 3)

def run_newsroom(step, on_progress=None):
    return SupervisorAgent().run(step, on_progress)
