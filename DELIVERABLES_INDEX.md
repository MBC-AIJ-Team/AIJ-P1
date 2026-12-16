# AIJ-P1 최종 산출물 목록

2026년 12월 16일. 보관 산출물 36개, 554,860,481 B. 기존 사본 34개는 원본과 크기 및 SHA-256이 일치한다. 추가된 WBS와 시연 영상 2개는 현재 파일의 크기와 SHA-256을 아래에 기록했다. 표의 상대 경로는 프로젝트 루트 기준이다. 원본 위치와 폴더 분류 근거는 로컬 `FILE_CLEANUP_PLAN.md`에 있다.

## 기관 제출용 FastAPI 가상 선거 보도 시스템

WBS와 프로젝트 일정표, 최종 보고서 두 형식, 발표자료와 화면 증빙, 최종 뉴스 영상, 프로젝트 시연 영상을 포함한다. 기획·설계, 데이터 분석, 테스트 문서는 작성 시점과 평가 범위에 맞춰 근거 자료로 보관한다.

| 파일명 | 프로젝트 루트 기준 상대 경로 | 용도 | 버전·시점 | 파일 크기 (B) | 확인 상태 |
|---|---|---|---|---:|---|
| `03_AIJ-P1_WBS_및_프로젝트_일정표_v1.0.xlsx` | `deliverables/01_기획_및_WBS/03_AIJ-P1_WBS_및_프로젝트_일정표_v1.0.xlsx` | 전체 프로젝트 일정과 WBS | v1.0 | 17,989 | 사용자 추가본. XLSX 구조 및 SHA-256 확인 |
| `AIJ_P1_요구사항_정의서_v1.0.docx` | `deliverables/01_기획_및_WBS/AIJ_P1_요구사항_정의서_v1.0.docx` | 기관 요구사항 및 범위 | v1.0 · 정적 확인 기반 초안 | 40,499 | 원본·사본 SHA-256 일치 |
| `AIJ_P1_프로젝트 기획서.docx` | `deliverables/01_기획_및_WBS/AIJ_P1_프로젝트 기획서.docx` | 기관 과제 제안과 일정 개요 | v1.0 · 2026-11-11 | 1,715,816 | 원본·사본 SHA-256 일치 |
| `AIJ_P1_API_명세서_v1.0.docx` | `deliverables/02_시스템_설계/AIJ_P1_API_명세서_v1.0.docx` | FastAPI·WebSocket 인터페이스 | v1.0 · 11월 기준 | 42,052 | 원본·사본 SHA-256 일치 |
| `AIJ_P1_ERD_설계_v1.0.md` | `deliverables/02_시스템_설계/AIJ_P1_ERD_설계_v1.0.md` | 논리 ERD 기술 검토용 | v1.0 | 4,482 | 원본·사본 SHA-256 일치 |
| `AIJ_P1_ERD_설계서_v1.0.docx` | `deliverables/02_시스템_설계/AIJ_P1_ERD_설계서_v1.0.docx` | 현행 데이터 구조와 SQLite 전환 제안 | v1.0 | 39,199 | 원본·사본 SHA-256 일치 |
| `AIJ_P1_RAG_문서_검색구조_설계서_v1.0.docx` | `deliverables/02_시스템_설계/AIJ_P1_RAG_문서_검색구조_설계서_v1.0.docx` | 정책 문서 및 키워드 검색 구조 | v1.0 | 39,816 | 원본·사본 SHA-256 일치 |
| `AIJ_P1_프롬프트_설계서_v1.0.docx` | `deliverables/02_시스템_설계/AIJ_P1_프롬프트_설계서_v1.0.docx` | 기사 생성 지침과 출력 구조 | v1.0 | 39,701 | 원본·사본 SHA-256 일치 |
| `AIJ_P1_화면_설계서_v1.0.docx` | `deliverables/02_시스템_설계/AIJ_P1_화면_설계서_v1.0.docx` | FastAPI 대시보드 화면과 동작 | v1.0 · 11월 기준 | 40,933 | 원본·사본 SHA-256 일치 |
| `data_dictionary.csv` | `deliverables/03_데이터_분석/data_dictionary.csv` | STEP2 필드 정의 | 별도 버전 표기 없음 | 1,749 | 원본·사본 SHA-256 일치 |
| `analysis_result.json` | `deliverables/03_데이터_분석/analysis_result.json` | STEP3 집계 결과 | STEP3 | 327 | 원본·사본 SHA-256 일치 |
| `candidate_summary.csv` | `deliverables/03_데이터_분석/candidate_summary.csv` | 후보별 집계 | STEP3 | 123 | 원본·사본 SHA-256 일치 |
| `election_analysis_report.txt` | `deliverables/03_데이터_분석/election_analysis_report.txt` | 개표 데이터 분석 요약 | STEP3 | 1,106 | 원본·사본 SHA-256 일치 |
| `regional_summary.csv` | `deliverables/03_데이터_분석/regional_summary.csv` | 지역별 집계 | STEP3 | 183 | 원본·사본 SHA-256 일치 |
| `step_trend.csv` | `deliverables/03_데이터_분석/step_trend.csv` | 단계별 개표 추이 | STEP3 | 243 | 원본·사본 SHA-256 일치 |
| `vote_trend.png` | `deliverables/03_데이터_분석/vote_trend.png` | 개표 추이 그래프 | STEP3 | 97,320 | 원본·사본 SHA-256 일치 |
| `STEP9_Integration_Test.md` | `deliverables/04_테스트_및_검증/STEP9_Integration_Test.md` | 대표 통합 테스트 기록 | STEP9-1 · 2026-11-25 | 4,134 | 원본·사본 SHA-256 일치 |
| `validation_result.txt` | `deliverables/04_테스트_및_검증/validation_result.txt` | STEP2 데이터 검증 기록 | STEP2 | 260 | 원본·사본 SHA-256 일치 |
| `AIJ_P1_AI_성능_평가_보고서_v1.0.docx` | `deliverables/04_테스트_및_검증/AIJ_P1_AI_성능_평가_보고서_v1.0.docx` | RAG 검색 재현 및 기사 대조 | v1.0 · 제한적 평가 | 40,021 | 원본·사본 SHA-256 일치 |
| `AIJ_P1_RAG_평가데이터셋_v1.0.csv` | `deliverables/04_테스트_및_검증/AIJ_P1_RAG_평가데이터셋_v1.0.csv` | 검색 평가 문항과 판정 근거 | v1.0 | 2,326 | 원본·사본 SHA-256 일치 |
| `AIJ_P1_STEP8_뉴스대본_수치검증_결과서_v1.0.docx` | `deliverables/04_테스트_및_검증/AIJ_P1_STEP8_뉴스대본_수치검증_결과서_v1.0.docx` | 뉴스 텍스트 대본 20개 검증 기록 | v1.0 | 38,861 | 원본·사본 SHA-256 일치 |
| `AIJ_P1_STEP8_대본20개_검증표_v1.0.csv` | `deliverables/04_테스트_및_검증/AIJ_P1_STEP8_대본20개_검증표_v1.0.csv` | 장면별 대본 수치 검증 근거 | v1.0 | 1,840 | 원본·사본 SHA-256 일치 |
| `AIJ_P1_기사검증_평가데이터셋_v1.0.csv` | `deliverables/04_테스트_및_검증/AIJ_P1_기사검증_평가데이터셋_v1.0.csv` | 기사 검증 평가 자료 | v1.0 | 531 | 원본·사본 SHA-256 일치 |
| `AIJ_P1_통합테스트_결과서_v1.0.docx` | `deliverables/04_테스트_및_검증/AIJ_P1_통합테스트_결과서_v1.0.docx` | 제출 과정의 통합 테스트 기록 | v1.0 · 2026-11-23 중간 기록 | 39,549 | 원본·사본 SHA-256 일치 |
| `AIJ_P1_평가결과_v1.0.json` | `deliverables/04_테스트_및_검증/AIJ_P1_평가결과_v1.0.json` | RAG·기사 평가 결과 데이터 | v1.0 | 7,100 | 원본·사본 SHA-256 일치 |
| `test_result.md` | `deliverables/04_테스트_및_검증/test_result.md` | WebSocket 구현 점검 기록 | STEP5 · 2026-11-13 | 2,393 | 원본·사본 SHA-256 일치 |
| `AIJ_P1_Final_Report.docx` | `deliverables/05_최종_보고서/AIJ_P1_Final_Report.docx` | 기관 최종 보고서 편집본 | 최종 보고서 | 643,701 | 원본·사본 SHA-256 일치 |
| `AIJ_P1_Final_Report.pdf` | `deliverables/05_최종_보고서/AIJ_P1_Final_Report.pdf` | 기관 최종 보고서 열람본 | 최종 보고서 | 1,060,183 | 원본·사본 SHA-256 일치 |
| `AIJ_P1_Presentation.pptx` | `deliverables/06_발표자료/AIJ_P1_Presentation.pptx` | 기관 발표자료 12슬라이드 | 제출용 발표자료 | 632,430 | 원본·사본 SHA-256 일치 |
| `dashboard_step01.png` | `deliverables/06_발표자료/screenshots/dashboard_step01.png` | 개표 1단계 화면 증빙 | STEP10 검증 자료 | 250,733 | 원본·사본 SHA-256 일치 |
| `dashboard_step05.png` | `deliverables/06_발표자료/screenshots/dashboard_step05.png` | 개표 5단계 화면 증빙 | STEP10 검증 자료 | 277,258 | 원본·사본 SHA-256 일치 |
| `dashboard_step10.png` | `deliverables/06_발표자료/screenshots/dashboard_step10.png` | 개표 10단계 화면 증빙 | STEP10 검증 자료 | 284,112 | 원본·사본 SHA-256 일치 |
| `AIJ_P1_2026_한빛시_시장선거_AI가상개표특집_final.mp4` | `deliverables/07_최종_뉴스영상/AIJ_P1_2026_한빛시_시장선거_AI가상개표특집_final.mp4` | 기관 최종 뉴스 영상 | final · 2026-11-26 로컬본 | 372,217,307 | 원본·사본·Drive SHA-256 일치 |
| `AIJ-P1_프로젝트_시연영상_v1.0.mp4` | `deliverables/08_프로젝트_시연영상/AIJ-P1_프로젝트_시연영상_v1.0.mp4` | 프로젝트 실행 시연 | v1.0 | 177,260,058 | 사용자 추가본. MP4 메타데이터 및 SHA-256 확인 |

