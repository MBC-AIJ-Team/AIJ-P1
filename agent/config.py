
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI


# 프로젝트 최상위 경로
BASE_DIR = Path(__file__).resolve().parents[1]


# 기존 .env 파일 불러오기
ENV_PATH = BASE_DIR / ".env"

load_dotenv(ENV_PATH)


# OpenAI API 키
API_KEY = os.getenv("OPENAI_API_KEY")


# 기존 프로젝트의 AI 모델 설정
MODEL_NAME = os.getenv(
    "OPENAI_MODEL",
    "gpt-6-luna"
)


# 에이전트 최대 반복 횟수
MAX_ITERATIONS = 5


# OpenAI 클라이언트 생성 함수
def get_client():
    """OpenAI API 연결 객체를 생성한다."""

    if not API_KEY:
        raise ValueError(
            "OPENAI_API_KEY가 설정되지 않았습니다."
        )

    return OpenAI(api_key=API_KEY)


# 환경 설정 확인 테스트
if __name__ == "__main__":

    print("=" * 50)
    print("AIJ-P1 Agent - 환경 설정 테스트")
    print("=" * 50)

    print(f"프로젝트 경로: {BASE_DIR}")
    print(f".env 파일 존재: {ENV_PATH.exists()}")
    print(f"API 키 설정: {'확인 완료' if API_KEY else '설정 필요'}")
    print(f"AI 모델: {MODEL_NAME}")
    print(f"최대 반복 횟수: {MAX_ITERATIONS}")

    client = get_client()

    print(f"클라이언트 생성: {type(client).__name__}")

    print("=" * 50)
    print("환경 설정 테스트 완료")
    print("=" * 50)
