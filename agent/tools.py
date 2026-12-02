
from pathlib import Path
import sys
import json
import pandas as pd


# 프로젝트 최상위 경로 설정
BASE_DIR = Path(__file__).resolve().parents[1]

# 기존 STEP 5 소스코드 연결
sys.path.insert(
    0, str(BASE_DIR / "src" / "STEP5_WebSocket")
)

# 기존에 만든 함수 불러오기
from election_stream import get_step_data

# 기존 STEP 6 RAG 소스코드 연결
sys.path.insert(
    0, str(BASE_DIR / "src" / "STEP6_RAG")
)

# 기존 RAG 검색 함수 불러오기
from rag_search import search_documents



# Tool 01: 개표 데이터 조회
def get_election_results(step: int):
    """특정 개표 단계의 후보별 득표 현황을 조회한다."""

    # 개표 단계 확인
    if type(step) is not int or not 1 <= step <= 10:
        return {
            "error": "개표 단계는 1부터 10까지 입력하세요."
        }

    # 기존 함수 실행
    result = get_step_data(step)

    # 데이터를 DataFrame으로 변환
    df = pd.DataFrame(result["data"])

    # 후보별 득표수 합산
    summary = (
        df.groupby(["candidate_id", "candidate_name"])
        ["votes"]
        .sum()
        .reset_index()
    )

    # 전체 유효투표수 계산
    total_votes = int(summary["votes"].sum())

    # 후보별 득표율 계산
    if total_votes > 0:
        summary["vote_share_pct"] = (
            summary["votes"] / total_votes * 100
        ).round(2)
    else:
        summary["vote_share_pct"] = 0.0

    # 득표수 기준 내림차순 정렬
    summary = summary.sort_values(
        "votes", ascending=False
    ).reset_index(drop=True)

    # 공동 순위를 고려한 순위 부여
    summary["rank"] = (
        summary["votes"]
        .rank(method="min", ascending=False)
        .astype(int)
    )

    # 결과 반환
    return {
        "mode": result["mode"],
        "election": result["election"],
        "step": step,
        "timestamp": result["timestamp"],
        "total_valid_votes": total_votes,
        "candidates": summary.to_dict(orient="records"),
        "source_ids": df["source_id"].unique().tolist(),
        "evidence_ids": df["row_id"].tolist()
    }


# Tool 02: 후보자 정보 조회
def get_candidate_info(candidate_name: str = ""):
    """특정 후보 또는 전체 후보의 정보를 조회한다."""

    if not isinstance(candidate_name, str):
        return {"status": "invalid_input", "message": "후보 이름 또는 ID는 문자열이어야 합니다."}

    # 후보자 데이터 파일 경로
    data_file = (
        BASE_DIR / "data" / "STEP2_Data" / "candidates.csv"
    )

    # 후보자 CSV 불러오기
    df = pd.read_csv(data_file)

    # 입력값의 불필요한 공백 제거
    candidate_name = candidate_name.strip()

    # 후보 이름 또는 후보 ID로 검색
    if candidate_name:
        df = df[
            (df["name"] == candidate_name)
            | (df["candidate_id"] == candidate_name.upper())
        ]

    # 검색 결과가 없는 경우
    if df.empty:
        return {
            "status": "not_found",
            "message": "해당 후보의 정보를 확인할 수 없습니다.",
            "candidate_name": candidate_name
        }

    # 검색 결과 반환
    return {
        "status": "success",
        "mode": "교육용 가상 선거",
        "election": "2026 한빛시 시장 선거",
        "total_candidates": len(df),
        "candidates": df.to_dict(orient="records"),
        "source": "data/STEP2_Data/candidates.csv"
    }



# Tool 03: RAG 근거 문서 검색
def search_policy_documents(query: str, top_k: int = 3):
    """후보자 공약 및 선거 관련 근거 문서를 검색한다."""

    if not isinstance(query, str):
        return {"status": "invalid_input", "message": "검색어는 문자열이어야 합니다."}
    query = query.strip()

    if not query:
        return {
            "status": "invalid_input",
            "message": "검색어를 입력하세요."
        }

    if type(top_k) is not int or not 1 <= top_k <= 5:
        return {
            "status": "invalid_input",
            "message": "검색 문서 수는 1~5개로 입력하세요."
        }

    results = search_documents(
        query=query,
        top_k=top_k
    )

    if not results:
        return {
            "status": "not_found",
            "query": query,
            "message": "관련 근거 문서를 확인할 수 없습니다."
        }

    return {
        "status": "success",
        "mode": "교육용 가상 선거",
        "query": query,
        "total_documents": len(results),
        "documents": results,
        "source": "data/STEP2_Data/policy_documents.json"
    }




# 직접 실행할 경우 테스트
if __name__ == "__main__":

    print("=" * 50)
    print("AIJ-P1 Agent - Tool 03 테스트")
    print("=" * 50)

    print("\n[테스트 1] 심청 후보 공약 검색")
    print(json.dumps(
        search_policy_documents(
            "심청 후보의 청년 주거 정책",
            top_k=1
        ),
        ensure_ascii=False,
        indent=2
    ))

    print("\n[테스트 2] 이몽룡 후보 공약 검색")
    print(json.dumps(
        search_policy_documents(
            "이몽룡 후보의 교통 정책",
            top_k=1
        ),
        ensure_ascii=False,
        indent=2
    ))

    print("\n[테스트 3] 관련 없는 문서 검색")
    print(json.dumps(
        search_policy_documents(
            "화성 우주기지 건설"
        ),
        ensure_ascii=False,
        indent=2
    ))

    print("\n[테스트 4] 빈 검색어 입력")
    print(json.dumps(
        search_policy_documents(""),
        ensure_ascii=False,
        indent=2
    ))

    print("=" * 50)
    print("Tool 03 실행 완료")
    print("=" * 50)
