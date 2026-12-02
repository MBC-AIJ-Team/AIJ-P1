# HANBIT AI NEWSROOM v1.0 출시 후보

HANBIT AI NEWSROOM은 가상의 한빛시 시장 선거를 다루는 교육용 데이터 저널리즘 도구다. 이몽룡, 심청, 홍길동 후보의 10단계 개표 데이터를 분석하고, 원본 개표 수치와 정책 문서에 근거한 AI 기사 초안을 편집자에게 전달한다.

## 설치 및 실행

Windows PowerShell의 프로젝트 루트에서 기존 Python 3.12.10 가상환경을 사용한다. 의존성이 이미 설치되어 있으면 바로 실행할 수 있다.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r agent/requirements-web.txt
.\.venv\Scripts\python.exe -m streamlit run agent/web_app.py --server.address 127.0.0.1 --browser.gatherUsageStats=false
```

브라우저에서 터미널에 표시되는 로컬 주소를 연다. 기본 포트는 8501이다. 기사 작성과 AI 질의는 기존 `.env`의 `OPENAI_API_KEY`와 `OPENAI_MODEL` 설정을 사용한다. 개표 조회, 저장 기사 읽기, 자동 재검증, 사람 편집 기능은 API 없이 사용할 수 있다.

```powershell
.\.venv\Scripts\python.exe agent/main.py
```

CLI의 `/articles`는 기사 목록을 열고 `/review`는 기사 원문, 기존 결정 및 이력을 보여준다. CLI와 웹은 동일한 편집자 결정 서비스에 연결된다.

## 편집 흐름

```mermaid
flowchart LR
    UI[Streamlit 웹 · CLI] --> S[Supervisor]
    CSV[개표 CSV · 요약 JSON] --> R[Research]
    DOC[정책 문서 JSON] --> R
    S --> R --> W[Writer · Responses API]
    W --> D[로컬 기사 초안]
    D --> F[FactCheck · 단일 원문 스냅샷]
    CSV --> F
    DOC --> F
    F -->|통과 및 SHA-256 일치| H[사람 편집자]
    F -->|실패| B[승인 차단 · 사람 반려 가능]
    H -->|재검증 후 승인| A[승인 기사 및 결정 기록]
    H -->|반려| J[반려 기록]
    B -->|사람 반려| J
```

- **자료 조사와 RAG**는 단계별 개표 행을 집계하고, 후보명과 검색어를 기반으로 정책 문서를 찾는다. 개표 출처, 기준시각, 후보 ID, 문서 출처를 교차 확인한다.
- **Writer**는 수치, 기사 형식, 가상 선거 표시와 문서 ID 인용 규칙을 프롬프트에 전달한다. 웹 뉴스룸에서 작성 요청을 하면 작성용 Responses API를 한 번 호출한다. AI 질의에서 기사를 요청하면 도구 선택을 위한 호출이 추가될 수 있다.
- **FactCheck**는 동일한 기사 바이트에서 읽은 원문을 대상으로 기본 형식, CSV·JSON 개표 자료, 후보·공약·문서 ID 연결을 검사한다. 검증 통과와 SHA-256 원문 확인이 모두 끝나면 저장된 원문을 출력한다.
- **Human Editor**는 원문과 수치, RAG 근거, 중립성, 가상 표시를 확인하고 이름과 결정 사유를 입력한다. 승인 직전에 세 검증을 다시 실행하고 저장 직전에 편집자가 본 원문 해시를 재확인한다.
- **사용량**은 SDK 호출 시도 횟수와 응답의 입력·출력·전체 토큰을 표시한다. 실패 등으로 수신하지 못한 토큰은 미집계로 표시한다. SDK 내부 재시도 및 실제 청구액과는 차이가 날 수 있다.

## 대시보드

| 화면 | 용도 |
|---|---|
| 개표 현황 | 현재 단계, 개표율, 유효투표수 및 선두를 확인한다. 후보별 득표율과 1~10단계 추이를 비교한다. |
| AI 뉴스룸 | 현재 단계로 기사를 만들고 자료 조사·작성·자동 검증 진행 상태, RAG 근거, API 사용량을 확인한다. |
| 기사 검토 | 기사 단계와 현재 대시보드 단계를 함께 확인하고 상태별로 기사를 찾는다. 자동 재검증, 근거 조회, 기사 원문 다운로드, 승인·반려와 이력 조회를 지원한다. |
| AI 질의 | 개표 데이터, 후보자, 정책에 관한 질의를 처리하고 사용량을 표시한다. 일반 답변은 Markdown으로 읽고, 검증된 기사는 평문으로 확인한다. |

## 파일 구조와 로컬 기록

| 경로 | 역할 |
|---|---|
| `agent/web_app.py`, `.streamlit/config.toml` | Streamlit 대시보드와 뉴스룸 테마 |
| `agent/agent.py`, `tool_schema.py`, `tool_executor.py` | Responses API 도구 선택·실행과 호출 제한 |
| `agent/newsroom.py`, `news_tools.py`, `news_prompts.py` | 조사, 작성, 자동 검증과 원문 출력 |
| `agent/article_storage.py`, `review_service.py`, `human_review.py` | 원문 스냅샷, 로컬 편집자 결정, CLI |
| `data/STEP2_Data/` | 원본 개표 CSV·요약·정책과 데이터 점검기 |
| `src/STEP3_Analysis/`, `STEP4_Dashboard/`, `STEP5_WebSocket/` | 기존 분석, FastAPI 대시보드, 개표 시뮬레이션 |
| `src/STEP6_RAG/`, `STEP7_Validation/` | 정책 검색, 근거 수집, 기사 검증·승인 스크립트 |

UUID가 붙은 v1.0 초안은 `rag/agent_articles/`에 저장한다. 새 승인 기록은 `rag/approved/approved_<기사 ID>.json`에 승인 원문과 함께 기록하며, 반려 기록은 `rag/rejected/<기사 ID>.json`에서 조회한다. 기사별 파일 잠금이 웹과 CLI의 동시 결정을 조정한다. 기존 `rag/approval_log.jsonl` 및 승인본은 v1.0 화면에서 계속 읽을 수 있다. 단계별 보관 기사를 쓰는 기존 FastAPI 경로는 기존 로그 형식을 사용한다. 로컬 검토 기록과 편집자 정보는 공개 산출물에서 제외한다.

## 무료 검증 방법

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s agent -v
.\.venv\Scripts\python.exe data/STEP2_Data/validate_data.py
.\.venv\Scripts\python.exe src/STEP7_Validation/article_validator.py --all
.\.venv\Scripts\python.exe -m compileall -q agent src
.\.venv\Scripts\python.exe -m pip check
```

