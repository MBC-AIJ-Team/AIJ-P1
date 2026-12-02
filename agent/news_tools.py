
import json
import sys

from pathlib import Path
from datetime import datetime
from uuid import uuid4
from threading import RLock

VALIDATION_LOCK = RLock()


# 기존 에이전트 개표 조회 도구
from tools import get_election_results
from config import get_client, MODEL_NAME
from news_prompts import ARTICLE_SYSTEM_PROMPT

# 프로젝트 최상위 경로
BASE_DIR = Path(__file__).resolve().parents[1]


# 기존 RAG 코드 경로
RAG_DIR = BASE_DIR / "src" / "STEP6_RAG"

if str(RAG_DIR) not in sys.path:
    sys.path.insert(0, str(RAG_DIR))


# 에이전트 전용 기사 저장 경로
AGENT_ARTICLE_DIR = (
    BASE_DIR / "rag" / "agent_articles"
)


# ==================================================
# 에이전트 전용 AI 기사 생성 함수
# ==================================================

def generate_agent_article(step: int, source_article=None):
    """개선된 프롬프트를 사용하여 AI 기사를 생성한다."""

    # 기존 규칙 기반 기사 생성기 재사용
    from article_generator import generate_article

    if source_article is None:
        source_article = generate_article(step_number=step)

    # AI에 전달할 원본 자료
    user_input = f"""
다음 원본 자료를 바탕으로 뉴스 기사 초안을 작성하세요.

[원본 기사 제목]
{source_article['title']}

[원본 기사 본문 및 RAG 근거]
{source_article['body']}

[개표 단계]
{source_article['step']}

[개표 기준시각]
{source_article['timestamp']}

[근거 문서 ID]
{', '.join(source_article['evidence_ids'])}

모든 수치와 근거는 원본 자료와 일치해야 합니다.
후보별 공약과 문서 ID는 개별 문장으로 작성하세요.
"""

    # 기존 환경 설정 재사용
    client = get_client()

    # 개선된 기사 작성 지시문 적용
    response = client.responses.create(
        model=MODEL_NAME,
        instructions=ARTICLE_SYSTEM_PROMPT,
        input=user_input,
        max_output_tokens=2000,
        store=False
    )

    # AI 응답 완료 여부 확인
    if response.status != "completed":

        raise ValueError(
            "AI 기사 생성 응답이 완료되지 않았습니다."
        )

    # 기사 본문 확인
    article_text = response.output_text

    if not article_text or not article_text.strip():

        raise ValueError(
            "AI 기사 생성 결과가 비어 있습니다."
        )

    # 기존 기사 데이터 구조 유지
    return {
        "article": article_text,
        "step": source_article["step"],
        "timestamp": source_article["timestamp"],
        "source_id": source_article["source_id"],
        "evidence_ids": source_article["evidence_ids"],
        "status": "검토 필요",
        "is_synthetic": True,
        "generation_method": "openai_llm_agent",
        "model": response.model,
        "prompt_version": "v0.3",
        "usage_tokens": getattr(response.usage, "total_tokens", None)
    }




# ==================================================
# Tool 04. AI 뉴스 기사 생성
# ==================================================

