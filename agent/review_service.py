"""Local-only human decision service. Never registered as an AI tool."""
import hashlib
import json
import re
from datetime import datetime, timezone
from threading import RLock
from config import BASE_DIR
from news_tools import validate_news_article, AGENT_ARTICLE_DIR
from newsroom import passed, read_verified_original
from human_review import get_article_status

LOCK = RLock()
APPROVED_DIR = BASE_DIR / "rag" / "approved"
LOG_PATH = BASE_DIR / "rag" / "approval_log.jsonl"

def article_paths():
    return sorted((p for p in AGENT_ARTICLE_DIR.glob("ai_article_step_*.json")
                   if re.fullmatch(r"ai_article_step_(0[1-9]|10)_[0-9a-f]{32}", p.stem)
                   and p.is_file() and p.resolve().parent == AGENT_ARTICLE_DIR.resolve()),
                  key=lambda p: p.stat().st_mtime, reverse=True)

def decision(article_id, reviewed_hash, editor, reason, approved, checked):
    if not isinstance(editor, str) or not editor.strip() or not isinstance(reason, str) or not reason.strip():
        raise ValueError("편집자와 사유를 입력하세요.")
    if type(approved) is not bool or (approved and checked is not True):
        raise ValueError("직접 검토 확인이 필요합니다.")
    with LOCK:
        original = read_verified_original(article_id, reviewed_hash)
        path = AGENT_ARTICLE_DIR / (article_id + ".json")
        if get_article_status(path) != "검토 필요":
            raise ValueError("기존 승인 기록을 확인하세요.")
        validation = validate_news_article(article_id)
        if validation.get("article_hash") != reviewed_hash:
            raise ValueError("기사 변경 또는 검증 오류")
        if approved and not passed(validation):
            raise ValueError("검증 실패: 승인 차단")
        now = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
        status = "승인" if approved else "반려"
        record = dict(article_file=path.name, article_hash=reviewed_hash, step=original["step"],
                      source_id=original["source_id"], editor=editor.strip(), status=status,
                      reason=reason.strip(), timestamp=now, validation_errors=validation.get("validation_errors", []))
        for key in ("basic_validation", "source_validation", "rag_validation"):
            record[key] = validation.get(key)
        if approved:
            APPROVED_DIR.mkdir(parents=True, exist_ok=True)
            data = dict(original, status=status, approved_by=editor.strip(), approved_at=now,
                        approval_reason=reason.strip(), source_article_hash=reviewed_hash)
            with (APPROVED_DIR / ("approved_" + path.name)).open("x", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        return status
