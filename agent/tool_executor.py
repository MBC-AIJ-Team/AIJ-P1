
import json

# 기존 도구 함수 불러오기
from tools import (
    get_election_results,
    get_candidate_info,
    search_policy_documents
)


from news_tools import validate_news_article
from newsroom import run_newsroom

# 실행 가능한 도구 목록
TOOL_REGISTRY = {

    # 데이터 조회 도구
    "get_election_results": get_election_results,
    "get_candidate_info": get_candidate_info,
    "search_policy_documents": search_policy_documents,

    # 뉴스 기사 생성 및 검증 도구
    "generate_news_article": run_newsroom,
    "validate_news_article": validate_news_article

}



# AI가 선택한 도구를 실행하는 함수
def execute_tool(tool_name: str, arguments: dict):
    """등록된 도구를 실행하고 결과를 반환한다."""

    # 등록되지 않은 도구 실행 차단
    if tool_name not in TOOL_REGISTRY:
        return {
            "status": "error",
            "message": "등록되지 않은 도구입니다.",
            "tool_name": tool_name
        }

    try:

        # 실행할 함수 선택
        function = TOOL_REGISTRY[tool_name]

        # 선택된 함수 실행
        result = function(**arguments)

        return result

    except Exception as error:

        return {
            "status": "error",
            "tool_name": tool_name,
            "message": "도구 요청을 처리할 수 없습니다.",
            "error_type": type(error).__name__
        }


# 직접 실행할 경우 테스트
if __name__ == "__main__":

    print("=" * 60)
    print("AIJ-P1 Agent - 도구 실행기 테스트")
    print("=" * 60)

    test_cases = [
        {
            "name": "get_election_results",
            "arguments": {"step": 5}
        },
        {
            "name": "get_candidate_info",
            "arguments": {"candidate_name": "심청"}
        },
        {
            "name": "search_policy_documents",
            "arguments": {
                "query": "이몽룡 교통 공약",
                "top_k": 1
            }
        },
        {
            "name": "unknown_tool",
            "arguments": {}
        },
        {
            "name": "get_election_results",
            "arguments": {}
        }
    ]

    for index, case in enumerate(test_cases, start=1):

        print(f"\n[테스트 {index}]")
        print(f"도구 이름: {case['name']}")
        print(f"입력값: {case['arguments']}")

        result = execute_tool(
            case["name"],
            case["arguments"]
        )

        print("\n실행 결과:")

        print(json.dumps(
            result,
            ensure_ascii=False,
            indent=2
        ))

    print("\n" + "=" * 60)
    print("도구 실행기 테스트 종료")
    print("=" * 60)