def generate_news_article(step: int, research=None):
    """기존 기사 생성 기능을 활용하여 뉴스 초안을 작성한다."""

    # 개표 단계 검증
    if type(step) is not int or not 1 <= step <= 10:

        return {
            "status": "invalid_input",
            "message": "개표 단계는 1~10 사이의 정수여야 합니다."
        }

    try:

        # 기존 개표 데이터 조회
        election_data = research["election"] if research is not None else get_election_results(step)

        # 개선된 에이전트 전용 AI 기사 생성
        article_data = generate_agent_article(
            step=step,
            source_article=research["source"] if research is not None else None
        )

        # 기사와 개표 데이터의 일치 여부 확인
        if article_data["step"] != step:

            raise ValueError(
                "기사의 개표 단계가 일치하지 않습니다."
            )

        if (
            article_data["timestamp"]
            != election_data["timestamp"]
        ):

            raise ValueError(
                "기사와 개표 데이터의 기준시각이 다릅니다."
            )

        if (
            article_data["source_id"]
            not in election_data["source_ids"]
        ):

            raise ValueError(
                "기사와 개표 데이터의 출처가 다릅니다."
            )

        # 검증에 필요한 데이터 행 ID 확보
        row_ids = election_data["evidence_ids"]

        if (
            len(row_ids) != 15
            or len(set(row_ids)) != 15
        ):

            raise ValueError(
                "개표 데이터 행 ID가 누락되거나 중복되었습니다."
            )

        # 기사 데이터에 원본 개표 근거 추가
        article_data["data_row_ids"] = row_ids

        # 기사 상태 설정
        article_data["status"] = "검토 필요"
        article_data["is_synthetic"] = True

        # 에이전트 생성 정보 추가
        article_data["generated_by"] = (
            "HANBIT AI News Agent"
        )

        article_data["agent_version"] = "v1.0" if research is not None else "v0.3"

        article_data["created_at"] = (
            datetime.now().astimezone().isoformat(
                timespec="seconds"
            )
        )

        # 기사 고유 ID 생성
        article_id = (
            f"ai_article_step_{step:02d}_"
            f"{uuid4().hex}"
        )

        article_data["article_id"] = article_id

        # 기사 저장 폴더 생성
        AGENT_ARTICLE_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        # 기사 저장 파일명
        output_path = (
            AGENT_ARTICLE_DIR
            / f"{article_id}.json"
        )

        # 기존 기사 덮어쓰기 방지
        with open(
            output_path,
            "x",
            encoding="utf-8"
        ) as file:

            json.dump(
                article_data,
                file,
                ensure_ascii=False,
                indent=2
            )

        # 에이전트에 전달할 실행 결과
        return {
            "status": "success",
            "mode": "교육용 가상 선거",
            "article_id": article_id,
            "step": step,
            "timestamp": article_data["timestamp"],
            "article": article_data["article"],
            "usage_tokens": article_data.get("usage_tokens"),
            "source_id": article_data["source_id"],
            "evidence_ids": article_data["evidence_ids"],
            "data_row_ids": article_data["data_row_ids"],
            "article_status": "검토 필요",
            "validation_status": "미검증",
            "file_path": str(
                output_path.relative_to(BASE_DIR)
            ),
            "message": (
                "기사 초안 생성 완료. "
                "자동 검증 및 사람 승인이 필요합니다."
            )
        }

    except Exception as error:

        return {
            "status": "error",
            "step": step,
            "error_type": type(error).__name__,
            "message": "기사 생성 또는 저장에 실패했습니다."
        }



# ==================================================
# Tool 05. 뉴스 기사 검증
# ==================================================

def validate_news_article(article_id: str):
    """기존 기사 검증기를 활용하여 기사 초안을 검사한다."""

    with VALIDATION_LOCK:
        return _validate_news_article(article_id)


