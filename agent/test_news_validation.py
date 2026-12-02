
import json

from news_tools import validate_news_article


print("=" * 60)
print("AIJ-P1 Agent - Tool 05 기사 검증 테스트")
print("=" * 60)


# STEP 6-2에서 생성한 기사 ID

article_id = (
    "ai_article_step_05_"
    "f98fcb77d3b14212b1410812a7f6e1b6"
)



print(f"\n검증 대상 기사: {article_id}")


# 기사 검증 실행
result = validate_news_article(article_id)


print("\n[기사 검증 결과]")

print(json.dumps(
    result,
    ensure_ascii=False,
    indent=2
))


print("\n" + "=" * 60)


if result["status"] == "success":

    print(
        "기본 검증:",
        result["basic_validation"]
    )

    print(
        "원본 데이터 검증:",
        result["source_validation"]
    )

    print(
        "RAG 근거 검증:",
        result["rag_validation"]
    )

    print(
        "최종 검증:",
        result["validation_status"]
    )

    print(
        "발견된 오류 수:",
        len(result["validation_errors"])
    )

    print("Tool 05 기사 검증 도구 실행 성공")

else:

    print("Tool 05 기사 검증 도구 실행 실패")


print("=" * 60)
