"""Local Streamlit desk for the educational Hanbit election simulation."""

import json
import re
from datetime import datetime

import pandas as pd
import streamlit as st

from agent import VerifiedArticle, run_agent
from article_storage import read_article
from config import BASE_DIR, MODEL_NAME
from document_loader import load_documents
from news_tools import validate_news_article
from newsroom import passed, run_newsroom
from review_service import article_paths, decision, review_state
from tools import get_election_results

SUMMARY = BASE_DIR / "data" / "STEP2_Data" / "election_summary.json"
CANDIDATE_COLORS = {"이몽룡": "#64B5FF", "심청": "#FF8595", "홍길동": "#F2C66D"}
DECISION_COLORS = {"검토 필요": "orange", "승인": "green", "반려": "red"}
ROLES = {"Research": "자료 조사", "Writer": "AI 작성", "FactCheck": "자동 팩트체크"}
STATES = {"running": "진행 중", "success": "완료", "PASS": "통과", "FAIL": "실패", "error": "오류"}


@st.cache_data(max_entries=2, show_spinner=False)
def load_steps(source_mtime):
    return json.loads(SUMMARY.read_text(encoding="utf-8-sig"))["steps"]


def vote_share_chart(candidates, step):
    names = [row["candidate_name"] for row in candidates]
    shares = [row["vote_share_pct"] / 100 for row in candidates]
    st.echarts_chart({
        "grid": {"top": 10, "bottom": 40, "left": 64, "right": 24},
        "tooltip": {"trigger": "item", "valueFormatter": "percent"},
        "xAxis": {"type": "value", "max": 1, "axisLabel": {"formatter": "percent"}},
        "yAxis": {"type": "category", "data": names, "inverse": True},
        "series": [{"type": "bar", "barMaxWidth": 20, "data": [
            {"value": share, "itemStyle": {"color": CANDIDATE_COLORS[name]}}
            for name, share in zip(names, shares)
        ]}],
    }, height=210, key="vote_share",
        alt=f"{step}단계 후보별 득표율. " + ", ".join(
            f"{name} {share:.2%}" for name, share in zip(names, shares)))


def trend_chart(steps, current_step):
    names = list(CANDIDATE_COLORS)
    dataset = pd.DataFrame([
        {"단계": str(stage["step"]), **{
            row["name"]: row["vote_share_pct"] / 100 for row in stage["candidate_results"]
        }} for stage in steps
    ])
    series = []
    for index, name in enumerate(names):
        line = {"type": "line", "name": name, "encode": {"x": "단계", "y": name},
                "symbol": ["circle", "diamond", "triangle"][index],
                "lineStyle": {"type": ["solid", "dashed", "dotted"][index], "width": 3}}
        if index == 0:
            line["markLine"] = {"symbol": "none", "label": {"formatter": "현재 단계"},
                                "data": [{"xAxis": str(current_step)}]}
        series.append(line)
    st.echarts_chart({
        "color": list(CANDIDATE_COLORS.values()),
        "dataset": {"source": dataset},
        "legend": {"bottom": 0},
        "grid": {"top": 36, "bottom": 56, "left": 58, "right": 24},
        "tooltip": {"trigger": "axis", "valueFormatter": "percent"},
        "xAxis": {"type": "category", "name": "개표 단계", "nameLocation": "middle", "nameGap": 27},
        "yAxis": {"type": "value", "axisLabel": {"formatter": "percent"}, "scale": True},
        "series": series,
    }, height=330, key="vote_trend",
        alt=f"1~10단계 득표율 추이. 1단계 선두 {steps[0]['leader_name']}, "
            f"10단계 선두 {steps[-1]['leader_name']}. 현재 {current_step}단계를 표시합니다.")


