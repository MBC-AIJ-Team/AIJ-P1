"""Shared article paths, snapshots, and atomic local JSON publication."""

import hashlib
import json
import os
import re
from tempfile import NamedTemporaryFile
from contextlib import suppress

from config import BASE_DIR

AGENT_ARTICLE_DIR = BASE_DIR / "rag" / "agent_articles"
ARTICLE_ID = re.compile(r"ai_article_step_(0[1-9]|10)_[0-9a-f]{32}")


def article_path(article_id, directory):
    if not isinstance(article_id, str) or not ARTICLE_ID.fullmatch(article_id):
        raise ValueError("올바르지 않은 기사 ID입니다.")
    path = directory / f"{article_id}.json"
    if path.is_symlink() or path.resolve().parent != directory.resolve():
        raise ValueError("올바르지 않은 기사 경로입니다.")
    return path


def read_article(path, expected_hash=None):
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if expected_hash is not None and digest != expected_hash:
        raise ValueError("기사 원문이 변경되었습니다. 다시 검토하세요.")
    data = json.loads(raw.decode("utf-8-sig"))
    if not isinstance(data, dict) or data.get("article_id") != path.stem:
        raise ValueError("기사 ID가 파일명과 일치하지 않습니다.")
    if not isinstance(data.get("article"), str) or not data["article"].strip():
        raise ValueError("기사 본문을 읽을 수 없습니다.")
    return data, digest


def publish_json(path, data, before_publish=None):
    """Publish a complete file atomically without replacing an existing file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = None
    try:
        with NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False, mode="w",
                                encoding="utf-8") as file:
            temp_path = os.path.abspath(file.name)
            json.dump(data, file, ensure_ascii=False, indent=2)
            file.flush()
            os.fsync(file.fileno())
        if before_publish is not None:
            before_publish()
        os.link(temp_path, path)
    finally:
        if temp_path is not None:
            with suppress(OSError):
                os.unlink(temp_path)