### 출시 후보 검증 결과

2026.12.02 Windows 11의 기존 Python 3.12.10 및 Streamlit 1.68.0에서 실행했다. 원본 데이터와 보관 기사, FastAPI, 대시보드 단계 전환 결과는 출시 후보의 기존 검증에서 확인했다.

| 검증 | 실제 결과 |
|---|---|
| 무료 자동 테스트 | Markdown 수정 후 28개 통과. 일반 답변의 Markdown 렌더링과 HTML 비활성화, 검증 기사의 평문 표시를 추가로 확인했다. 기존 테스트에서 잘못된 입력, 생성 실패, 원본·RAG 불일치, 검증 원문 일치, 중복·동시 결정, 기사 변경 감지, 반려 이력도 확인했다. |
| 도구 연결 | 스키마와 레지스트리의 도구 5개 일치. 개표 → 후보 → 정책 문서 조회 연동 통과. |
| 원본 데이터 | 10단계, CSV 150행 검증 통과. 5단계 개표율 49.85%, 유효투표수 172,710표. |
| 보관 기사 | 단계별 기사 10건의 기본·원본·RAG 검증 통과. 별도의 과거 로컬 초안 1건은 RAG 후보·공약 연결 검증 실패를 확인했다. |
| Streamlit | 로컬 Agent API에서 1·5·10단계 지표·차트, 네 화면, 검토 기사 단계 표기 및 자동 재검증 동작 확인. |
| FastAPI | 기존 홈·대시보드·개표·저장 기사 HTTP 응답과 WebSocket 시작·일시정지·초기화 점검 통과. |
| 코드 컴파일 및 의존성 | 수정 후 `compileall` 통과. 기존 검증에서 `pip check` 통과. |

최종 사용자 검수에서는 화면 디자인, 개표 지표와 후보별 그래프, 기사 생성·검증과 RAG 근거, 승인·반려 메뉴, 다운로드, AI 질의응답을 확인했다. Markdown 수정 후의 기사 작성과 질의 자동 테스트는 Mock을 사용했다.

## 한계와 향후 개선

자동 검증의 범위는 정규식으로 인식 가능한 수치와 표현, 원본과 문서의 연결까지다. 현재 정책 문서는 규모가 작고 키워드 검색에 적합하다. 편집자가 모든 수치, 사실과 문맥을 검토한다. 향후에는 문장별 구조화된 주장 검증과 RAG 검색 평가 데이터셋을 추가할 수 있다.

로컬 환경의 편집자 이름은 수기 입력이다. 기사 파일과 결정 기록은 로컬의 하드 링크를 지원하는 파일시스템을 사용한다. 공동 운영을 위해서는 로그인, 편집 권한과 트랜잭션 저장소가 필요하다.

## 포트폴리오 소개

교육용 가상 선거 10단계와 정책 문서를 결합해 기사 생성부터 자동 팩트체크, 사람 승인까지 구현했습니다. Python 역할 분담과 OpenAI Tool Calling을 연결하고, CSV·JSON 교차검증과 SHA-256으로 화면에 표시한 기사와 승인 대상 원문을 확인했습니다. Streamlit에서 후보별 득표율 추이, 인용 근거, 승인·반려 이력과 API 사용량을 확인할 수 있습니다.
