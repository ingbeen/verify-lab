# INDEX — 문서 지도

> **위치만 적습니다.** 각 문서가 무엇을 말하는지는 그 문서의 머리말과 목차가 말합니다 —
> 여기에 요약을 두면 원문과 두 벌이 되고 한쪽이 낡습니다.
>
> 진입 순서의 SoT 는 [../.claude/rules/session-bootstrap.md](../.claude/rules/session-bootstrap.md) 입니다.
> `docs/`·`reference/` 에 파일을 더하거나 지우면 이 지도도 고칩니다(작업 문서 `docs/plan/` 은 빼고) —
> `tests/test_index.py` 가 링크 실재와 등록 누락을 양방향으로 검사합니다.

---

## 1. 규칙 문서

| 문서 | 담당 | 로드 |
| --- | --- | --- |
| [../CLAUDE.md](../CLAUDE.md) | 측정의 원칙 · 후보 판정 기준 · 프로젝트 전반 규칙 | 항상 |
| [MEMORY.md](MEMORY.md) | 모르면 틀리는 작업 방식 — 다른 문서에 자리가 없는 것만 | 항상 (`CLAUDE.md` 가 `@import`) |
| [../.claude/rules/session-bootstrap.md](../.claude/rules/session-bootstrap.md) | 세션 진입 순서 | 항상 |
| [../src/verify_lab/CLAUDE.md](../src/verify_lab/CLAUDE.md) | 계층 구조 · 상수 관리 · 절대 원칙 · 데이터 저장 · 매매법 이름 계약 · 계층 계약 색인 | `src/verify_lab/` 를 Read 할 때 |
| [../.claude/rules/layer-execution.md](../.claude/rules/layer-execution.md) | 매매 계층 구성 · 매매 산출물 계약 | `src/verify_lab/{execution,studies}/**` · `src/verify_lab/measure/screening.py` · `src/verify_lab/report/{constants,run_summary,writer}.py` 를 Read 할 때 |
| [../.claude/rules/layer-data.md](../.claude/rules/layer-data.md) | 받은 사본 규칙 · 단일 값 시계열 계약 | `src/verify_lab/{data,execution,studies}/**` · `src/verify_lab/common_constants.py` · `src/verify_lab/report/copy_check.py` 를 Read 할 때 |
| [../.claude/rules/layer-measure.md](../.claude/rules/layer-measure.md) | forward return · 베이스라인·통계 · 비중첩 표본 계약 | `src/verify_lab/{measure,execution,studies}/**` 를 Read 할 때 |
| [../.claude/rules/layer-report.md](../.claude/rules/layer-report.md) | 출력 계약 | `src/verify_lab/{report,execution,studies}/**` 를 Read 할 때 |
| [../.claude/rules/layer-studies.md](../.claude/rules/layer-studies.md) | 이벤트 정의 · 실행 계층 · 이벤트가 없는 검증의 계약 | `src/verify_lab/studies/**` 를 Read 할 때 |
| [../scripts/CLAUDE.md](../scripts/CLAUDE.md) | CLI 계층 책임 · 인자 정책 | `scripts/` 를 Read 할 때 |
| [../tests/CLAUDE.md](../tests/CLAUDE.md) | 필수 테스트 · 허용오차 · 파일 격리 | `tests/` 를 Read 할 때 |
| [../.claude/rules/docs.md](../.claude/rules/docs.md) | 살아있는 문서의 역할 · 시제 · 게이트 값을 적지 않는 규약 · 남길 자리 · 작업 문서 `docs/plan/` | `docs/**` 를 Read 할 때 |
| [../.claude/rules/research.md](../.claude/rules/research.md) | 결과 문서 형식 | `docs/{검증,매매,조사}/**` 를 Read 할 때 |
| [../.claude/rules/trading.md](../.claude/rules/trading.md) | 매매 규칙 계층의 예외와 제약 · 요청 시 넣는 비용 값 | `docs/{검증,매매,조사}/**` · `src/verify_lab/{execution,studies}/**` 를 Read 할 때 |
| [../.claude/rules/reference.md](../.claude/rules/reference.md) | reference 폴더 읽기 전용 | `reference/**` 를 Read 할 때 |
| [../.claude/rules/charts.md](../.claude/rules/charts.md) | 판단용 차트 — 눈으로 보는 확인 · plotly 함정 · 설명 블록을 두지 않는다 | `scripts/chart_*.py` · `src/verify_lab/studies/**/chart*` 를 Read 할 때 |
| `~/.claude/rules/python.md` (전역 — 저장소 밖이라 링크하지 않음) | 파이썬 코딩 표준 · 반올림 · 로깅 | `**/*.py` 를 Read 할 때 |
| `~/.claude/rules/python-tests.md` (전역) | 테스트 공통 규칙 | 테스트 파일(`tests/**` · `test_*.py` · `conftest.py`)을 Read 할 때 |

