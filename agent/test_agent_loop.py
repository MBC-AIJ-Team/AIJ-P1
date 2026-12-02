
import json
import unittest

from types import SimpleNamespace
from unittest.mock import patch

from agent import run_agent
from config import MAX_ITERATIONS


# 가상의 LLM 응답 생성
def make_response(
    tool_name=None,
    arguments=None,
    answer="",
    status="completed"
):

    output = []

    if tool_name:

        output.append(
            SimpleNamespace(
                type="function_call",
                name=tool_name,
                arguments=json.dumps(
                    arguments or {},
                    ensure_ascii=False
                ),
                call_id="call_mock_001"
            )
        )

    return SimpleNamespace(
        status=status,
        output=output,
        output_text=answer,
        usage=SimpleNamespace(
            total_tokens=100
        )
    )


class TestAgentLoop(unittest.TestCase):

    # TEST 1: 빈 질문 처리
    def test_01_empty_question(self):

        print("\n[TEST 1] 빈 질문 처리")

        result = run_agent("")

        self.assertIn(
            "질문을 입력",
            result
        )


    # TEST 2: 도구 없이 정상 답변
    @patch("agent.client.responses.create")
    def test_02_direct_answer(self, mock_create):

        print("\n[TEST 2] 도구 없는 정상 답변")

        mock_create.return_value = make_response(
            answer="안녕하세요."
        )

        result = run_agent("안녕하세요.")

        self.assertEqual(
            result,
            "안녕하세요."
        )

        self.assertEqual(
            mock_create.call_count,
            1
        )


    # TEST 3: 도구 실행 후 정상 종료
    @patch("agent.execute_tool")
    @patch("agent.client.responses.create")
    def test_03_tool_and_answer(
        self,
        mock_create,
        mock_tool
    ):

        print("\n[TEST 3] 도구 실행 후 정상 종료")

        mock_create.side_effect = [

            make_response(
                tool_name="get_election_results",
                arguments={"step": 5}
            ),

            make_response(
                answer="개표 5단계 조회 완료"
            )
        ]

        mock_tool.return_value = {
            "status": "success"
        }

        result = run_agent("개표 5단계 조회")

        self.assertEqual(
            result,
            "개표 5단계 조회 완료"
        )

        self.assertEqual(
            mock_create.call_count,
            2
        )

        mock_tool.assert_called_once_with(
            "get_election_results",
            {"step": 5}
        )


    # TEST 4: 최대 반복 횟수 제한
    @patch("agent.execute_tool")
    @patch("agent.client.responses.create")
    def test_04_max_iterations(
        self,
        mock_create,
        mock_tool
    ):

        print("\n[TEST 4] 최대 반복 횟수 제한")

        mock_create.return_value = make_response(
            tool_name="get_election_results",
            arguments={"step": 5}
        )

        mock_tool.return_value = {
            "status": "success"
        }

        result = run_agent("반복 호출 테스트")

        self.assertIn(
            "최대 반복 횟수",
            result
        )

        self.assertEqual(
            mock_create.call_count,
            MAX_ITERATIONS
        )

        self.assertEqual(
            mock_tool.call_count,
            MAX_ITERATIONS - 1
        )


    # TEST 5: 도구 실행 오류 처리
    @patch("agent.execute_tool")
    @patch("agent.client.responses.create")
    def test_05_tool_error(
        self,
        mock_create,
        mock_tool
    ):

        print("\n[TEST 5] 도구 실행 오류 처리")

        mock_create.side_effect = [

            make_response(
                tool_name="get_election_results",
                arguments={"step": 5}
            ),

            make_response(
                answer="확인 불가"
            )
        ]

        mock_tool.side_effect = RuntimeError(
            "가상 도구 오류"
        )

        result = run_agent("오류 처리 테스트")

        self.assertEqual(
            result,
            "확인 불가"
        )

        # 오류 결과가 LLM에 전달됐는지 확인
        messages = mock_create.call_args.kwargs["input"]

        error_output = messages[-1]

        self.assertEqual(
            error_output["type"],
            "function_call_output"
        )

        error_data = json.loads(
            error_output["output"]
        )

        self.assertEqual(
            error_data["status"],
            "error"
        )


    # TEST 6: 미완료 AI 응답 처리
    @patch("agent.client.responses.create")
    def test_06_incomplete_response(
        self,
        mock_create
    ):

        print("\n[TEST 6] 미완료 AI 응답 처리")

        mock_create.return_value = make_response(
            status="incomplete"
        )

        result = run_agent("응답 오류 테스트")

        self.assertIn(
            "완료되지 않았습니다",
            result
        )


if __name__ == "__main__":

    print("=" * 60)
    print("AIJ-P1 Agent - 반복 제한 및 오류 처리 테스트")
    print("=" * 60)

    unittest.main(verbosity=2)
