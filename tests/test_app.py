from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from app import (
    CHART_BAR,
    CHART_BOXPLOT,
    CHART_HISTOGRAM,
    build_chart,
    classify_columns,
    compute_descriptive_table,
    compute_summary_metrics,
    export_filtered_csv,
    filter_by_category,
    load_csv,
)


class TestLoadCsv:
    def test_loads_valid_utf8_comma_csv(self):
        raw = "Regiao,Categoria,Valor_Total\nSul,Eletrônicos,150.50\nNorte,Móveis,320.00\n".encode(
            "utf-8"
        )
        df = load_csv(raw)
        assert list(df.columns) == ["Regiao", "Categoria", "Valor_Total"]
        assert len(df) == 2
        assert df.loc[0, "Categoria"] == "Eletrônicos"
        assert df.loc[1, "Valor_Total"] == pytest.approx(320.0)

    def test_loads_semicolon_separated_csv(self):
        raw = "Regiao;Quantidade;Preco_Unitario\nSudeste;3;49.90\nNordeste;1;120.00\n".encode(
            "utf-8"
        )
        df = load_csv(raw)
        assert list(df.columns) == ["Regiao", "Quantidade", "Preco_Unitario"]
        assert len(df) == 2
        assert df.loc[0, "Quantidade"] == 3

    def test_falls_back_to_latin1_encoding(self):
        raw = "Região,Descrição,Valor\nSão Paulo,Café Especial,25.5\n".encode("latin-1")
        df = load_csv(raw)
        assert list(df.columns) == ["Região", "Descrição", "Valor"]
        assert df.loc[0, "Descrição"] == "Café Especial"

    def test_rejects_empty_bytes(self):
        with pytest.raises(ValueError, match="vazio"):
            load_csv(b"")

    def test_rejects_header_only_csv(self):
        with pytest.raises(ValueError, match="registros"):
            load_csv(b"ColA,ColB\n")


class TestClassifyColumns:
    def test_separates_categorical_and_quantitative_columns(self):
        df = pd.DataFrame(
            {
                "Regiao": ["Sul", "Norte"],
                "Ativo": [True, False],
                "Categoria": pd.Categorical(["A", "B"]),
                "Quantidade": [2, 5],
                "Valor_Total": [100.5, 250.0],
            }
        )
        categorical, quantitative = classify_columns(df)
        assert categorical == ["Regiao", "Ativo", "Categoria"]
        assert quantitative == ["Quantidade", "Valor_Total"]

    def test_handles_dataframe_with_only_numeric_columns(self):
        df = pd.DataFrame({"X": [1, 2], "Y": [3.5, 4.5]})
        categorical, quantitative = classify_columns(df)
        assert categorical == []
        assert quantitative == ["X", "Y"]


class TestFilterByCategory:
    def test_filters_multiple_categories_without_mutating_original(self):
        original = pd.DataFrame(
            {
                "Regiao": ["Sul", "Norte", "Sudeste", "Sul"],
                "Valor": [100, 200, 300, 400],
            }
        )
        filtered = filter_by_category(original, "Regiao", ["Sul", "Norte"])
        assert len(filtered) == 3
        assert set(filtered["Regiao"]) == {"Sul", "Norte"}
        assert len(original) == 4
        assert filtered is not original

    def test_filters_single_category(self):
        original = pd.DataFrame({"Regiao": ["Sul", "Norte", "Sul"], "Valor": [10, 20, 30]})
        filtered = filter_by_category(original, "Regiao", ["Norte"])
        assert len(filtered) == 1
        assert filtered.iloc[0]["Valor"] == 20

    def test_empty_selection_returns_empty_dataframe_preserving_columns(self):
        original = pd.DataFrame({"Regiao": ["Sul", "Norte"], "Valor": [10, 20]})
        filtered = filter_by_category(original, "Regiao", [])
        assert filtered.empty
        assert list(filtered.columns) == ["Regiao", "Valor"]

    def test_none_column_returns_copy_of_original(self):
        original = pd.DataFrame({"Valor": [10, 20]})
        filtered = filter_by_category(original, None, [])
        assert filtered.equals(original)
        assert filtered is not original


