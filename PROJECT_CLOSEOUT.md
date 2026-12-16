# AIJ-P1 프로젝트 종료 및 보관 기록

**프로젝트 상태 `CLOSED`**

2026년 12월 16일. 기관 제출용 FastAPI 가상 선거 보도 시스템과 HANBIT AI NEWSROOM v1.0 출시 후보를 같은 작업 트리에 보존했다. 보관 산출물은 기존 34개와 추가된 WBS 및 시연 영상 2개를 합해 36개다. 승인된 Python 캐시 36개를 삭제했다. 두 시스템은 종료 점검에서 기존 Python 3.12.10 가상환경으로 다시 실행해 검증했다. [산출물 목록](DELIVERABLES_INDEX.md)

## 프로젝트 버전과 GitHub 상태

| 구분 | 보관 상태 |
|---|---|
| 기관 제출용 원본 | FastAPI 가상 선거 보도 시스템, 기관 STEP 10 통합 상태. 루트 실행 스크립트, `src/`·`data/`·`rag/`, 최종 보고서·발표자료 및 뉴스 영상 원본 보존 |
| AI Agent 확장 | HANBIT AI NEWSROOM v1.0 출시 후보. `agent/`에 Streamlit 웹과 CLI, `agent/README.md`에 v0.3 개발 이력, `agent/README_V1.md`에 v1.0 운영 가이드 보존 |
| `feature/newsroom-v1` | 최종 종료 문서 등록 브랜치. 종료 문서 커밋 직전 로컬과 GitHub의 기준 커밋은 `9be6707e188d00f9015d886da395c1a730c2b88e` |
| `main` | 종료 시점의 기준 커밋 `afdb652c7fd0e2de49ee1f5d2c9b639a0b1669cb`. 종료 문서 등록 범위에서 제외 |
| 작업 트리 | 기존 승인 로그 변경, 개인 개발 설정 및 로컬 보관 자료는 별도 보존 |