최종 뉴스 영상 원본은 `video/output/AIJ_P1_2026_한빛시_시장선거_AI가상개표특집_final.mp4`다. 로컬 원본·제출 사본·기존 공유 보관본의 파일 크기와 SHA-256이 같다.

2026년 11월 25일 초판(372,304,248 B, SHA-256 `7816d59f65f73c07496a9e8b8f7c668554a933e89d9924a211c6288332c1574c`)은 기존 공유 위치에 보존했다. 현재 제출 폴더에는 이튿날 수정한 현행판 사본(372,217,307 B)을 수록했다.

## HANBIT AI Agent 확장 개발

`agent/README.md`는 v0.3 CLI 이력, `agent/README_V1.md`는 HANBIT AI NEWSROOM v1.0 출시 후보 가이드다. 웹과 CLI의 실행 소스는 프로젝트 `agent/`에 보존한다.

| 파일명 | 프로젝트 루트 기준 상대 경로 | 용도 | 버전·시점 | 파일 크기 (B) | 확인 상태 |
|---|---|---|---|---:|---|
| `README.md` | `deliverables/09_AI_Agent_확장개발/README.md` | CLI Agent 구조와 개발 이력 | v0.3 | 7,556 | 원본·사본 SHA-256 일치 |
| `README_V1.md` | `deliverables/09_AI_Agent_확장개발/README_V1.md` | Streamlit 뉴스룸 실행법과 기술 검토 자료 | v1.0 출시 후보 | 8,590 | 원본·사본 SHA-256 일치 |

## 추가 산출물의 SHA-256

| 파일명 | SHA-256 |
|---|---|
| `03_AIJ-P1_WBS_및_프로젝트_일정표_v1.0.xlsx` | `4181EE14AD7B01D828B16B8F7914290A92EAEF5BC1060290C16DBC6F04F2A5BB` |
| `AIJ-P1_프로젝트_시연영상_v1.0.mp4` | `B44C04A74A170CDCD2D6D88D95A5FCCA82EE22340F077DAB9BAF1E7B1E35C2D2` |

추가본의 SHA-256은 현재 보관 파일의 기준값이다. 시연 영상의 메타데이터는 길이 170.467초, 1908×1020, H.264 영상과 AAC 오디오다.

## 필수 산출물 누락 및 참고 자료

확인 대상 필수 제출 산출물의 누락은 없다. `AIJ-P1_개발대화_정리.docx`는 개발 의사결정과 대화 이력에 관한 선택 참고 자료다. 프로젝트 안에서 미확보 상태이며 필수 제출 산출물 집계에서 제외한다.