def overview(step, steps, election):
    left, right = st.columns([2, 3], gap="medium")
    with left, st.container(border=True):
        st.subheader("후보별 득표율")
        vote_share_chart(election["candidates"], step)
        table = pd.DataFrame(election["candidates"]).rename(columns={
            "rank": "순위", "candidate_name": "후보", "votes": "득표수", "vote_share_pct": "득표율",
        })
        st.dataframe(table[["순위", "후보", "득표수", "득표율"]], hide_index=True,
                     column_config={"득표율": st.column_config.NumberColumn(format="%.2f%%"),
                                    "득표수": st.column_config.NumberColumn(format="localized")},
                     alt=f"{step}단계 후보별 순위, 득표수와 득표율. 1위 {table.iloc[0]['후보']}.")
    with right, st.container(border=True):
        st.subheader("개표 단계별 득표율 추이")
        trend_chart(steps, step)
    with st.expander("개표 데이터 출처"):
        st.text(", ".join(election["source_ids"]))
        st.caption("원본 CSV 행 ID")
        st.text(", ".join(election["evidence_ids"]))


def display_article(article):
    title, _, body = article.lstrip("\r\n").partition("\n")
    st.subheader(re.sub(r"([^\w\s\uAC00-\uD7A3])", r"\\\1", title.rstrip("\r")), anchor=False)
    if body:
        st.text(body, width="stretch")
    st.download_button("기사 원문 받기", article.encode("utf-8"), file_name="hanbit-article.txt",
                       mime="text/plain; charset=utf-8", on_click="ignore")


def show_usage(metrics, elapsed=None):
    def count(key):
        value = metrics.get(key)
        return f"{value:,}" if value is not None else "미집계"

    cols = st.columns(4)
    cols[0].metric("API 호출", f"{metrics.get('api_calls', 0)}회")
    cols[1].metric("입력 토큰", count("input_tokens"))
    cols[2].metric("출력 토큰", count("output_tokens"))
    cols[3].metric("전체 토큰", count("total_tokens"))
    if elapsed is not None:
        st.caption(f"처리 시간 {elapsed:.3f}초")
    if "tool_calls" in metrics:
        st.caption(f"도구 호출 {metrics['tool_calls']}회")


def show_evidence(evidence_ids):
    if not isinstance(evidence_ids, list) or not evidence_ids:
        st.caption("기사에 기록된 근거 문서가 없습니다.")
        return
    try:
        documents = {doc["document_id"]: doc for doc in load_documents()}
    except (OSError, ValueError):
        st.error("근거 문서를 읽을 수 없습니다.")
        return
    for evidence_id in evidence_ids:
        if not isinstance(evidence_id, str):
            st.warning("올바르지 않은 근거 문서 ID가 있습니다.")
            continue
        doc = documents.get(evidence_id)
        with st.expander(f"{evidence_id} · {doc['title'] if doc else '문서 확인 필요'}"):
            st.text(doc["text"] if doc else "원본 자료에 해당 문서가 없습니다.")


def show_validation(validation):
    st.subheader("자동 팩트체크")
    for column, (key, label) in zip(st.columns(3), (
        ("basic_validation", "기사 형식"), ("source_validation", "개표 원본"), ("rag_validation", "RAG 인용"),
    )):
        value = validation.get(key)
        column.badge(f"{label} · " + ("통과" if value is True else "실패" if value is False else "미확인"),
                     color="green" if value is True else "red" if value is False else "gray")
    errors = validation.get("validation_errors", [])
    if errors:
        with st.expander(f"검증 오류 {len(errors)}건", expanded=True):
            for error in errors:
                st.text(error)
    elif validation.get("status") != "success":
        st.warning(validation.get("message", "자동 검증 결과를 확인할 수 없습니다."))


