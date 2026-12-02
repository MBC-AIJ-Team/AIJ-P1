
import json


# AI에게 제공할 도구 목록
TOOLS = [

    # Tool 01: 개표 데이터 조회
    {
        "type": "function",
        "name": "get_election_results",
        "description": (
            "교육용 가상 선거의 특정 개표 단계에서 "
            "후보별 득표수, 득표율, 순위, "
            "기준시각 및 근거 ID를 조회한다."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "step": {
                    "type": "integer",
                    "description": "조회할 개표 단계(1~10)",
                    "enum": list(range(1, 11))
                }
            },
            "required": ["step"],
            "additionalProperties": False
        },
        "strict": True
    },

    # Tool 02: 후보자 정보 조회
    {
        "type": "function",
        "name": "get_candidate_info",
        "description": (
            "후보자의 이름, 나이, 정당, "
            "주요 공약 및 정책 방향을 조회한다."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "candidate_name": {
                    "type": "string",
                    "description": (
                        "후보 이름 또는 후보 ID. "
                        "전체 후보를 조회하려면 빈 문자열을 입력한다."
                    )
                }
            },
            "required": ["candidate_name"],
            "additionalProperties": False
        },
        "strict": True
    },

    # Tool 03: RAG 근거 문서 검색
    {
        "type": "function",
        "name": "search_policy_documents",
        "description": (
            "후보자 공약과 가상 선거 관련 "
            "근거 문서를 검색한다. "
            "문서 ID, 근거 내용, 출처를 반환한다."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "검색할 질문 또는 핵심 키워드"
                },
                "top_k": {
                    "type": "integer",
                    "description": (
                        "반환할 최대 문서 수. "
                        "별도 요청이 없으면 3을 사용한다."
                    ),
                    "enum": [1, 2, 3, 4, 5]
                }
            },
            "required": ["query", "top_k"],
            "additionalProperties": False
        },
        "strict": True
    }

]


# ==================================================
# 뉴스 기사 관련 도구 추가
# ==================================================

TOOLS.extend([

    # Tool 04: AI 뉴스 기사 생성
    {
        "type": "function",
        "name": "generate_news_article",
        "description": (
            "지정된 개표 단계의 선거 데이터와 "
            "RAG 근거를 활용하여 AI 뉴스 기사 "
            "초안을 생성하고 JSON 파일로 저장한다. "
            "기사 ID와 기사 본문을 반환한다. "
            "생성된 기사는 자동 검증과 "
            "사람의 승인이 필요하다."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "step": {
                    "type": "integer",
                    "description": (
                        "기사를 작성할 개표 단계(1~10)"
                    ),
                    "enum": list(range(1, 11))
                }
            },
            "required": ["step"],
            "additionalProperties": False
        },
        "strict": True
    },

    # Tool 05: AI 뉴스 기사 검증
    {
        "type": "function",
        "name": "validate_news_article",
        "description": (
            "생성된 뉴스 기사의 기본 형식, "
            "원본 개표 데이터 및 RAG 근거를 "
            "검증한다. "
            "검증 결과 PASS 또는 FAIL과 "
            "오류 목록을 반환한다. "
            "PASS는 기사 승인을 의미하지 않는다."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "article_id": {
                    "type": "string",
                    "description": (
                        "기사 생성 도구에서 반환된 "
                        "실제 기사 고유 ID"
                    )
                }
            },
            "required": ["article_id"],
            "additionalProperties": False
        },
        "strict": True
    }

])




# 도구 정의 확인 테스트
if __name__ == "__main__":

    print("=" * 60)
    print("AIJ-P1 Agent - Tool Calling 정의 테스트")
    print("=" * 60)

    print(f"\n등록된 도구 수: {len(TOOLS)}개")

    for index, tool in enumerate(TOOLS, start=1):

        print(f"\n[Tool {index:02d}]")
        print(f"도구 이름: {tool['name']}")
        print(f"도구 설명: {tool['description']}")
        print(f"입력값: {tool['parameters']['required']}")
        print(f"Strict Mode: {tool['strict']}")

    print("\n" + "=" * 60)
    print("전체 Tool Schema")
    print("=" * 60)

    print(json.dumps(
        TOOLS,
        ensure_ascii=False,
        indent=2
    ))

    print("\n" + "=" * 60)
    print("Tool Calling 정의 완료")
    print("=" * 60)
