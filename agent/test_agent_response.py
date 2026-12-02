
import json

from config import get_client, MODEL_NAME
from prompts import SYSTEM_PROMPT
from tool_schema import TOOLS
from tool_executor import execute_tool


if __name__ == '__main__':
    # OpenAI 클라이언트 생성
    client = get_client()


    print("=" * 60)
    print("AIJ-P1 Agent - 도구 실행 및 AI 답변 테스트")
    print("=" * 60)


    # 사용자 질문
    question = "개표 5단계에서 누가 1위야?"

    print(f"\n사용 모델: {MODEL_NAME}")
    print(f"사용자 질문: {question}")


    # 대화 및 실행 기록
    messages = [
        {
            "role": "user",
            "content": question
        }
    ]


    # 1. 첫 번째 LLM 호출
    print("\n[STEP 1] AI의 도구 선택")

    response = client.responses.create(
        model=MODEL_NAME,
        instructions=SYSTEM_PROMPT,
        input=messages,
        tools=TOOLS,
        tool_choice="auto",
        max_output_tokens=2000
    )


    # 첫 번째 응답 상태 확인
    if response.status != "completed":
        print("첫 번째 AI 응답이 완료되지 않았습니다.")
        raise SystemExit(1)


    # AI 응답을 실행 기록에 추가
    messages.extend(response.output)


    # 함수 호출 요청 추출
    function_calls = [
        item for item in response.output
        if item.type == "function_call"
    ]


    if not function_calls:
        print("AI가 도구를 선택하지 않았습니다.")
        print(response.output_text)
        raise SystemExit(1)


    # 2. AI가 선택한 도구 실행
    print("\n[STEP 2] Python 도구 실행")

    for call in function_calls:

        arguments = json.loads(call.arguments)

        print(f"\n선택된 도구: {call.name}")
        print(f"입력값: {arguments}")
        print(f"호출 ID: {call.call_id}")

        # 실제 Python 함수 실행
        result = execute_tool(
            call.name,
            arguments
        )

        print("\n도구 실행 결과:")

        print(json.dumps(
            result,
            ensure_ascii=False,
            indent=2
        ))

        # 도구 실행 결과를 대화 기록에 추가
        messages.append({
            "type": "function_call_output",
            "call_id": call.call_id,
            "output": json.dumps(
                result,
                ensure_ascii=False
            )
        })


    # 3. 실행 결과를 다시 LLM에 전달
    print("\n[STEP 3] 도구 실행 결과를 AI에게 전달")

    final_response = client.responses.create(
        model=MODEL_NAME,
        instructions=SYSTEM_PROMPT,
        input=messages,
        tools=TOOLS,
        tool_choice="none",
        max_output_tokens=2000
    )


    # 4. AI 최종 답변 출력
    print("\n[STEP 4] AI 최종 답변")

    print(
        final_response.output_text
        or "출력된 답변이 없습니다."
    )


    # 5. 토큰 사용량 확인
    print("\n[토큰 사용량]")

    total_tokens = 0

    for index, res in enumerate(
        [response, final_response],
        start=1
    ):

        if res.usage:

            print(f"\nLLM 호출 {index}")
            print(f"입력 토큰: {res.usage.input_tokens}")
            print(f"출력 토큰: {res.usage.output_tokens}")

            total_tokens += res.usage.total_tokens

    print(f"\n전체 사용 토큰: {total_tokens:,}")


    # 6. 테스트 결과
    print("\n" + "=" * 60)

    if (
        final_response.status == "completed"
        and final_response.output_text
    ):
        print("AI 도구 실행 및 답변 생성 성공")
    else:
        print("AI 답변 생성 결과 확인 필요")

    print("=" * 60)