경로 규칙은 **`Read` 도구로 열 때만** 주입됩니다 — 셸로 읽으면 따라오지 않습니다(전역 `CLAUDE.md` 「경로 한정 규칙과 하위 `CLAUDE.md` 는 «`Read` 도구»로 열 때만 실린다」). `paths:` 를 고치거나 문서를 다른 폴더로 옮기면 주입을 실측으로 다시 확인합니다 — 경로가 어긋나면 규칙이 조용히 안 걸립니다.

---

## 2. 매매법·조사

**등급의 SoT 는 [../src/verify_lab/tracks.py](../src/verify_lab/tracks.py) 입니다.** 승격·강등은 그 한 줄을 바꾸는 것이고(원본가로 잰 조사를 올릴 때만 다시 잽니다 — 루트 `CLAUDE.md` 측정의 원칙 14),
한글 이름이 곧 `storage/results/<등급>/<이름>/` 의 이름이고, 문서가 따로 있으면 `docs/<등급>/<이름>/`(조사는 폴더 없이 한 장 `docs/조사/<이름>.md`)의 이름입니다 —
어느 등급인지는 문서 링크의 경로(`검증/`·`매매/`·`조사/`)가 말하고, 문서가 없는 줄은 `tracks.py` 가 말합니다 — 등급을 따로 적는 열은 두지 않습니다.
손으로 옮긴 값이라 대조하는 테스트가 없어 조용히 낡습니다 (2026-09-26 사용자 결정).
코드가 있는 매매법의 한글 이름이 이 표에 있는지 `tests/test_tracks.py` 가 확인합니다.

**상태**는 여섯 낱말 중 하나입니다 — `확정 규칙`(규칙까지 정함) · `재는 중`(검증 등급) · `걸지 않음`(규칙을 세웠다가
걸지 않기로 함) · `우위 없음`(우연과 구별되지 않음) · `성질 조사`(신호 없이 성질을 잼) · `데이터 실측`(데이터 소스의 성질).

| 이름 | slug | 코드 | 문서 | 상태 |
| --- | --- | --- | --- | --- |
| 반감기_사이클 | `halving_cycle` | `studies/halving_cycle/` | [설계](매매/반감기_사이클/설계.md) · [결과](매매/반감기_사이클/결과.md) · [규칙](매매/반감기_사이클/규칙.md) · [도서](매매/반감기_사이클/도서.md) · [사전조사](매매/반감기_사이클/사전조사.md) | 확정 규칙 |
| 중간선거_사이클 | `midterm_cycle` | `studies/midterm_cycle/` | [설계](매매/중간선거_사이클/설계.md) · [결과](매매/중간선거_사이클/결과.md) · [규칙](매매/중간선거_사이클/규칙.md) | 확정 규칙 |
| 하락_단계_매수 | `drawdown_tiers` | 없음 | [하락_단계_매수.md](조사/하락_단계_매수.md) | 우위 없음 |
| 원달러_ETF_등가성 | `usdkrw_equivalence` | 없음 | [원달러_ETF_등가성.md](조사/원달러_ETF_등가성.md) | 성질 조사 |
| 레버리지_ETF_괴리 | `leverage_tracking` | 없음 | [레버리지_ETF_괴리.md](조사/레버리지_ETF_괴리.md) | 성질 조사 |
| 선물_대_레버리지_ETF | `futures_leverage` | 없음 | [선물_대_레버리지_ETF.md](조사/선물_대_레버리지_ETF.md) | 성질 조사 |
| 역방향 | `reverse` | 없음 | [역방향.md](조사/역방향.md) | 걸지 않음 |
| 옵션_만기일 | `option_expiry` | 없음 | [옵션_만기일.md](조사/옵션_만기일.md) | 걸지 않음 |
| 월말_진입 | `month_end` | 없음 | [월말_진입.md](조사/월말_진입.md) | 걸지 않음 |
| 만기_말일 | `expiry_monthend` | 없음 | [만기_말일.md](조사/만기_말일.md) | 걸지 않음 |
| 레버리지_RSI_분할 | — | 없음 | [레버리지_RSI_분할.md](조사/레버리지_RSI_분할.md) | 걸지 않음 |
| 원달러_그리드 | `usdkrw_grid` | 없음 | [원달러_조달.md](조사/원달러_조달.md) 부록 | 걸지 않음 |
| 원달러_조달 | — | 없음 | [원달러_조달.md](조사/원달러_조달.md) | 성질 조사 |
| 연속_등락 | — | 없음 | [연속_등락.md](조사/연속_등락.md) | 우위 없음 |
| 연말연초 | — | 없음 | [연말연초.md](조사/연말연초.md) | 우위 없음 |
| ECOS_실측 | `ecos_probe` | 없음 | [원달러_ETF_등가성.md](조사/원달러_ETF_등가성.md) 「재현 방법」 | 데이터 실측 |
| pykrx_ETF_실측 | `pykrx_etf_probe` | 없음 | [역방향.md](조사/역방향.md) 「재현 방법」 | 데이터 실측 |
| pykrx_이어붙이기_실측 | `pykrx_splice_probe` | 없음 | [역방향.md](조사/역방향.md) 「재현 방법」 | 데이터 실측 |

