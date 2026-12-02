"""HANBIT AI Newsroom local Streamlit UI. Run on localhost only."""
import hashlib
import json
import pandas as pd
import streamlit as st
from config import BASE_DIR, MODEL_NAME
from tools import get_election_results
from newsroom import run_newsroom, passed
from review_service import article_paths, decision
from human_review import get_article_status
from news_tools import validate_news_article

st.set_page_config(page_title="HANBIT AI NEWSROOM", page_icon="📰", layout="wide")
st.title("HANBIT AI NEWSROOM · v1.0")
st.caption("교육용 가상 선거 | 실제 선거 결과가 아닙니다 | 로컬 실습용")
step = st.sidebar.slider("개표 단계", 1, 10, 5)
st.sidebar.caption("AI 모델: " + MODEL_NAME)
summary = json.loads((BASE_DIR / "data/STEP2_Data/election_summary.json").read_text(encoding="utf-8-sig"))
source = next(x for x in summary["steps"] if x["step"] == step)
election = get_election_results(step)
a,b,c = st.columns(3)
a.metric("개표율", f"{source['count_progress_pct']:.2f}%")
b.metric("개표 단계", f"{step}/10")
c.metric("유효투표수", f"{election['total_valid_votes']:,}표")
st.caption("기준시각: " + election["timestamp"])
overview, newsroom, review, chat = st.tabs(["개표 현황", "AI 뉴스룸", "기사 검토", "AI 질의"])
with overview:
    table = pd.DataFrame(election["candidates"])
    st.dataframe(table[["rank","candidate_name","votes","vote_share_pct"]].rename(columns={
        "rank":"순위","candidate_name":"후보","votes":"득표수","vote_share_pct":"득표율(%)"}), hide_index=True)
    for row in election["candidates"]:
        st.write(f"{row['candidate_name']} · {row['vote_share_pct']:.2f}%")
        st.progress(min(1.0, max(0.0, row["vote_share_pct"]/100)))
    with st.expander("원본 근거"):
        st.json({"source_ids": election["source_ids"], "row_ids": election["evidence_ids"]})
with newsroom:
    st.subheader("자료 조사 → AI 작성 → 자동 검증")
    st.info("기사 생성 버튼은 AI API를 호출합니다. 자동 검증은 코드에서 실행되며 승인 권한은 사람에게 있습니다.")
    if st.button("선택 단계 기사 생성 및 검증", type="primary"):
        with st.spinner("뉴스룸 작업 중"):
            st.session_state["news_result"] = run_newsroom(step)
    result = st.session_state.get("news_result")
    if result:
        st.caption(f"작업 대상: {result['step']}단계 · {result['elapsed_seconds']}초")
        st.dataframe(result["trace"], hide_index=True)
        draft = result.get("generation", {})
        val = result.get("validation", {})
        if result["status"] == "review_required":
            st.success("자동 검증 PASS · 사람 검토 필요")
            st.text(result["article"])
        else:
            st.error("생성 또는 검증 실패 · 승인 보류")
        st.caption(f"기사 ID: {draft.get('article_id', '-')} · 작성 토큰: {draft.get('usage_tokens', '미확인')}")
        if val:
            st.json(val)
with review:
    st.subheader("사람 편집자 전용")
    paths = article_paths()
    if not paths:
        st.info("저장된 기사가 없습니다.")
    else:
        selected = st.selectbox("기사 ID", [p.stem for p in paths])
        path = next(p for p in paths if p.stem == selected)
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        data = json.loads(raw.decode("utf-8-sig"))
        status = get_article_status(path)
        st.write("상태:", status)
        st.text(data["article"])
        if st.button("자동 재검증"):
            st.session_state["review_validation"] = validate_news_article(selected)
        validation = st.session_state.get("review_validation", {})
        if validation.get("article_id") == selected and validation.get("article_hash") == digest:
            st.json(validation)
        if status == "검토 필요":
            with st.form("review_" + selected + "_" + digest):
                editor = st.text_input("편집자 이름")
                reason = st.text_area("승인 또는 반려 사유")
                checked = st.checkbox("기사 원문, 원본 수치, RAG 근거, 중립성 및 가상 표시를 직접 확인했습니다.")
                action = st.radio("결정", ["반려", "승인"], horizontal=True)
                submitted = st.form_submit_button("사람 결정 기록")
            if submitted:
                try:
                    state = decision(selected, digest, editor, reason, action == "승인", checked)
                    st.success("기록 완료: " + state)
                except (ValueError, OSError) as exc:
                    st.error(str(exc))
with chat:
    st.caption("독립 질문 처리 · API 비용 발생 가능")
    with st.form("question"):
        question = st.text_input("개표 및 후보 관련 질문")
        ask = st.form_submit_button("질문하기")
    if ask and question.strip():
        try:
            from agent import run_agent
            with st.spinner("AI 응답 생성 중"):
                st.session_state["answer"] = run_agent(question)
        except Exception as exc:
            st.session_state["answer"] = "실행 오류: " + type(exc).__name__
    if "answer" in st.session_state:
        st.text(st.session_state["answer"])
