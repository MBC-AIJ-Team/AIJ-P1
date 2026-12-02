
from tool_schema import TOOLS
from tool_executor import TOOL_REGISTRY


print("=" * 60)
print("AIJ-P1 Agent - 도구 등록 통합 테스트")
print("=" * 60)


# Tool Schema에 등록된 도구 이름
schema_names = {
    tool["name"]
    for tool in TOOLS
}


# Tool Executor에 등록된 도구 이름
registry_names = set(
    TOOL_REGISTRY.keys()
)


print("\n[등록된 도구 목록]")

for index, tool in enumerate(
    TOOLS,
    start=1
):

    name = tool["name"]

    registered = (
        name in TOOL_REGISTRY
        and callable(TOOL_REGISTRY[name])
    )

    print(f"\nTool {index:02d}: {name}")
    print(f"실행 가능: {registered}")


# 등록 상태 검증
assert len(TOOLS) == 5, (
    "Tool Schema 도구 수 불일치"
)

assert len(TOOL_REGISTRY) == 5, (
    "Tool Registry 도구 수 불일치"
)

assert schema_names == registry_names, (
    "Schema와 Registry 도구 이름 불일치"
)

assert all(
    callable(function)
    for function in TOOL_REGISTRY.values()
), "실행할 수 없는 도구가 있습니다."


print("\n" + "=" * 60)

print(f"Tool Schema: {len(TOOLS)}개")
print(f"Tool Registry: {len(TOOL_REGISTRY)}개")

print("도구 이름 일치: True")
print("전체 도구 실행 연결: True")

print("도구 등록 통합 테스트 성공")

print("=" * 60)