def _validate_news_article(article_id: str):
    import re
    import hashlib

    # 기사 ID 형식 검증
    if not isinstance(article_id, str):

        return {
            "status": "invalid_input",
            "message": "기사 ID는 문자열이어야 합니다."
        }

    if not re.fullmatch(
        r"ai_article_step_(0[1-9]|10)_[0-9a-f]{32}",
        article_id
    ):

        return {
            "status": "invalid_input",
            "message": "올바르지 않은 기사 ID 형식입니다."
        }

    # 기사 파일 경로
    article_path = (
        AGENT_ARTICLE_DIR / f"{article_id}.json"
    ).resolve()

    # 허용된 기사 저장 폴더 확인
    if article_path.parent != AGENT_ARTICLE_DIR.resolve():

        return {
            "status": "error",
            "message": "허용되지 않은 기사 경로입니다."
        }

    # 기사 존재 여부 확인
    if not article_path.is_file():

        return {
            "status": "not_found",
            "article_id": article_id,
            "message": "해당 기사 파일을 찾을 수 없습니다."
        }

    try:

        # 기존 검증 코드 경로
        validation_dir = (
            BASE_DIR / "src" / "STEP7_Validation"
        )

        if str(validation_dir) not in sys.path:
            sys.path.insert(0, str(validation_dir))

        import article_validator as validator

        # 기사 정보 읽기
        article_data = json.loads(
            article_path.read_text(
                encoding="utf-8-sig"
            )
        )

        # 검증 대상 기사 해시 생성
        article_hash = hashlib.sha256(
            article_path.read_bytes()
        ).hexdigest()

        # 기존 검증 대상 경로 보관
        previous_path = validator.ARTICLE_PATH

        try:

            # 검증 대상 변경
            validator.ARTICLE_PATH = article_path

            validator.VALIDATION_ERRORS.clear()

            # 1. 기사 기본 검증
            basic_pass = validator.validate_article()

            # 2. 원본 데이터 교차검증
            source_pass = (
                validator.validate_against_source()
            )

            # 3. RAG 근거 검증
            rag_pass = validator.validate_rag_evidence()

            # 오류 목록 확보
            errors = list(dict.fromkeys(
                validator.VALIDATION_ERRORS
            ))

        finally:

            # 기존 검증 대상 복원
            validator.ARTICLE_PATH = previous_path

        # 검증 중 기사 변경 여부 확인
        current_hash = hashlib.sha256(
            article_path.read_bytes()
        ).hexdigest()

        if current_hash != article_hash:

            return {
                "status": "error",
                "article_id": article_id,
                "message": "검증 중 기사 내용이 변경되었습니다."
            }

        # 최종 검증 결과
        verified = all([
            basic_pass,
            source_pass,
            rag_pass
        ])

        # 검증 결과 반환
        return {
            "status": "success",
            "mode": "교육용 가상 선거",
            "article_id": article_id,
            "step": article_data["step"],
            "article_hash": article_hash,
            "basic_validation": basic_pass,
            "source_validation": source_pass,
            "rag_validation": rag_pass,
            "validation_status": (
                "PASS" if verified else "FAIL"
            ),
            "validation_errors": errors,
            "article_status": article_data["status"],
            "human_review_required": True,
            "file_path": str(
                article_path.relative_to(BASE_DIR)
            ),
            "message": (
                "자동 검증 통과. 사람 검토가 필요합니다."
                if verified else
                "자동 검증 실패. 기사 수정이 필요합니다."
            )
        }

    except Exception as error:

        return {
            "status": "error",
            "article_id": article_id,
            "error_type": type(error).__name__,
            "message": "기사 검증 실행 중 오류가 발생했습니다."
        }


# ==================================================
# 기사 생성 도구 실행 테스트
# ==================================================

if __name__ == "__main__":

    print("=" * 60)
    print("AIJ-P1 Agent - Tool 04 기사 생성 테스트")
    print("=" * 60)

    print("\n[기사 생성 요청]")
    print("개표 단계: 5단계")

    result = generate_news_article(step=5)

    print("\n[기사 생성 결과]")

    print(json.dumps(
        result,
        ensure_ascii=False,
        indent=2
    ))

    print("\n" + "=" * 60)

    if result["status"] == "success":

        print(
            "개표 근거 행 수:",
            len(result["data_row_ids"])
        )

        print(
            "RAG 근거 문서 수:",
            len(result["evidence_ids"])
        )

        print(
            "기사 상태:",
            result["article_status"]
        )

        print(
            "검증 상태:",
            result["validation_status"]
        )

        print("Tool 04 기사 생성 테스트 성공")

    else:

        print("Tool 04 기사 생성 테스트 실패")

    print("=" * 60)