확정 규칙의 본문은 각 `규칙.md` §1 입니다 — 달력 조사 셋(옵션_만기일 · 월말_진입 · 만기_말일)과 레버리지_RSI_분할은 한 장 안의
「걸지 않기로 한 규칙과 그 근거」 절, 역방향은 [역방향.md](조사/역방향.md) §10.1 「규칙」(걸지 않기로 한 근거는 §11), 원달러_그리드는 [원달러_조달.md](조사/원달러_조달.md) 부록입니다.
코드가 없는 매매법 · 조사를 되살리는 절차는 그 조사 문서에 있고,
달력 조사 셋은 [만기_말일.md](조사/만기_말일.md) 「재현 방법」 한 곳에, 역방향은 [역방향.md](조사/역방향.md) 「재현 방법」에 있습니다.
성질 조사 셋(원달러_ETF_등가성 · 레버리지_ETF_괴리 · 선물_대_레버리지_ETF)과 그 셋만 쓰던 수집기(ECOS · FRED · ETN · KRX 선물) ·
ECOS 프로브는 각 조사 문서의 「재현 방법」에 있습니다. pykrx 실측 둘(pykrx_ETF_실측 · pykrx_이어붙이기_실측)은
[역방향.md](조사/역방향.md) 「재현 방법」에 있습니다 — 두 실측이 그 문서의 pykrx 「데이터 실측 기록」을 잰 것입니다.
**시세는 quant-data 가 받습니다** — 되살린 코드가 시세를 받으려 하면 수집기를 되살리지 않고 quant-data 에서 내보냅니다(그 자료가 quant-data 에 없으면 거기에 받기를 더하는 것이 먼저).
지금 `src/verify_lab/common_constants.py` 에는 `SERIES_DIR` · `NAV_FILE_TEMPLATE` · `INDEX_FILE_TEMPLATE` 이 없고 두 시세 템플릿의 값은
`{ticker}_raw.csv` · `{ticker}_adjusted.csv` 입니다 — 되살린 코드가 옛 이름(`{ticker}_max.csv` · `{ticker}_adjusted_max.csv` · 폴더 둘)을 쓰면 사본의 이름과
한 폴더(`MARKET_DIR`)에 맞춥니다(옛 정의는 `git show c3a2641:src/verify_lab/common_constants.py`).
uv 로 옮기기 전(2026-12-24 앞) 커밋의 `docs/COMMANDS.md` 에 적힌 명령은 `poetry run` 입니다 — 되살린 코드를 지금 저장소에서 돌릴 때는 `uv run` 으로 바꿔 돌립니다(그 커밋을 통째로 꺼낸 폴더에서는 Poetry 그대로이되 `env -u VIRTUAL_ENV` 를 붙입니다 — 빼면 셸에 켜진 이 저장소의 가상환경으로 돌아 이 저장소의 결과 폴더에 씁니다). 조사 문서에 적힌 `uv run` 명령도 그 폴더에서는 `env -u VIRTUAL_ENV poetry run` 으로 바꿔 돌립니다.

