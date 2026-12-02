
import json

from config import (
    get_client,
    MODEL_NAME,
    MAX_ITERATIONS
)

from prompts import SYSTEM_PROMPT
from tool_schema import TOOLS
from tool_executor import execute_tool
from newsroom import run_newsroom


# OpenAI 클라이언트 생성
client = get_client()


def run_agent(question: str):
    """도구 선택과 실행을 반복하는 AI 에이전트."""

    # 빈 질문 확인
    if not question.strip():
        return "질문을 입력해 주세요."

    # 질문 및 실행 기록
    messages = [
        {
            "role": "user",
            "content": question
        }
    ]

    # 토큰 및 도구 호출 횟수 기록
    total_tokens = 0
    total_tool_calls = 0

    # Agent Loop
    for iteration in range(1, MAX_ITERATIONS + 1):

        print(
            f"\n[Agent Loop] "
            f"{iteration}/{MAX_ITERATIONS}"
        )

        print("[Agent] 질문 및 실행 결과 분석 중...")

        # LLM 호출
        response = client.responses.create(
            model=MODEL_NAME,
            instructions=SYSTEM_PROMPT,
            input=messages,
            tools=TOOLS,
            tool_choice="auto",
            parallel_tool_calls=False,
            max_output_tokens=2000,
            store=False
        )

        # 토큰 사용량 누적
        if response.usage:
            total_tokens += (
                response.usage.total_tokens
            )

        # 응답 상태 확인
        if response.status != "completed":
            return "AI 응답이 완료되지 않았습니다."

        # AI의 응답 기록
        messages.extend(response.output)

        # 함수 호출 요청 추출
        function_calls = [
            item for item in response.output
            if item.type == "function_call"
        ]

        # 추가 도구 호출이 없으면 답변 후 종료
        if not function_calls:

            print("\n[Agent] 추가 도구 호출 없음")
            print("[Agent] 답변 생성 단계 종료")

            print(f"[Agent] LLM 호출 횟수: {iteration}")
            print(f"[Agent] 도구 호출 횟수: {total_tool_calls}")
            print(f"[Agent] 사용 토큰: {total_tokens:,}")

            return (
                response.output_text
                or "답변을 생성하지 못했습니다."
            )

        # 마지막 반복에서도 도구를 요청하면 보류
        if iteration == MAX_ITERATIONS:

            print("[Agent] 최대 반복 횟수 도달")
            print(f"[Agent] 사용 토큰: {total_tokens:,}")

            return (
                "최대 반복 횟수에 도달했습니다. "
                "충분한 근거를 확인하지 못했으므로 "
                "답변을 보류합니다."
            )

        # AI가 선택한 도구 실행
        for call in function_calls:

            total_tool_calls += 1

            print(f"\n[Tool] {call.name}")

            try:

                arguments = json.loads(call.arguments)

                print(f"[Input] {arguments}")

                if call.name == 'generate_news_article':
                    result = run_newsroom(arguments['step'])
                    # Never let a second LLM rewrite the verified article.
                    validation = result.get('validation', {})
                    draft = result.get('generation', {})
                    print('[Newsroom]', result['status'])
                    nested_tokens = draft.get('usage_tokens')
                    print(f'[Agent] routing tokens: {total_tokens:,}; writer tokens: {nested_tokens if nested_tokens is not None else "unknown"}')
                    if result['status'] == 'review_required':
                        return result['article'] + '\n\n자동 검증: PASS / 사람 검토 필요\n기사 ID: ' + draft['article_id'] + '\n저장 경로: ' + draft['file_path']
                    return '기사 검증 또는 생성 실패. 승인 보류.\n' + json.dumps({'article_id': draft.get('article_id'), 'validation': validation, 'error_type': result.get('error_type')}, ensure_ascii=False)
                result = execute_tool(call.name, arguments)

            except Exception:

                result = {
                    "status": "error",
                    "message": "도구 호출 처리 실패"
                }

            print(
                "[Result] "
                + result.get(
                    "status",
                    "결과 반환 완료"
                )
            )

            # 실행 결과를 LLM에 전달할 기록에 추가
            messages.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": json.dumps(
                    result,
                    ensure_ascii=False
                )
            })

    return "에이전트 실행이 종료되었습니다."
