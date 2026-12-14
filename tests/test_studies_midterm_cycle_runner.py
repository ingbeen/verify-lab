"""중간선거_사이클 측정 조립 — 불변조건과 계약

**형제 매매법이 이미 거는 검사를 이 매매법에도 건다.** 계약 테스트가 둘만 돌면
새 매매법의 산출물이 **컬럼이 비거나 대상이 섞여도 통과한다.**

여기서 보는 것은 둘이다.

| 무엇 | 왜 |
| --- | --- |
| `DATASETS` 의 **표시 이름 중복 금지** | 종목명이 곧 데이터셋 구분자라 겹치면 **서로 다른 대상의 행이 조용히 뒤섞인다** (`.claude/rules/layer-report.md` 「종목은 코드가 아니라 이름으로 냅니다」) |
| 축·판정·비중첩의 조립 | 사이클 네 칸이 다 나오는지, 지수가 「판정 안 함」이 되는지, 롤링 기준선의 비중첩이 표본보다 적은지 |

실제 대상의 **가격 기준**(ETF 는 수정주가 파일)은 매매법 전부에 거는 계약 테스트
`tests/test_output_contract.py` 의 `TestPriceBasis` 가 본다.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from verify_lab.common_constants import (
    COL_CLOSE,
    COL_DATE,
    COL_HIGH,
    COL_LOW,
    COL_OPEN,
    COL_VALUE,
    COL_VOLUME,
    MARKET_FILE_TEMPLATE,
    PRICE_DECIMALS,
)
from verify_lab.measure.constants import (
    COL_BASELINE_NON_OVERLAPPING,
    COL_JUDGEABLE,
    COL_MEAN_RATE_CONFLICT,
    COL_NON_OVERLAPPING,
    JUDGEABLE_NO,
    JUDGEABLE_YES,
)
from verify_lab.measure.screening import COL_DIRECTION, DIRECTION_UP
from verify_lab.measure.statistics import COL_SAMPLE_COUNT
from verify_lab.studies.midterm_cycle import runner as midterm_runner
from verify_lab.studies.midterm_cycle.constants import (
    COL_CYCLE_POSITION,
    CYCLE_POSITIONS,
    DATASETS,
    Dataset,
    datasets_of,
)
from verify_lab.studies.midterm_cycle.runner import run_study

# 합성 시세 구간. 10월 진입이 사이클 네 자리에 모두 생기려면 몇 해가 필요하다
SYNTHETIC_START = "2012-01-02"
SYNTHETIC_END = "2025-12-31"

# 합성 시세를 만드는 난수 시드. **시드 없는 난수는 금지다**
SYNTHETIC_SEED = 20260922

# 순열 검정 반복 수. 계약만 보므로 적게 돌린다
TEST_REPEATS = 50


def _frame() -> pd.DataFrame:
    """장중 등락이 있는 합성 시세를 만든다.

    Returns:
        시세 스키마 DataFrame
    """
    days = pd.bdate_range(SYNTHETIC_START, SYNTHETIC_END)
    rng = np.random.default_rng(SYNTHETIC_SEED)
    closes = 100.0 * np.cumprod(np.concatenate([[1.0], 1.0 + rng.normal(0.0004, 0.01, len(days) - 1)]))
    opens = np.concatenate([[closes[0]], closes[:-1] * 1.001])

    return pd.DataFrame(
        {
            COL_DATE: days.strftime("%Y-%m-%d"),
            COL_OPEN: np.round(opens, PRICE_DECIMALS),
            COL_HIGH: np.round(np.maximum(opens, closes) * 1.01, PRICE_DECIMALS),
            COL_LOW: np.round(np.minimum(opens, closes) * 0.99, PRICE_DECIMALS),
            COL_CLOSE: np.round(closes, PRICE_DECIMALS),
            COL_VOLUME: 1_000_000,
        }
    )


def _index_frame(frame: pd.DataFrame, scale: float) -> pd.DataFrame:
    """합성 시세의 종가로 지수 시세 파일을 만든다.

    **고가 · 저가를 종가와 다르게 벌린다** — 실제 미국 지수 사본은 옛 구간의 고가 · 저가가 종가로 채워져
    있어 쓰면 안 된다. 로더가 그 둘을 흘리면 값으로 드러나게 일부러 벌려 둔다.

    Args:
        frame: 합성 시세
        scale: 종가에 곱할 배수

    Returns:
        시세 스키마 DataFrame
    """
    closes = frame[COL_CLOSE] * scale

    return pd.DataFrame(
        {
            COL_DATE: frame[COL_DATE],
            COL_OPEN: closes,
            COL_HIGH: closes * 1.5,
            COL_LOW: closes * 0.5,
            COL_CLOSE: closes,
            COL_VOLUME: 0,
        }
    )


@pytest.fixture(scope="module")
def outputs(tmp_path_factory: pytest.TempPathFactory) -> pd.DataFrame:
    """합성 ETF 와 합성 지수로 돈 측정 표.

    **지수를 함께 넣는다** — 판정하지 않는 대상이 있어야 판정 계약이 검사된다.
    """
    return run_study(_write_inputs(tmp_path_factory.mktemp("midterm_cycle_runner")), repeats=TEST_REPEATS).statistics


def _write_inputs(directory: Path) -> tuple[Dataset, Dataset]:
    """합성 ETF 와 합성 지수를 써 두고 그 둘을 가리키는 대상을 만든다.

    Args:
        directory: 저장할 임시 디렉터리

    Returns:
        합성 ETF 와 합성 지수 대상
    """
    frame = _frame()
    frame.to_csv(directory / MARKET_FILE_TEMPLATE.format(ticker="SYN"), index=False)
    _index_frame(frame, 0.1).to_csv(directory / MARKET_FILE_TEMPLATE.format(ticker="^SYNIDX"), index=False)

    etf = Dataset(
        ticker="SYN",
        label="합성 ETF",
        symbol="SYN",
        directory=directory,
        file_template=MARKET_FILE_TEMPLATE,
        price_column=COL_CLOSE,
        price_decimals=PRICE_DECIMALS,
        is_index=False,
    )
    index = Dataset(
        ticker="SYNIDX",
        label="합성 지수",
        symbol="^SYNIDX",
        directory=directory,
        file_template=MARKET_FILE_TEMPLATE,
        price_column=COL_VALUE,
        price_decimals=PRICE_DECIMALS,
        is_index=True,
    )

    return etf, index


class TestDatasetsInvariant:
    """대상 정의의 불변조건 — 형제 매매법이 이미 거는 것"""

    def test_표시_이름이_겹치지_않는다(self) -> None:
        """
        목적: 종목명이 곧 데이터셋 구분자이므로 겹치면 행이 조용히 뒤섞인다

        Given: 선언된 대상 목록
        When: 표시 이름을 모았을 때
        Then: 중복이 없다
        """
        # Given / When
        labels = [dataset.label for dataset in DATASETS]

        # Then
        assert len(labels) == len(set(labels)), f"표시 이름이 겹칩니다: {labels}"

    def test_고르는_이름도_겹치지_않는다(self) -> None:
        """
        목적: `--ticker` 로 고르는 이름이 겹치면 한 대상이 다른 대상을 조용히 가린다

        Given: 선언된 대상 목록
        When: `ticker` 를 모았을 때
        Then: 중복이 없다
        """
        # Given / When
        tickers = [dataset.ticker for dataset in DATASETS]

        # Then
        assert len(tickers) == len(set(tickers)), f"고르는 이름이 겹칩니다: {tickers}"

    def test_읽는_파일이_겹치지_않는다(self) -> None:
        """
        목적: 같은 파일을 두 대상이 가리키면 같은 값이 두 이름으로 두 번 실린다

        파일 이름은 `ticker` 가 아니라 `symbol` 로 만든다 — `ticker` 가 달라도 `symbol` 이 같으면 같은 파일을 읽는다.

        Given: 선언된 대상 목록
        When: 읽는 파일 경로를 모았을 때
        Then: 중복이 없다
        """
        # Given / When
        paths = [dataset.path for dataset in DATASETS]

        # Then
        assert len(paths) == len(set(paths)), f"두 대상이 같은 파일을 읽습니다: {[path.name for path in paths]}"

    def test_읽는_파일은_quant_data_사본의_이름이다(self) -> None:
        """
        목적: 대상이 가리키는 파일 이름을 고정한다 — 파일은 읽지 않는다

        ETF 는 수정주가 사본, 지수는 야후 심볼이 든 원본가 사본이다. 이름이 어긋나면 「파일 없음」으로만 드러난다.

        Given: 선언된 대상 목록
        When: 파일 이름을 모았을 때
        Then: quant-data 가 내보내는 이름 그대로다
        """
        # Given / When
        names = [dataset.path.name for dataset in DATASETS]

        # Then
        assert names == ["SPY_adjusted.csv", "DIA_adjusted.csv", "QQQ_adjusted.csv", "^GSPC_raw.csv", "^IXIC_raw.csv"]

    def test_지수만_판정에서_빠진다(self) -> None:
        """
        목적: 살 수 없는 대상으로 판정하지 않음을 고정한다 (측정의 원칙 9)

        Given: 선언된 대상 목록
        When: `is_judged` 를 봤을 때
        Then: 지수만 거짓이다
        """
        # Given / When / Then
        assert all(dataset.is_judged != dataset.is_index for dataset in DATASETS)

    def test_모르는_이름을_고르면_예외다(self) -> None:
        """
        목적: 입력 검증을 고정한다

        Given: 없는 종목 이름
        When: 대상을 고르면
        Then: ValueError 가 난다
        """
        # Given / When / Then
        with pytest.raises(ValueError, match="모르는 종목"):
            datasets_of(("NOPE",))

    def test_빈_목록은_거부한다(self) -> None:
        """
        목적: 「전부」와 「고른 결과가 없다」를 가른다

        빈 튜플을 조용히 전부로 넓히면 좁히려던 실행이 전 범위 산출물로 폴더를 덮는다.

        Given: 빈 튜플
        When: 대상을 고르면
        Then: ValueError 가 난다
        """
        # Given / When / Then
        with pytest.raises(ValueError, match="고른 대상이 없습니다"):
            datasets_of(())

    def test_인자를_주지_않으면_전부다(self) -> None:
        """
        목적: 기본값이 전 범위임을 고정한다

        Given: 인자 없음
        When: 대상을 고르면
        Then: 선언된 목록 그대로다
        """
        # Given / When / Then
        assert datasets_of() == DATASETS


class TestIndexLoad:
    """지수는 종가 하나짜리 계열로 읽는다 (`설계.md` 결정 ⑥)"""

    def test_지수_대상은_고가_저가_없이_읽힌다(self, tmp_path: Path) -> None:
        """
        목적: 지수 사본의 고가 · 저가가 측정 · 체결에 들어가지 않음을 고정한다

        장중 고가 · 저가를 쓸지는 `is_index` 가 아니라 가격 컬럼 이름이 고른다(`execution/trade_fill.py`).
        지수 사본은 시세 파일이라, 로더가 고가 · 저가를 남기면 옛 구간의 가짜 저가가 보유 중 최악에 에러 없이 들어간다.

        Given: 고가 · 저가를 종가와 다르게 벌린 합성 지수 시세 파일
        When: 그 지수 대상을 읽으면
        Then: 날짜와 값 두 칸이고 값은 종가다
        """
        # Given
        _, index = _write_inputs(tmp_path)

        # When
        frame = midterm_runner.load_dataset(index)

        # Then
        assert list(frame.columns) == [COL_DATE, COL_VALUE]
        expected = pd.read_csv(index.path)[COL_CLOSE].to_numpy()
        np.testing.assert_allclose(frame[COL_VALUE].to_numpy(), expected, rtol=0.0, atol=1e-12)


class TestStatisticsAssembly:
    """측정 표의 축과 판정"""

    def test_대상마다_사이클_네_칸이_나온다(self, outputs: pd.DataFrame) -> None:
        """
        목적: 축이 빠짐없이 나오는지 고정한다

        Given: 대상 둘로 돈 측정 표
        When: 행 수와 축 값을 봤을 때
        Then: 대상 2 × 사이클 위치 4 = 8행이고 순서가 `CYCLE_POSITIONS` 다
        """
        # Given / When / Then
        assert len(outputs) == 2 * len(CYCLE_POSITIONS)
        assert outputs[COL_CYCLE_POSITION].tolist()[: len(CYCLE_POSITIONS)] == list(CYCLE_POSITIONS)

    def test_방향은_위_하나다(self, outputs: pd.DataFrame) -> None:
        """
        목적: 측정 표와 성적표의 1:1 조인이 성립하려면 방향이 한 값이어야 한다

        Given: 측정 표
        When: 방향 컬럼을 봤을 때
        Then: 「위」 하나다
        """
        # Given / When / Then
        assert set(outputs[COL_DIRECTION]) == {DIRECTION_UP}

    def test_판정가능이_문자열이다(self, outputs: pd.DataFrame) -> None:
        """
        목적: 불린이 담기면 `screening` 이 「예」로 거르므로 전 칸이 조용히 제외된다

        Given: 측정 표
        When: 판정가능 값을 봤을 때
        Then: 「예」 또는 「아니오」다
        """
        # Given / When / Then
        assert set(outputs[COL_JUDGEABLE]) <= {"예", "아니오"}

    def test_평균_비율_어긋남도_판정가능과_같은_값을_쓴다(self, outputs: pd.DataFrame) -> None:
        """
        목적: 어긋남 열이 CSV 에 영문 `True`/`False` 로 나가지 않게 한다 (측정의 원칙 13)

        `판정가능` 과 같은 두 값을 써야 한 표의 두 「예/아니오」 열을 같은 말로 읽는다.
        **「아니오」로 고정한다** — 이 픽스처의 칸은 전부 어긋나지 않으므로, 두 값 «안»에 드는지만 보면
        runner 가 판정을 무시하고 늘 「예」를 적어도 통과한다. 「예」 쪽은 아래 테스트가 밟는다.

        Given: 측정 표 (어긋나는 칸이 없는 합성 시세)
        When: 평균-비율 어긋남 값을 봤을 때
        Then: 전부 `판정가능` 의 「아니오」다
        """
        # Given / When / Then
        assert set(outputs[COL_MEAN_RATE_CONFLICT]) == {JUDGEABLE_NO}

    def test_어긋나는_칸은_예로_적는다(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """
        목적: runner 가 어긋남 판정을 「예」로 옮기는 경로를 **실제로 밟는다**

        위 테스트는 거짓 → 「아니오」 쪽만 밟는다 — 그 픽스처의 칸은 전부 어긋나지 않는다.
        그래서 runner 가 참을 엉뚱한 값으로 옮겨도 그 테스트는 통과하고, 참 → 「예」 쪽은 여기서 밟는다.

        **판정식을 바꿔 끼운다** — 보려는 것은 runner 의 배선(판정 → `yes_no` → 열)이지 판정식이 아니다.
        판정식은 `tests/test_measure_statistics.py` 가 본다. 어긋나는 칸이 나오게 합성 시세를 짜면
        9개월 보유 수익률을 날짜에 맞춰 설계해야 해서 픽스처가 판정식의 세부에 묶인다.

        Given: 모든 칸을 어긋난다고 판정하도록 바꿔 끼운 runner
        When: 측정을 돌렸을 때
        Then: 어긋남 열이 전부 「예」다
        """
        # Given
        monkeypatch.setattr(midterm_runner, "mean_rate_conflict", lambda frame: pd.Series(True, index=frame.index))

        # When
        table = run_study(_write_inputs(tmp_path), repeats=TEST_REPEATS).statistics

        # Then
        assert set(table[COL_MEAN_RATE_CONFLICT]) == {JUDGEABLE_YES}


class TestNonOverlapping:
    """비중첩 표본 — 롤링 기준선이 실제보다 단단해 보이는 것을 막는다"""

    def test_신호는_표본과_비중첩이_같다(self, outputs: pd.DataFrame) -> None:
        """
        목적: 4년 간격이라 보유 구간이 겹치지 않음을 고정한다 (측정의 원칙 5)

        Given: 측정 표
        When: 신호의 표본 수와 비중첩 수를 견줬을 때
        Then: 두 값이 같다
        """
        # Given / When / Then
        assert (outputs[COL_SAMPLE_COUNT] == outputs[COL_NON_OVERLAPPING]).all()

    def test_기준선은_비중첩이_표본보다_적다(self, outputs: pd.DataFrame) -> None:
        """
        목적: 롤링 기준선의 겹침이 실제로 드러나는지 고정한다

        기준선은 달마다 진입해 9개월을 들므로 이웃이 8/9 씩 겹친다.

        Given: 측정 표
        When: 기준선의 표본 수와 비중첩 수를 견줬을 때
        Then: 비중첩이 더 적다
        """
        # Given / When / Then
        assert (outputs[COL_BASELINE_NON_OVERLAPPING] < outputs[f"{COL_SAMPLE_COUNT}_baseline"]).all()


class TestRunStudyGuards:
    """입력 검증"""

    def test_대상이_비면_예외다(self) -> None:
        """
        목적: 조용히 빈 산출물을 내지 않음을 고정한다

        Given: 빈 대상 목록
        When: 측정을 돌리면
        Then: ValueError 가 난다
        """
        # Given / When / Then
        with pytest.raises(ValueError, match="검증 대상이 하나도 없습니다"):
            run_study(())