종료 시점의 개발 브랜치와 기준 커밋은 GitHub에서 확인했다. [AIJ-P1 GitHub 저장소](https://github.com/MBC-AIJ-Team/AIJ-P1)

### 최종 GitHub 등록 범위

| 판단 | 파일 | 근거 |
|---|---|---|
| 최종 등록 | `PROJECT_CLOSEOUT.md`, `DELIVERABLES_INDEX.md` | 버전, 검증 기록, 산출물 상대 경로와 해시를 문서로 보관 |
| 기존 경로에서 추적 중 | 루트 최종 보고서 DOCX·PDF, 발표자료 PPTX, `docs/screenshots/`, `agent/README*.md` 등 기존 사본 33개의 원본 | GitHub에서는 추적 중인 원본 경로를 사용하고, 중복 사본은 로컬 보관용으로 둔다. 최종 뉴스 영상 원본과 사본은 로컬 보관 항목에 포함된다. |
| 로컬 보관 | WBS 및 프로젝트 일정표, 최종 뉴스 MP4, 시연 MP4, `FILE_CLEANUP_PLAN.md`, 로컬 승인 로그 변경, `.vscode/`, 백업, 인증정보·로컬 실행환경 | 영상 두 개는 `.gitignore`의 `*.mp4` 규칙이 적용되고 둘 다 GitHub 일반 Git 파일 한도인 100 MiB를 초과한다. 나머지는 로컬 정리·설정·기록이다. |

승인된 등록 범위는 종료 문서 두 파일이다. [GitHub 대용량 파일 한도](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)

## 실행 환경 점검

- `.venv/pyvenv.cfg`는 사용자 영역에 설치된 Python 3.12.10을 참조한다. 제한된 실행 세션에서는 해당 설치 경로 접근이 거부됐다. 승인된 권한으로 기반 실행기와 `.venv/Scripts/python.exe`가 모두 3.12.10으로 동작하는 것을 확인했다.
- 기존 `.venv`와 `pyvenv.cfg`를 유지했다. 재설치·재생성·패키지 변경은 필요하지 않았다. `requirements.txt`와 `agent/requirements-web.txt`의 총 27개 조건을 설치 버전과 대조했고 모두 일치했다. `pip check`도 정상 종료했다.
- 실행 확인 버전은 FastAPI 0.162.5, Uvicorn 0.54.0, websockets 17.4, Streamlit 1.68.0, pandas 3.1.1이다. 테스트 프로세스에서는 `.env` 로딩을 비활성화하고 API 키를 비워 두었다. AI 생성·질의 테스트의 API 응답은 Mock을 사용했다.

### Windows에서 실행하는 방법

프로젝트 루트에서 PowerShell을 사용한다. 기관 제출용 기본 진입점은 `run_server.ps1`이다. 기본 포트가 이미 사용 중이면 아래 예시처럼 포트를 명시한다. 두 명령은 각각 별도 터미널에서 실행한다. 아래 8011·8511은 사용자 재실행 예시이며 이번 검증은 OS가 고른 포트를 사용했다.

```powershell
# 기관 제출용 FastAPI · http://127.0.0.1:8011/dashboard
$env:PYTHONPATH = "src;src\STEP4_Dashboard"
.\.venv\Scripts\python.exe -m uvicorn main:app --app-dir src/STEP4_Dashboard --host 127.0.0.1 --port 8011

# HANBIT AI NEWSROOM v1.0 · http://127.0.0.1:8511
.\.venv\Scripts\python.exe -m streamlit run agent/web_app.py --server.address 127.0.0.1 --server.port 8511 --browser.gatherUsageStats=false
```

데이터와 보관 기사만 조회하는 세션에서는 실행할 터미널에서 `PYTHON_DOTENV_DISABLED=1`을 설정하고 `OPENAI_API_KEY`를 비워 둘 수 있다. 이번 검증은 두 서버를 `127.0.0.1`의 50242·50243 포트에서 실행하고 테스트용 서버 프로세스만 종료했다.

## 실제 재실행 및 검증 결과

| 항목 | 실제 확인 결과 |
|---|---|
| FastAPI 개표 대시보드 | Uvicorn 기동 성공. 홈·대시보드 HTML·CSS·JS·개표 API 및 1·5·10단계 기사 조회까지 HTTP 8건 성공. 개표 API 150행 확인 |
| WebSocket 개표 시뮬레이션 | 실제 `/ws` 연결에서 시작, 일시정지 중 갱신 없음, 재개, 1~10단계 각 15행, 완료 통지 및 0단계 초기화 확인 |
| RAG 근거 검색 | 후보 3명 대표 질의에서 `DOC-002`, `DOC-003`, `DOC-004`가 각각 최상위 응답으로 반환됐다. 무관 질문 1건은 빈 결과를 반환했다. |
| 원본 데이터 | STEP2 검증기 통과. 150행·10단계·5개 구·3명 후보, 누적값과 비율 검증. 최종 전체 350,000표, 유효 346,500표, 무효 3,500표 |
| 저장 기사 자동 검증 | 기사 10건의 기본·원본·RAG 검증 통과. 고의 오류 샘플은 수치·데이터 행 ID 불일치로 승인 차단 |
| HANBIT AI NEWSROOM v1.0 | Streamlit 실제 서버의 홈과 상태 엔드포인트 응답. AppTest에서 네 탭의 표시와 개표 단계 변경 확인. 1단계 9.94%·34,455표, 5단계 49.85%·172,710표, 10단계 100%·346,500표 |
| 무료 자동 테스트 | `unittest`로 28개 통과, 실패·오류·건너뜀 0. 기사 생성·질의 응답은 Mock, 편집자 결정은 테스트용 임시 데이터로 검증 |
| 구문과 라이브러리 | 현행 Python 소스·테스트·제작 스크립트 51개를 바이트코드 파일 생성 없이 메모리에서 컴파일. 대시보드 JS `node --check`, `pip check`, 의존성 조건 27개 확인 통과 |

최종 유효투표 검증의 첫 화면 확인은 350,000표를 예상값으로 두어 실패했다. 350,000표는 전체 투표수이며, 원본 검증기와 교차 확인한 유효투표 346,500표를 기준으로 다시 실행해 통과했다. FastAPI는 실제 HTTP·WebSocket과 정적 자산 응답을 검증했다. 브라우저에서 Plotly 그래프 렌더링, 모바일 화면, 실서비스 AI API 호출과 실제 편집자의 승인·반려 작업은 이번 검증 범위 밖이다.

## 정리 전후 구조와 용량

정리 전 기준은 승인된 조사 스냅샷에 `FILE_CLEANUP_PLAN.md`를 포함한 수치다. 하위 원본 폴더 전체 트리는 로컬 정리 계획의 1절에 있다.

```text
정리 전 AIJ-P1/
├── .git/, .streamlit/, .venv/, .vscode/, __pycache__/
├── agent/, backup/, data/, docs/, name_change_backup_20261120_164648/
├── presentation/, rag/, reports/, src/, tests/, video/
└── 루트 실행·설정·문서와 FILE_CLEANUP_PLAN.md

정리 후 AIJ-P1/
├── 기존 디렉터리와 루트 원본 파일
├── FILE_CLEANUP_PLAN.md
├── PROJECT_CLOSEOUT.md
├── DELIVERABLES_INDEX.md
└── deliverables/
    ├── 01_기획_및_WBS/
    ├── 02_시스템_설계/
    ├── 03_데이터_분석/
    ├── 04_테스트_및_검증/
    ├── 05_최종_보고서/
    ├── 06_발표자료/screenshots/
    ├── 07_최종_뉴스영상/
    ├── 08_프로젝트_시연영상/
    └── 09_AI_Agent_확장개발/
```

| 범위 | 정리 전 파일 수 | 정리 전 바이트 | 정리 후 파일 수 | 정리 후 바이트 |
|---|---:|---:|---:|---:|
| 전체 | 22,106 | 1,446,802,677 | 22,126 | 2,001,495,101 |
| 프로젝트 (`.git`·`.venv` 제외) | 438 | 610,531,125 | 440 | 1,165,178,955 |
| 보관 산출물 | 0 | 0 | 36 | 554,860,481 |
| 프로젝트 Python 캐시 | 36 | 237,387 | 0 | 0 |

용량은 파일 길이 기준이다. 전체 집계에는 `.git/`과 `.venv/`의 파일도 포함된다. 두 폴더는 파일 수와 용량만 집계했다. `.venv`는 두 스냅샷 모두 파일 21,562개·792,000,856 B다.

기존 사본 34개는 이번에도 원본과 크기 및 SHA-256이 모두 일치했다. 기존 중복 23그룹의 53개 파일과 캐시를 제외한 기존 프로젝트 파일 401개는 최초 종료 점검에서 보존을 확인했다. 승인 로그의 기존 변경을 보존했다. [전체 산출물 목록](DELIVERABLES_INDEX.md)

### 삭제한 Python 캐시

승인 목록의 `.pyc`만 삭제했다. 대응 소스 36개는 모두 남아 있고, 테스트 종료 후 프로젝트 영역에서 `.pyc` 파일은 발견되지 않았다. 빈 캐시 디렉터리는 보존했다.

<details>
<summary>삭제한 캐시 36개 상세 목록</summary>

| 프로젝트 루트 기준 상대 경로 | 바이트 |
|---|---:|
| `__pycache__/step8_female_led_animation.cpython-312.pyc` | 8,406 |
| `__pycache__/step8_led_animation_all.cpython-312.pyc` | 9,027 |
| `agent/__pycache__/agent.cpython-312.pyc` | 5,364 |
| `agent/__pycache__/article_storage.cpython-312.pyc` | 3,842 |
| `agent/__pycache__/config.cpython-312.pyc` | 1,906 |
| `agent/__pycache__/human_review.cpython-312.pyc` | 3,915 |
| `agent/__pycache__/main.cpython-312.pyc` | 3,927 |
| `agent/__pycache__/news_prompts.cpython-312.pyc` | 4,450 |
| `agent/__pycache__/news_tools.cpython-312.pyc` | 9,592 |
| `agent/__pycache__/newsroom.cpython-312.pyc` | 6,613 |
| `agent/__pycache__/prompts.cpython-312.pyc` | 7,075 |
| `agent/__pycache__/review_service.cpython-312.pyc` | 10,174 |
| `agent/__pycache__/test_agent_loop.cpython-312.pyc` | 8,338 |
| `agent/__pycache__/test_agent_response.cpython-312.pyc` | 4,068 |
| `agent/__pycache__/test_llm.cpython-312.pyc` | 2,128 |
| `agent/__pycache__/test_news_validation.cpython-312.pyc` | 19,804 |
| `agent/__pycache__/test_newsroom_v1.cpython-312.pyc` | 5,194 |
| `agent/__pycache__/test_tool_calling.cpython-312.pyc` | 3,581 |
| `agent/__pycache__/test_tool_registry.cpython-312.pyc` | 2,204 |
| `agent/__pycache__/test_tools.cpython-312.pyc` | 2,946 |
| `agent/__pycache__/test_web_app.cpython-312.pyc` | 2,943 |
| `agent/__pycache__/tool_executor.cpython-312.pyc` | 2,459 |
| `agent/__pycache__/tool_schema.cpython-312.pyc` | 3,633 |
| `agent/__pycache__/tools.cpython-312.pyc` | 6,032 |
| `agent/__pycache__/web_app.cpython-312.pyc` | 27,654 |
| `src/STEP3_Analysis/__pycache__/analyze_election.cpython-312.pyc` | 13,307 |
| `src/STEP4_Dashboard/__pycache__/main.cpython-312.pyc` | 12,102 |
| `src/STEP5_WebSocket/__pycache__/election_stream.cpython-312.pyc` | 2,045 |
| `src/STEP5_WebSocket/__pycache__/websocket_manager.cpython-312.pyc` | 1,944 |
| `src/STEP6_RAG/__pycache__/article_generator.cpython-312.pyc` | 5,078 |
| `src/STEP6_RAG/__pycache__/document_loader.cpython-312.pyc` | 2,154 |
| `src/STEP6_RAG/__pycache__/llm_article_generator.cpython-312.pyc` | 4,849 |
| `src/STEP6_RAG/__pycache__/rag_search.cpython-312.pyc` | 3,232 |
| `src/STEP6_RAG/__pycache__/test_api_key.cpython-312.pyc` | 978 |
| `src/STEP7_Validation/__pycache__/article_approval.cpython-312.pyc` | 9,226 |
| `src/STEP7_Validation/__pycache__/article_validator.cpython-312.pyc` | 17,197 |

</details>

## 최종 뉴스 영상 비교

| 버전 | 위치 | 파일 크기 | SHA-256 |
|---|---|---:|---|
| 현재 최종판 | `video/output/` 원본, `deliverables/07_최종_뉴스영상/` 사본, 기존 공유 보관본 | 372,217,307 B | `d3a04f36e6cd5d521f6d29682e3abbbc08cc906c998a6d145099bf615ac1d002` |
| 초기 업로드 | 2026년 11월 25일 공유 보관본 | 372,304,248 B | `7816d59f65f73c07496a9e8b8f7c668554a933e89d9924a211c6288332c1574c` |

현재 로컬 원본은 410.018초, 1920×1080, 30 fps, H.264와 AAC 스테레오 44.1 kHz다. 현재 Drive 공유본은 파일 크기와 SHA-256이 로컬 원본 및 사본과 일치한다. README의 372,304,248 B는 확인된 초판 크기다. Git 커밋 `3d77612`에서 수정 업로드 링크로 바뀌었고, README에는 초판 크기가 남아 현재판과 86,941 B 차이가 난다. 초판은 기존 Drive 위치에, 현재판은 기존 로컬 원본과 공유본에 보존했다. 초판과 현재판의 장면·인코딩 차이 및 외부 사용자의 공유 링크 접근 여부는 확인하지 않았다.

## 최종 산출물 현황과 누락

- `deliverables/01_기획_및_WBS/03_AIJ-P1_WBS_및_프로젝트_일정표_v1.0.xlsx`는 17,989 B다. `deliverables/08_프로젝트_시연영상/AIJ-P1_프로젝트_시연영상_v1.0.mp4`는 177,260,058 B이며, 영상 메타데이터는 170.467초와 1908×1020이다. 두 파일의 존재·크기·SHA-256을 확인했다. 시연 영상의 길이와 해상도는 컨테이너 메타데이터 기준이다. [추가 산출물의 SHA-256](DELIVERABLES_INDEX.md#추가-산출물의-sha-256)
- 확인 대상 필수 제출 산출물의 누락은 없다. 최종 보고서, 발표자료, WBS, 뉴스 영상, 시연 영상과 확장 개발 가이드를 보관 중이다.
- `AIJ-P1_개발대화_정리.docx`는 미확보 상태의 선택 참고 자료다. 필수 산출물 누락 목록에서 제외한다.

## 참고 사항

- 기존 README의 최종 뉴스 크기는 Drive 초판 수치다. README의 STEP 10 화면 검산 표도 350,000표를 유효투표수로 표기하고 있어 원본 데이터 검증 결과와 구분한다. 종료 문서에는 확인된 현행 파일 크기와 유효투표 346,500표를 기록했다.
- 외부 포트폴리오에 공유할 때는 공유 권한을 별도로 확인한다. 실제 AI API를 포함한 사용 및 사람 승인 절차의 전체 검증은 필요한 경우 별도로 진행한다.
