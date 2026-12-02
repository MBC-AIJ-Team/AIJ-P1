
import json
import sys
import subprocess
import hashlib
import re

from config import BASE_DIR


# 기사 저장 경로
ARTICLE_DIR = BASE_DIR / "rag" / "agent_articles"

# 승인 기사 저장 경로
APPROVED_DIR = BASE_DIR / "rag" / "approved"

# 기존 승인 프로그램
APPROVAL_SCRIPT = (
    BASE_DIR / "src" / "STEP7_Validation"
    / "article_approval.py"
)


# 기사 승인 상태 확인
def get_article_status(path):

    approved_path = (
        APPROVED_DIR / f"approved_{path.name}"
    )

    if not approved_path.is_file():
        return "검토 필요"

    try:

        approved = json.loads(
            approved_path.read_text(
                encoding="utf-8-sig"
            )
        )

        current_hash = hashlib.sha256(
            path.read_bytes()
        ).hexdigest()

        if (
            approved.get("status") == "승인"
            and approved.get("source_article_hash")
            == current_hash
        ):
            return "승인"

        return "승인 기록 확인 필요"

    except (OSError, ValueError):
        return "승인 상태 확인 오류"


# 생성된 기사 목록 조회
def list_articles():

    print("\n" + "=" * 60)
    print("HANBIT AI News - 기사 목록")
    print("=" * 60)

    if not ARTICLE_DIR.exists():

        print("생성된 기사가 없습니다.")
        return []

    articles = []

    paths = sorted(
        ARTICLE_DIR.glob("ai_article_step_*.json"),
        key=lambda path: path.stat().st_mtime,
        reverse=True
    )

    for path in paths:

        if not re.fullmatch(
            r"ai_article_step_(0[1-9]|10)_[0-9a-f]{32}\.json",
            path.name
        ):
            continue

        if path.resolve().parent != ARTICLE_DIR.resolve():
            continue

        try:

            data = json.loads(
                path.read_text(
                    encoding="utf-8-sig"
                )
            )

            article = data["article"]

            if not isinstance(article, str):
                continue

            title = article.strip().splitlines()[0]

            articles.append(path)

            print(f"\n[{len(articles)}] {title}")
            print(f"개표 단계: {data['step']}")
            print(f"기사 ID: {path.stem}")
            print(f"상태: {get_article_status(path)}")

        except (OSError, ValueError, KeyError, IndexError):

            print(f"[오류] 기사 읽기 실패: {path.name}")

    if not articles:
        print("조회 가능한 기사가 없습니다.")

    print("\n" + "=" * 60)

    return articles


# 사람의 기사 검토 및 승인
def review_article():

    articles = list_articles()

    if not articles:
        return

    print("\n0. 검토 취소")

    selection = input(
        "검토할 기사 번호: "
    ).strip()

    if selection == "0":

        print("기사 검토를 취소했습니다.")
        return

    if not selection.isascii() or not selection.isdecimal():

        print("올바른 번호를 입력하세요.")
        return

    index = int(selection) - 1

    if not 0 <= index < len(articles):

        print("존재하지 않는 기사 번호입니다.")
        return

    article_path = articles[index]

    # 이미 승인된 기사 중복 처리 방지
    if get_article_status(article_path) == "승인":

        print("\n이미 승인된 기사입니다.")
        return

    if get_article_status(article_path) != "검토 필요":

        print("\n기존 승인 기록을 먼저 확인하세요.")
        return

    # 검토할 기사 원문 읽기
    try:

        original_bytes = article_path.read_bytes()

        data = json.loads(
            original_bytes.decode("utf-8-sig")
        )

        reviewed_hash = hashlib.sha256(
            original_bytes
        ).hexdigest()

    except (OSError, ValueError):

        print("기사 파일을 읽을 수 없습니다.")
        return

    print("\n" + "=" * 60)
    print("사람 검토 대상 기사 원문")
    print("=" * 60)

    print(data["article"])

    print("\n기사 ID:", article_path.stem)
    print("기사 경로:", article_path)

    confirm = input(
        "\n승인·반려 프로그램을 실행할까요? (y/n): "
    ).strip().lower()

    if confirm not in ("y", "yes"):

        print("기사 검토를 종료합니다.")
        return

    # 검토 대상 변경 여부 확인
    current_hash = hashlib.sha256(
        article_path.read_bytes()
    ).hexdigest()

    if current_hash != reviewed_hash:

        print("기사 내용이 변경되었습니다. 다시 검토하세요.")
        return

    # 기존 승인 프로그램 실행
    result = subprocess.run(
        [
            sys.executable,
            str(APPROVAL_SCRIPT),
            str(article_path)
        ],
        cwd=str(BASE_DIR),
        check=False
    )

    if result.returncode != 0:

        print("\n승인 프로그램 실행 중 오류가 발생했습니다.")

    print("\n현재 기사 상태:", get_article_status(article_path))
    print("사람 검토 메뉴를 종료합니다.")


# 직접 실행 테스트
if __name__ == "__main__":

    review_article()
