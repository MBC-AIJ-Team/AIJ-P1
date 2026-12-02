
import json

# 기존 환경 설정 불러오기
from config import get_client, MODEL_NAME

# 시스템 지시문 불러오기
from prompts import SYSTEM_PROMPT

# 도구 사용 설명서 불러오기
from tool_schema import TOOLS


if __name__ == '__main__':
    # OpenAI 클라이언트 생성
    client = get_client()


    print("=" * 60)
    print("AIJ-P1 Agent - AI 도구 선택 테스트")
    print("=" * 60)


    # 사용자 질문
    question = "개표 5단계에서 누가 1위야?"

    print(f"\n사용 모델: {MODEL_NAME}")
    print(f"사용자 질문: {question}")
    print(f"사용 가능한 도구: {len(TOOLS)}개")

    print("\nAI가 필요한 도구를 판단하고 있습니다...")


    # LLM에 질문과 도구 목록 전달
    response = client.responses.create(
        model=MODEL_NAME,
        instructions=SYSTEM_PROMPT,
        input=question,
        tools=TOOLS,
        tool_choice="auto",
        max_output_tokens=2000
    )


    # 응답 상태 확인
    print(f"\n응답 상태: {response.status}")


    # AI가 요청한 함수 호출만 추출
    function_calls = [
        item for item in response.output
        if item.type == "function_call"
    ]


    # AI가 도구를 선택했는지 확인
    if function_calls:

        print("\n[AI 도구 선택 결과]")
        print(f"선택된 도구 수: {len(function_calls)}개")

        for call in function_calls:

            arguments = json.loads(call.arguments)

            print(f"\n도구 이름: {call.name}")
            print(f"호출 ID: {call.call_id}")

            print("전달할 입력값:")
            print(json.dumps(
                arguments,
                ensure_ascii=False,
                indent=2
            ))

        # 예상 도구 및 입력값 검증
        expected_call = any(
            call.name == "get_election_results"
            and json.loads(call.arguments).get("step") == 5
            for call in function_calls
        )

        print("\n" + "=" * 60)

        if expected_call and response.status == "completed":
            print("AI 도구 선택 테스트 성공")
        else:
            print("AI 도구 선택 결과 확인 필요")

        print("=" * 60)

    else:

        print("\nAI가 도구를 선택하지 않았습니다.")
        print(f"AI 답변: {response.output_text}")

        print("\nAI 도구 선택 결과 확인 필요")


    # 토큰 사용량 확인
    if response.usage:

        print("\n[토큰 사용량]")
        print(f"입력 토큰: {response.usage.input_tokens}")
        print(f"출력 토큰: {response.usage.output_tokens}")
        print(f"전체 토큰: {response.usage.total_tokens}")
