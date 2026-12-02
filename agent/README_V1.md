# HANBIT AI Newsroom v1.0 — release candidate

교육용 가상 선거 데이터 기반 로컬 뉴스룸. 기존 v0.3 README와 CLI를 유지한다.

## 실행 (Windows 11 / 기존 Python 3.12 가상환경)

프로젝트 루트에서 기존 .venv를 활성화한 상태로:

```powershell
python -m pip install -r agent/requirements-web.txt
python -m streamlit run agent/web_app.py --server.address 127.0.0.1
```

브라우저에 표시된 localhost 주소를 연다. 외부 공개 서버로 실행하지 않는다.
기존 .env의 OPENAI_API_KEY와 OPENAI_MODEL 설정을 사용하며 키를 공유하지 않는다.
CLI: `python agent/main.py`

## 구성

- SupervisorAgent: Python 기반 순차 업무 조정, 검증 실패 차단
- ResearchAgent: 기존 개표·RAG 자료 조회 (LLM 호출 없음)
- WriterAgent: 기존 LLM 작성기, 조사 결과 재사용
- FactCheckAgent: 기존 원본 및 RAG 검증기 (LLM 호출 없음)
- Human Editor: 직접 검토 및 결정, AI 도구 등록 금지

```mermaid
flowchart TD
  U[사용자] --> S[Supervisor]
  S --> R[Research]
  R --> W[Writer LLM]
  W --> F[FactCheck]
  F -->|PASS 및 원문 해시 일치| H[사람 편집자]
  F -->|FAIL| B[승인 보류]
  H --> A[승인 또는 반려 기록]
```

## 화면
개표 현황 / AI 뉴스룸 / 기사 검토 / AI 질의. 개표 단계 선택은 실시간 실제 선거가 아닌 시뮬레이션이다.
기사 생성은 웹에서 Writer LLM 1회, CLI에서는 라우팅 호출이 추가된다. 실패 시 자동 재생성하지 않는다.
승인 전 원문과 근거를 직접 확인한다. 자동 검증 PASS는 게시 승인이나 완전한 사실 검증이 아니다.

## 테스트
```powershell
python -m unittest discover -s agent -p test_newsroom_v1.py -v
python -m compileall -q agent
```
Mock 테스트는 API를 호출하지 않는다. 기존 Agent Loop 테스트는 기존 API 키 설정이 필요하지만 mock 자체는 호출하지 않는다.
```powershell
python -m unittest discover -s agent -p test_agent_loop.py -v
```

수동 인수 테스트: 1/5/10단계 개표 확인, 5단계 기사 생성, 원문과 검증 결과 확인, 승인 또는 반려, 승인 파일 및 기록 확인, 중복 승인 차단, 잘못된 기사 승인 차단, AI 질의 확인. 비용이 발생하는 테스트는 직접 실행한다.

## 제한 사항
- 역할 기반 멀티 에이전트 워크플로우이며 모든 역할이 독립 LLM 에이전트인 것은 아니다.
- 기존 정규표현식 검증기는 모든 사실·문장·의미를 검증하지 못한다.
- CLI 일반 질문의 도구 선택은 LLM에 의존한다.
- 단일 로컬 사용자용이며 인증, 다중 프로세스 동시 승인, 트랜잭션 복구는 제공하지 않는다.
- 승인 기록은 개인정보를 포함할 수 있으므로 공개 저장소에 추가하지 않는다. 기존 추적 파일은 gitignore만으로 보호되지 않는다.
- 실제 모델 연결 및 Windows 브라우저 인수 테스트는 사용자 환경에서 확인해야 한다.
- v1.0 표시는 기능 개발 후보 버전이며 테스트 완료 후 정식 병합한다.

## 포트폴리오 요약
문제: 생성형 AI의 수치·출처 오류 및 승인 혼동.
해결: 기존 RAG와 정형 데이터 재사용, 검증 강제, 해시 기반 원문 확인, 사람 승인 분리.
성과 지표: v0.3에서 5단계 기사 기본·원본·RAG 검증 통과 및 사람 승인 성공. v1.0 테스트 결과는 실행 후 별도 기록한다.
