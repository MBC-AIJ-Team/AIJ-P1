"""Responses API tool loop for newsroom questions."""

import json

from config import MAX_ITERATIONS, MODEL_NAME, get_client
from prompts import SYSTEM_PROMPT
from tool_executor import execute_tool
from tool_schema import TOOLS


class VerifiedArticle(str):
    """Verbatim article text returned by the verified newsroom workflow."""


def add_usage(metrics, usage):
    for token_type in ("input_tokens", "output_tokens", "total_tokens"):
        value = usage.get(token_type)
        if value is None or metrics[token_type] is None:
            metrics[token_type] = None
        else:
            metrics[token_type] += value


def run_agent(question: str, *, usage=None) -> str:
    """Return an answer or a VerifiedArticle and optionally report usage."""
    metrics = usage if usage is not None else {}
    metrics.update(api_calls=0, tool_calls=0, input_tokens=0, output_tokens=0, total_tokens=0)

    def finish(answer):
        tokens = metrics["total_tokens"]
        print(f"[Agent] API 호출 {metrics['api_calls']}회 · 도구 호출 {metrics['tool_calls']}회"
              f" · 토큰 {f'{tokens:,}' if tokens is not None else '미집계'}")
        return answer

    if not isinstance(question, str) or not question.strip():
        return "질문을 입력해 주세요."

    messages = [{"role": "user", "content": question}]
    try:
        client = get_client()
    except ValueError:
        return finish("AI 연결 설정을 확인해 주세요.")

    for iteration in range(1, MAX_ITERATIONS + 1):
        metrics["api_calls"] += 1
        try:
            response = client.responses.create(
                model=MODEL_NAME, instructions=SYSTEM_PROMPT, input=messages, tools=TOOLS,
                tool_choice="auto", parallel_tool_calls=False, max_output_tokens=2000, store=False
            )
        except Exception:
            add_usage(metrics, {})
            return finish("AI 요청에 실패했습니다. 연결 및 모델 설정을 확인해 주세요.")

        add_usage(metrics, {name: getattr(getattr(response, "usage", None), name, None)
                            for name in ("input_tokens", "output_tokens", "total_tokens")})
        if response.status != "completed":
            return finish("AI 응답이 완료되지 않았습니다.")

        messages.extend(response.output)
        calls = [item for item in response.output if item.type == "function_call"]
        if not calls:
            return finish(response.output_text or "답변을 생성하지 못했습니다.")
        if iteration == MAX_ITERATIONS:
            return finish("최대 반복 횟수에 도달했습니다. 충분한 근거를 확인하지 못해 답변을 보류합니다.")

        for call in calls:
            metrics["tool_calls"] += 1
            try:
                arguments = json.loads(call.arguments)
                result = execute_tool(call.name, arguments)
            except Exception:
                result = {"status": "error", "message": "도구 호출 처리 실패"}

            if call.name == "generate_news_article":
                writer_usage = result.get("generation", {}).get("usage", {})
                metrics["api_calls"] += writer_usage.get("api_calls", 0)
                if writer_usage.get("api_calls"):
                    add_usage(metrics, writer_usage)
                if result["status"] == "review_required":
                    print(f"[Newsroom] 자동 검증 PASS · 사람 검토 필요 · {result['generation']['article_id']}")
                    return finish(VerifiedArticle(result["article"]))
                return finish("기사 생성 또는 자동 검증에 실패했습니다. 기사 검토에서 상태를 확인하세요.")

            messages.append({
                "type": "function_call_output", "call_id": call.call_id,
                "output": json.dumps(result, ensure_ascii=False),
            })