class TestSummaryMetrics:
    def test_computes_five_statistical_indicators_ignoring_nans(self):
        df = pd.DataFrame({"Valor": [10.0, 20.0, 30.0, None, 40.0]})
        metrics = compute_summary_metrics(df, "Valor")
        assert metrics is not None
        assert metrics.mean == pytest.approx(25.0)
        assert metrics.median == pytest.approx(25.0)
        assert metrics.minimum == pytest.approx(10.0)
        assert metrics.maximum == pytest.approx(40.0)
        assert metrics.std == pytest.approx(12.909944487, rel=1e-6)

    def test_returns_none_std_when_only_one_valid_observation(self):
        df = pd.DataFrame({"Valor": [42.0, None]})
        metrics = compute_summary_metrics(df, "Valor")
        assert metrics is not None
        assert metrics.mean == pytest.approx(42.0)
        assert metrics.std is None

    def test_returns_none_when_no_valid_values(self):
        df = pd.DataFrame({"Valor": [None, None]})
        assert compute_summary_metrics(df, "Valor") is None

    def test_descriptive_table_summarizes_numeric_columns(self):
        df = pd.DataFrame({"Regiao": ["Sul", "Norte"], "Qtd": [2, 6], "Preco": [10.0, 30.0]})
        table = compute_descriptive_table(df)
        assert list(table.columns) == ["Qtd", "Preco"]
        assert table.loc["mean", "Qtd"] == pytest.approx(4.0)
        assert table.loc["max", "Preco"] == pytest.approx(30.0)

    def test_descriptive_table_is_empty_for_empty_dataframe(self):
        df = pd.DataFrame({"Qtd": pd.Series(dtype="float64")})
        assert compute_descriptive_table(df).empty


class TestBuildChart:
    def test_builds_histogram_with_requested_bins_and_labels(self):
        df = pd.DataFrame({"Valor_Total": [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]})
        fig = build_chart(df, CHART_HISTOGRAM, "Valor_Total", bins=8)
        assert fig is not None
        try:
            ax = fig.axes[0]
            assert len(ax.patches) == 8
            assert "Valor_Total" in ax.get_title()
            assert ax.get_xlabel() == "Valor_Total"
            assert ax.get_ylabel() == "Frequência"
        finally:
            plt.close(fig)

    def test_builds_boxplot_for_quantitative_column(self):
        df = pd.DataFrame({"Preco_Unitario": [50.0, 75.0, 100.0, 120.0, 500.0]})
        fig = build_chart(df, CHART_BOXPLOT, "Preco_Unitario")
        assert fig is not None
        try:
            ax = fig.axes[0]
            assert "Preco_Unitario" in ax.get_title()
            assert ax.get_xlabel() == "Variável analisada"
            assert ax.get_ylabel() == "Preco_Unitario"
            assert len(ax.lines) > 0
        finally:
            plt.close(fig)

    def test_builds_bar_chart_for_categorical_column(self):
        df = pd.DataFrame({"Regiao": ["Sul", "Sul", "Norte", "Sudeste", None]})
        fig = build_chart(df, CHART_BAR, "Regiao")
        assert fig is not None
        try:
            ax = fig.axes[0]
            assert len(ax.patches) == 3
            assert "Regiao" in ax.get_title()
            assert ax.get_xlabel() == "Regiao"
            assert ax.get_ylabel() == "Frequência"
        finally:
            plt.close(fig)

    def test_returns_none_when_insufficient_data(self):
        empty_df = pd.DataFrame({"Valor": pd.Series(dtype="float64"), "Regiao": pd.Series(dtype="str")})
        assert build_chart(empty_df, CHART_HISTOGRAM, "Valor", bins=10) is None
        assert build_chart(empty_df, CHART_BOXPLOT, "Valor") is None
        assert build_chart(empty_df, CHART_BAR, "Regiao") is None


class TestExportAndEndToEnd:
    def test_exports_filtered_dataframe_as_utf8_csv_without_index(self):
        original = pd.DataFrame(
            {
                "Regiao": ["Sul", "Norte", "Sul"],
                "Categoria": ["Eletrônicos", "Móveis", "Acessórios"],
                "Valor": [100.0, 200.0, 50.0],
            }
        )
        filtered = filter_by_category(original, "Regiao", ["Sul"])
        csv_bytes = export_filtered_csv(filtered)
        decoded = csv_bytes.decode("utf-8")
        assert decoded.startswith("Regiao,Categoria,Valor\n")
        reloaded = load_csv(csv_bytes)
        assert len(reloaded) == 2
        assert list(reloaded["Regiao"]) == ["Sul", "Sul"]

    def test_sample_sales_dataset_supports_full_analysis_pipeline(self):
        csv_path = Path(__file__).resolve().parent.parent / "dados_vendas.csv"
        df = load_csv(csv_path.read_bytes())
        categorical, quantitative = classify_columns(df)
        assert len(df) == 120
        assert "Regiao" in categorical
        assert "Valor_Total" in quantitative

        filtered = filter_by_category(df, "Regiao", ["Sul"])
        assert 0 < len(filtered) < len(df)
        metrics = compute_summary_metrics(filtered, "Valor_Total")
        assert metrics is not None and metrics.mean > 0

        for chart_type, col in [
            (CHART_HISTOGRAM, "Valor_Total"),
            (CHART_BOXPLOT, "Valor_Total"),
            (CHART_BAR, "Categoria"),
        ]:
            fig = build_chart(filtered, chart_type, col, bins=12)
            assert fig is not None
            plt.close(fig)

    def test_streamlit_app_renders_cleanly_without_uploaded_file(self):
        app_path = str(Path(__file__).resolve().parent.parent / "app.py")
        at = AppTest.from_file(app_path).run()
        assert not at.exception
        assert any("Dashboard" in t.value for t in at.title)
        assert len(at.info) >= 1