---

## 3. 찾는 것 → 어디

매매법 폴더 밖에서 찾기 어려운 것만 둡니다. **절 번호가 아니라 절 제목**으로 가리킵니다.
받는 법 · 받을 때의 줄은 이 저장소가 직접 받던 때의 실측입니다 — 지금 받기의 동작과 판정은 quant-data 문서(그 저장소 루트 `CLAUDE.md` 「결정 · 근거가 있는 곳」)가 말합니다.

| 찾는 것 | 문서 · 절 |
| --- | --- |
| ETN 시세를 KRX 에서 직접 받는 법 | [조사/레버리지_ETF_괴리.md](조사/레버리지_ETF_괴리.md) 「데이터 실측 기록」 |
| 국내 선물 계약별 시세와 그 함정 | [조사/선물_대_레버리지_ETF.md](조사/선물_대_레버리지_ETF.md) 「데이터 실측 기록 — KRX 파생상품 통계」 |
| 지수를 OHLCV 로 받으려 할 때 (미국·한국 지수 OHLC 의 진위) | [매매/중간선거_사이클/설계.md](매매/중간선거_사이클/설계.md) 「데이터 실측 기록」 |
| ECOS·FRED 통계 코드, 매매기준율의 하루 시차 | [조사/원달러_ETF_등가성.md](조사/원달러_ETF_등가성.md) 「데이터 소스 (확정)」·「데이터 실측 기록」 |
| 비트코인 · 라이트코인 시세 · 온체인 지표(MVRV · 시가총액)를 받을 때 — UTC 하루 경계 · 빈 응답 · 페이지 방향, 두 소스 대조, 라이트코인 반감기 블록 | [매매/반감기_사이클/설계.md](매매/반감기_사이클/설계.md) 「데이터 실측 기록」 |
| pykrx 함수가 무엇을 반환하고 어디서 틀리는가 | [../reference/pykrx_실측기록.md](../reference/pykrx_실측기록.md) · [조사/역방향.md](조사/역방향.md) 「데이터 실측 기록」 |
| 1배로 잰 결과를 2·3배 상품으로 옮겨 읽을 때 | [조사/레버리지_ETF_괴리.md](조사/레버리지_ETF_괴리.md) |
| 9월 만기일·월말에 다시 걸려 할 때 | [조사/만기_말일.md](조사/만기_말일.md) 「걸지 않기로 한 규칙과 그 근거」 · 「재현 방법」 |
| 레버리지 ETF 를 RSI 과매도 분할로 걸려 할 때 | [조사/레버리지_RSI_분할.md](조사/레버리지_RSI_분할.md) 「걸지 않기로 한 규칙과 그 근거」 · 「재현 방법」 |
| 결과를 해석하기 전 — 과최적화와 검정력 | [../reference/과최적화_검증_노하우.md](../reference/과최적화_검증_노하우.md) |

---

## 4. 그 밖

| 문서 | 담당 |
| --- | --- |
| [COMMANDS.md](COMMANDS.md) | 실행 명령어 |
| [../README.md](../README.md) | 사람용 소개 |
| [../reference/README.md](../reference/README.md) | 참고 원본(읽기 전용)의 파일별 용도 |
| `docs/plan/` (작업이 있을 때만 생겨 링크하지 않음) | 작업 문서 — 인계서로 작업을 이어 갈 때 · 지난 작업의 결정 근거를 찾을 때 엽니다. 무엇이 들고 어떤 규칙이 걸리는지는 [../.claude/rules/docs.md](../.claude/rules/docs.md) 「작업 문서 — `docs/plan/`」 |

reference 의 나머지 파일: [데이터처리_설계원칙.md](../reference/데이터처리_설계원칙.md) ·
[test_examples/event_study_test_example.py](../reference/test_examples/event_study_test_example.py) ·
[test_examples/conftest_example.py](../reference/test_examples/conftest_example.py) ·
[test_examples/conftest_qbt_example.py](../reference/test_examples/conftest_qbt_example.py)
