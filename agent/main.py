
from agent import run_agent
from config import MODEL_NAME
from tool_schema import TOOLS

from human_review import (
    list_articles,
    review_article
)


# 사용자 명령어 안내
def show_help():

    print("\n" + "=" * 60)
    print("HANBIT AI News Agent - 사용 방법")
    print("=" * 60)

    print("\n[AI 에이전트 기능]")
    print("- 개표 데이터 조회")
    print("- 후보자 정보 조회")
    print("- RAG 근거 문서 검색")
    print("- AI 뉴스 기사 생성")
    print("- 기사 자동 팩트체크")

    print("\n[사용자 전용 명령어]")
    print("/articles : 생성된 기사 목록 조회")
    print("/review   : 기사 검토 및 승인·반려")
    print("/help     : 사용 방법 안내")
    print("종료      : 프로그램 종료")

    print("\n[질문 예시]")
    print("개표 5단계에서 누가 1위야?")
    print("심청 후보의 주요 공약을 알려줘.")
    print("개표 5단계의 선거 보도 기사를 작성해 줘.")

    print("=" * 60)


# 메인 프로그램
def main():

    print("=" * 60)
    print("HANBIT AI News Agent v0.3")
    print("교육용 가상 선거 AI 에이전트")
    print("=" * 60)

    print(f"AI 모델: {MODEL_NAME}")
    print(f"사용 가능한 도구: {len(TOOLS)}개")

    print("\n[사용자 명령어]")
    print("/articles : 기사 목록")
    print("/review   : 기사 검토 및 승인")
    print("/help     : 사용 방법")
    print("종료      : 프로그램 종료")

    while True:

        print("\n" + "-" * 60)

        # 사용자 질문 또는 명령어 입력
        question = input("사용자: ").strip()

        command = question.lower()

        # 프로그램 종료
        if command in ["exit", "quit", "종료"]:

            print("\nAI Agent를 종료합니다.")
            break

        # 빈 질문 처리
        if not question:

            print("질문을 입력해 주세요.")
            continue

        try:

            # 사용 방법 안내
            if command == "/help":

                show_help()
                continue

            # 기사 목록 조회
            if command == "/articles":

                list_articles()
                continue

            # 사람의 기사 검토 및 승인
            if command == "/review":

                review_article()
                continue

            # 등록되지 않은 명령어 처리
            if command.startswith("/"):

                print("등록되지 않은 명령어입니다.")
                print("/help를 입력해 주세요.")
                continue

            # 일반 질문은 AI 에이전트가 처리
            answer = run_agent(question)

            print("\n[HANBIT AI News Agent]")
            print(answer)

        except Exception as error:

            print("\n[오류] 작업 처리에 실패했습니다.")
            print(f"오류 유형: {type(error).__name__}")


if __name__ == "__main__":

    main()
