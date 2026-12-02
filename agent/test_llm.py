
from config import get_client, MODEL_NAME


if __name__ == '__main__':
    print("=" * 60)
    print("AIJ-P1 Agent - LLM 연결 테스트")
    print("=" * 60)


    # OpenAI 클라이언트 생성
    client = get_client()


    # 테스트 질문
    question = "AI 에이전트가 무엇인지 한 문장으로 설명해 줘."

    print(f"\n사용 모델: {MODEL_NAME}")
    print(f"사용자 질문: {question}")

    print("\nAI 모델 호출 중...")


    # OpenAI Responses API 호출
    response = client.responses.create(
        model=MODEL_NAME,
        input=question,
        max_output_tokens=1000
    )


    # AI 응답 출력
    print("\n[AI 답변]")
    print(response.output_text or "출력된 답변이 없습니다.")


    # 응답 상태 확인
    print("\n[응답 상태]")
    print(f"실제 응답 모델: {response.model}")
    print(f"상태: {response.status}")


    # 토큰 사용량 확인
    if response.usage:
        print("\n[토큰 사용량]")
        print(f"입력 토큰: {response.usage.input_tokens}")
        print(f"출력 토큰: {response.usage.output_tokens}")
        print(f"전체 토큰: {response.usage.total_tokens}")


    # 연결 결과 확인
    print("\n" + "=" * 60)

    if response.status == "completed" and response.output_text:
        print("LLM 연결 테스트 성공")
    else:
        print("LLM 응답 확인 필요")
        print(response.incomplete_details)

    print("=" * 60)