def newsroom_panel(step):
    st.subheader("기사 제작")
    st.caption(f"작성 대상 {step}단계 · 작성 버튼을 누르면 AI API를 호출합니다.")
    roles = st.columns(4)
    for column, label in zip(roles, (*ROLES.values(), "사람 검토")):
        column.badge(label, color="blue" if label != "사람 검토" else "orange")
    if st.button(f"{step}단계 기사 생성 및 검증", type="primary", key="write_article"):
        with st.status("뉴스룸 작업 중", expanded=True) as progress:
            row = progress.empty()

            def on_progress(role, state):
                row.text(f"{ROLES[role]} · {STATES.get(state, '실패')}")

            result = run_newsroom(step, on_progress=on_progress)
            ready = result["status"] == "review_required"
            progress.update(label="자동 검증 완료" if ready else "기사 제작 중단",
                            state="complete" if ready else "error", expanded=False)
        st.session_state["news_result"] = result

    result = st.session_state.get("news_result")
    if not result:
        return
    draft = result.get("generation", {})
    ready = result["status"] == "review_required"
    with st.container(border=True):
        st.caption(f"작업한 기사 {result['step']}단계 · 현재 개표 {step}단계")
        row = st.container(horizontal=True)
        for item in result["trace"]:
            state = item["status"]
            row.badge(f"{ROLES[item['role']]} · {STATES.get(state, '실패')}",
                      color="green" if state in ("success", "PASS") else "red")
        if ready:
            row.badge("사람 검토 · 대기", color="orange")
            display_article(result["article"])
        else:
            st.error("기사 생성 또는 자동 검증에 실패했습니다. 승인이 보류되었습니다.")
        if draft.get("article_id"):
            st.caption(f"기사 ID {draft['article_id']}")
    show_usage(draft.get("usage", {}), result["elapsed_seconds"])
    if result.get("validation"):
        show_validation(result["validation"])
        show_evidence(draft.get("evidence_ids"))


def review_panel(current_step):
    st.subheader("편집자 검토")
    paths = article_paths()
    if not paths:
        st.info("저장된 기사가 없습니다.")
        return
    status_filter = st.selectbox("결정 상태", ["전체", "검토 필요", "승인", "반려", "확인 필요"])
    articles = {}
    invalid_count = 0
    for path in paths:
        try:
            data, digest = read_article(path)
            status, history = review_state(path, digest)
        except (OSError, ValueError):
            invalid_count += 1
            continue
        if status_filter in ("전체", status) or (status_filter == "확인 필요" and status not in DECISION_COLORS):
            articles[path.stem] = (data, digest, status, history)
    if invalid_count:
        st.warning(f"기사 또는 결정 기록을 읽을 수 없는 항목이 {invalid_count}건 있습니다.")
    if not articles:
        st.info("이 상태에 해당하는 기사가 없습니다.")
        return

    def article_label(article_id):
        item, _, status, _ = articles[article_id]
        return f"{item.get('step')}단계 · {status} · {item['article'].strip().splitlines()[0][:85]} · {article_id[-8:]}"

    selected = st.selectbox("검토할 기사", list(articles), format_func=article_label, key="selected_article")
    data, digest, status, history = articles[selected]
    previous = st.session_state.get("reviewed_article")
    if previous and previous[0] == selected and previous[1] != digest:
        st.warning("기사 원문이 변경되었습니다. 새 원문을 다시 검토하세요.")
    st.session_state["reviewed_article"] = (selected, digest)
    notice = st.session_state.pop("decision_notice", None)
    if notice:
        st.success(f"편집자 결정을 기록했습니다 · {notice}")

    article_col, evidence_col = st.columns([3, 2], gap="large")
    with article_col, st.container(border=True):
        st.caption(f"기사 개표 {data.get('step')}단계 · 대시보드 현재 개표 {current_step}단계")
        st.badge(status, color=DECISION_COLORS.get(status, "gray"))
        display_article(data["article"])
        with st.expander("기사 기록"):
            st.text(selected)
            st.text(f"SHA-256 {digest}")
            st.text(f"기사 기준시각 {data.get('timestamp', '미확인')}")
    with evidence_col:
        cache = st.session_state.get("review_validation", {})
        refresh = st.button("자동 재검증", key="revalidate")
        if refresh or cache.get("snapshot") != (selected, digest):
            cache = {"snapshot": (selected, digest), "result": validate_news_article(selected)}
            st.session_state["review_validation"] = cache
        validation = cache["result"]
        if validation.get("article_hash") not in (None, digest):
            validation = {"message": "기사 원문이 바뀌었습니다. 현재 원문을 다시 검토하세요."}
        show_validation(validation)
        st.subheader("RAG 근거 문서")
        show_evidence(data.get("evidence_ids"))

    if history:
        with st.expander("승인·반려 이력", expanded=True):
            for record in reversed(history):
                st.badge(record.get("status", "기록"), color=DECISION_COLORS.get(record.get("status"), "gray"))
                st.text(f"{record.get('timestamp') or '시각 미확인'} · {record.get('editor') or '편집자 미확인'}")
                st.text(record.get("reason") or "사유 미기록")
    if status != "검토 필요":
        return

    actions = ["반려", "승인"] if passed(validation) else ["반려"]
    with st.form(f"review_{selected}_{digest}"):
        editor = st.text_input("편집자 이름")
        reason = st.text_area("결정 사유")
        action = st.radio("결정", actions, horizontal=True)
        checked = len(actions) > 1 and st.checkbox("원문·원본 수치·RAG 근거·중립성·가상 표시를 직접 확인했습니다.")
        submitted = st.form_submit_button("편집자 결정 기록", type="primary")
    if submitted:
        try:
            st.session_state["decision_notice"] = decision(selected, digest, editor, reason, action == "승인", checked)
        except (OSError, ValueError) as exc:
            st.error(str(exc) if isinstance(exc, ValueError) else "기사 또는 결정 기록을 저장할 수 없습니다.")
        else:
            st.rerun()


