
import json

# 기존에 만든 도구 3개 불러오기
from tools import (
    get_election_results,
    get_candidate_info,
    search_policy_documents
)


print("=" * 60)
print("AIJ-P1 Agent - 전체 도구 통합 테스트")
print("=" * 60)


# 질문 설정
question = "개표 1단계 선두 후보의 주요 공약은?"

print(f"\n사용자 질문: {question}")


# STEP 1. 개표 데이터 조회
print("\n[Tool 01] 개표 데이터 조회")

election = get_election_results(1)

# 공동 선두가 아닌지 확인
leaders = [
    candidate
    for candidate in election["candidates"]
    if candidate["rank"] == 1
]

assert len(leaders) == 1, "단독 선두를 확인할 수 없습니다."

leader = leaders[0]

candidate_name = leader["candidate_name"]

print(f"선두 후보: {candidate_name}")
print(f"득표수: {leader['votes']:,}표")
print(f"득표율: {leader['vote_share_pct']:.2f}%")


# STEP 2. 후보자 정보 조회
print("\n[Tool 02] 후보자 정보 조회")

candidate_result = get_candidate_info(candidate_name)

assert candidate_result["status"] == "success"

candidate = candidate_result["candidates"][0]

print(f"소속: {candidate['party']}")
print(f"주요 공약: {candidate['primary_policy']}")


# STEP 3. RAG 근거 문서 검색
print("\n[Tool 03] RAG 근거 문서 검색")

rag_result = search_policy_documents(
    f"{candidate_name} {candidate['primary_policy']}",
    top_k=1
)

assert rag_result["status"] == "success"

document = rag_result["documents"][0]

# 검색된 문서에 후보 이름과 공약이 있는지 확인
assert candidate_name in document["text"]
assert candidate["primary_policy"] in document["text"]

print(f"근거 ID: {document['document_id']}")
print(f"문서 제목: {document['title']}")
print(f"근거 내용: {document['text']}")


# STEP 4. 결과 통합
final_result = {
    "mode": election["mode"],
    "question": question,
    "step": election["step"],
    "timestamp": election["timestamp"],
    "candidate_name": candidate_name,
    "party": candidate["party"],
    "votes": leader["votes"],
    "vote_share_pct": leader["vote_share_pct"],
    "primary_policy": candidate["primary_policy"],
    "evidence_id": document["document_id"],
    "source_id": document["source_id"],
    "status": "success"
}


print("\n" + "=" * 60)
print("최종 통합 결과")
print("=" * 60)

print(json.dumps(
    final_result,
    ensure_ascii=False,
    indent=2
))


print("\n" + "=" * 60)
print("전체 도구 통합 테스트 성공")
print("=" * 60)
