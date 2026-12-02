"""CLI interface for local human article review."""

from article_storage import read_article
from review_service import article_paths, decision, get_article_status, review_state


def list_articles():
    print("\nHANBIT AI Newsroom · 기사 목록")
    readable = []
    for path in article_paths():
        try:
            data, digest = read_article(path)
            status, _ = review_state(path, digest)
            readable.append(path)
            print(f"[{len(readable)}] {data['article'].strip().splitlines()[0]}")
            print(f"    {data.get('step')}단계 · {status} · {path.stem}")
        except (OSError, ValueError):
            print(f"기사 또는 결정 기록 읽기 오류 · {path.stem}")
    if not readable:
        print("조회 가능한 기사가 없습니다.")
    return readable


def review_article(path=None):
    try:
        if path is None:
            articles = list_articles()
            if not articles:
                return
            selection = input("검토할 기사 번호 (0 취소): ").strip()
            if selection == "0":
                return
            if not selection.isascii() or not selection.isdecimal() or not 1 <= int(selection) <= len(articles):
                print("존재하지 않는 기사 번호입니다.")
                return
            path = articles[int(selection) - 1]

        data, digest = read_article(path)
        status, history = review_state(path, digest)
        print(f"\n기사 {data.get('step')}단계 · {status}\n")
        print(data["article"])
        for record in history:
            print(f"\n{record.get('timestamp', '')} {record.get('status', '')} · "
                  f"{record.get('editor', '')} · {record.get('reason', '')}")
        if status != "검토 필요":
            return

        action = input("\n1 승인 / 2 반려 / 0 취소: ").strip()
        if action not in ("1", "2"):
            return
        editor = input("편집자 이름: ")
        reason = input("결정 사유: ")
        checked = action == "1" and input(
            "원문·원본 수치·RAG 근거·중립성·가상 표시를 직접 확인했습니까? (yes/no): "
        ).strip().lower() in ("y", "yes")
        print(f"결정 기록 완료 · {decision(path.stem, digest, editor, reason, action == '1', checked)}")
    except (OSError, ValueError, EOFError) as exc:
        print(f"기사 검토 중단 · {exc}")


if __name__ == "__main__":
    review_article()