def question_panel():
    st.subheader("개표 데이터 질의")
    st.caption(f"모델 {MODEL_NAME} · 질문을 제출하면 AI API를 호출합니다.")
    with st.form("question"):
        question = st.text_input("개표 및 후보 관련 질문")
        ask = st.form_submit_button("질문하기", type="primary")
    if ask:
        usage = {}
        with st.spinner("AI 응답 생성 중"):
            st.session_state["question_answer"] = (run_agent(question, usage=usage), usage)
    if "question_answer" in st.session_state:
        answer, usage = st.session_state["question_answer"]
        with st.container(border=True):
            if isinstance(answer, VerifiedArticle):
                st.text(answer, width="stretch")
            else:
                st.markdown(answer, unsafe_allow_html=False)
        if usage:
            show_usage(usage)


def main():
    st.set_page_config(page_title="HANBIT AI NEWSROOM", page_icon=":material/newspaper:", layout="wide")
    st.title("HANBIT AI NEWSROOM", anchor=False)
    st.caption("2026 한빛시 시장 선거 · 교육용 가상 개표 · v1.0")
    st.sidebar.header("개표 시뮬레이션", anchor=False)
    step = st.sidebar.slider("현재 개표 단계", 1, 10, 5, key="current_step")
    try:
        steps = load_steps(SUMMARY.stat().st_mtime_ns)
        stage = next(s for s in steps if s["step"] == step)
        election = get_election_results(step)
        timestamp = datetime.fromisoformat(election["timestamp"])
    except (OSError, ValueError, KeyError, StopIteration):
        st.error("개표 원본 데이터를 읽을 수 없습니다.")
        return

    stage_col, progress_col, votes_col, leader_col = st.columns(4)
    stage_col.metric("현재 개표 단계", f"{step} / 10", border=True)
    progress_col.metric("개표율", f"{stage['count_progress_pct']:.2f}%", border=True)
    votes_col.metric("유효투표수", f"{election['total_valid_votes']:,}표", border=True)
    leader_col.metric("현재 선두", election["candidates"][0]["candidate_name"], border=True)
    st.progress(stage["count_progress_pct"] / 100,
                text=f"개표 진행 {stage['count_progress_pct']:.2f}% · 기준 {timestamp:%Y-%m-%d %H:%M %z}")

    panels = {"개표 현황": lambda: overview(step, steps, election), "AI 뉴스룸": lambda: newsroom_panel(step),
              "기사 검토": lambda: review_panel(step), "AI 질의": question_panel}
    tabs = st.tabs(list(panels), key="desk", on_change="rerun")
    for panel, tab in zip(panels.values(), tabs):
        if tab.open:
            with tab:
                panel()


if __name__ == "__main__":
    main()
