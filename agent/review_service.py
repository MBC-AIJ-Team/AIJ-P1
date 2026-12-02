"""Local human review shared by the Streamlit and command-line interfaces."""

import json
import os
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone

from article_storage import AGENT_ARTICLE_DIR, ARTICLE_ID, article_path, publish_json, read_article
from config import BASE_DIR
from news_tools import validate_news_article
from newsroom import passed

APPROVED_DIR = BASE_DIR / "rag" / "approved"
REJECTED_DIR = BASE_DIR / "rag" / "rejected"
LOG_PATH = BASE_DIR / "rag" / "approval_log.jsonl"
KST = timezone(timedelta(hours=9))


@contextmanager
def decision_lock(article_id):
    """Serialize web and CLI decisions across processes on the local filesystem."""
    folder = REJECTED_DIR / ".locks"
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / article_id).open("a+b") as lock_file:
        lock_file.seek(0)
        try:
            if os.name == "nt":
                from msvcrt import LK_NBLCK, locking
                locking(lock_file.fileno(), LK_NBLCK, 1)
            else:
                from fcntl import LOCK_EX, LOCK_NB, flock
                flock(lock_file, LOCK_EX | LOCK_NB)
        except OSError as exc:
            raise ValueError("이 기사의 결정을 기록 중입니다. 상태를 다시 확인하세요.") from exc
        yield


def article_paths():
    entries = []
    for path in AGENT_ARTICLE_DIR.glob("ai_article_step_*.json"):
        if not ARTICLE_ID.fullmatch(path.stem):
            continue
        try:
            if not path.is_symlink() and path.is_file():
                entries.append((path.stat().st_mtime, path))
        except FileNotFoundError:
            continue
    return [path for _, path in sorted(entries, reverse=True)]


def _records(path):
    try:
        lines = LOG_PATH.read_text(encoding="utf-8-sig").splitlines()
    except FileNotFoundError:
        lines = []
    records = []
    for line in lines:
        try:
            record = json.loads(line)
        except ValueError:
            continue
        if isinstance(record, dict) and record.get("article_file") == path.name:
            records.append(record)
    approved_path = APPROVED_DIR / f"approved_{path.name}"
    rejected_path = REJECTED_DIR / path.name
    for decision_path, status in ((approved_path, "승인"), (rejected_path, "반려")):
        try:
            data = json.loads(decision_path.read_text(encoding="utf-8-sig"))
        except FileNotFoundError:
            continue
        if not isinstance(data, dict) or data.get("status") != status:
            raise ValueError("결정 기록의 상태를 확인하세요.")
        record = data.get("review_record", data)
        if status == "승인" and "review_record" not in data:
            record = {"article_file": path.name, "status": status,
                      "article_hash": data.get("source_article_hash"),
                      "editor": data.get("approved_by"), "reason": data.get("approval_reason"),
                      "timestamp": data.get("approved_at")}
        if (not isinstance(record, dict) or record.get("article_file") != path.name
                or record.get("status") != status or not record.get("article_hash")):
            raise ValueError("결정 기록의 기사 ID 또는 해시를 확인하세요.")
        if status == "승인" and data.get("source_article_hash") != record["article_hash"]:
            raise ValueError("승인본과 결정 기록의 해시가 일치하지 않습니다.")
        identity = (record["status"], record["article_hash"])
        if all((old.get("status"), old.get("article_hash")) != identity for old in records):
            records.append(record)
    return records


def review_state(path, digest):
    records = _records(path)
    terminal = [record for record in records if record.get("status") in ("승인", "반려")]
    if not terminal:
        return "검토 필요", records
    statuses = {record["status"] for record in terminal if record.get("article_hash") == digest}
    if len(statuses) == 1 and all(record.get("article_hash") == digest for record in terminal):
        return statuses.pop(), records
    return "기존 결정과 원문 불일치", records


def get_article_status(path):
    try:
        _, digest = read_article(path)
        return review_state(path, digest)[0]
    except (OSError, ValueError):
        return "기사 또는 결정 기록 확인 오류"


def decision(article_id, reviewed_hash, editor, reason, approved, checked):
    path = article_path(article_id, AGENT_ARTICLE_DIR)
    if not isinstance(reviewed_hash, str) or len(reviewed_hash) != 64:
        raise ValueError("검토한 기사 원문을 확인하세요.")
    if not isinstance(editor, str) or not editor.strip() or not isinstance(reason, str) or not reason.strip():
        raise ValueError("편집자와 사유를 입력하세요.")
    if type(approved) is not bool or (approved and checked is not True):
        raise ValueError("직접 검토 확인이 필요합니다.")

    with decision_lock(article_id):
        original, _ = read_article(path, reviewed_hash)
        if review_state(path, reviewed_hash)[0] != "검토 필요":
            raise ValueError("이미 결정된 기사입니다. 기사 상태와 이력을 확인하세요.")
        validation = validate_news_article(article_id)
        if approved and (validation.get("article_id") != article_id
                         or validation.get("article_hash") != reviewed_hash or not passed(validation)):
            raise ValueError("자동 검증 실패 또는 원문 불일치로 승인이 차단되었습니다.")
        if validation.get("article_hash") not in (None, reviewed_hash):
            raise ValueError("검증한 기사와 검토한 원문이 다릅니다.")
        now = datetime.now(KST).isoformat(timespec="seconds")
        status = "승인" if approved else "반려"
        record = dict(article_file=path.name, article_hash=reviewed_hash, step=original.get("step"),
                      source_id=original.get("source_id"), editor=editor.strip(), status=status,
                      reason=reason.strip(), timestamp=now, validation_errors=validation.get(
                          "validation_errors", [validation["message"]] if "message" in validation else []))
        for key in ("basic_validation", "source_validation", "rag_validation"):
            record[key] = validation.get(key)
        if approved:
            output = APPROVED_DIR / f"approved_{path.name}"
            payload = dict(original, status=status, approved_by=editor.strip(), approved_at=now,
                           approval_reason=reason.strip(), source_article_hash=reviewed_hash,
                           review_record=record)
        else:
            output = REJECTED_DIR / path.name
            payload = record
        publish_json(output, payload, before_publish=lambda: read_article(path, reviewed_hash))
        return status
