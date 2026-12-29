"""Dashboard Interativo de Análise de Dados com Streamlit, Pandas e Matplotlib.

Mantém as funções puras de análise e a camada de interface Streamlit em um único
arquivo autocontido (ver docs/adr/0001-app-py-autocontido.md).
"""

from __future__ import annotations

from dataclasses import dataclass
import io

import matplotlib

matplotlib.use("Agg")

from matplotlib.axes import Axes
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

CHART_HISTOGRAM = "Histograma"
CHART_BOXPLOT = "Boxplot"
CHART_BAR = "Gráfico de barras"
QUANTITATIVE_CHARTS = frozenset({CHART_HISTOGRAM, CHART_BOXPLOT})

VIEW_TABS = "Todas (Abas)"
VIEW_DATA = "Visualização dos dados"
VIEW_STATS = "Estatísticas descritivas"
VIEW_CHARTS = "Gráficos"


@dataclass(frozen=True)
class SummaryMetrics:
    """Conjunto de Indicadores Estatísticos de uma Variável Quantitativa."""

    mean: float
    median: float
    minimum: float
    maximum: float
    std: float | None


@dataclass(frozen=True)
class DataViewOptions:
    """Opções de exibição da seção de dados configuradas na barra lateral."""

    row_limit: int
    show_full_table: bool
    show_extra_info: bool
    inspected_column: str


def _extract_numeric_series(df: pd.DataFrame, column: str) -> pd.Series:
    """Extrai valores numéricos não nulos de uma Variável Quantitativa."""
    if column not in df.columns or df.empty:
        return pd.Series(dtype="float64")
    return pd.to_numeric(df[column], errors="coerce").dropna()


def _create_styled_figure() -> tuple[Figure, Axes]:
    """Cria uma figura Matplotlib padronizada com grade horizontal suave."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    return fig, ax


def load_csv(raw_bytes: bytes) -> pd.DataFrame:
    """Lê bytes de um arquivo CSV com detecção de separador (`,`/`;`) e fallback de encoding."""
    if not raw_bytes or not raw_bytes.strip():
        raise ValueError("O arquivo CSV está vazio.")

    try:
        text = raw_bytes.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw_bytes.decode("latin-1")

    first_line = next((line for line in text.splitlines() if line.strip()), "")
    separator = ";" if first_line.count(";") > first_line.count(",") else ","

    try:
        df = pd.read_csv(io.StringIO(text), sep=separator)
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as exc:
        raise ValueError(f"Não foi possível interpretar o arquivo CSV: {exc}") from exc

    if df.empty or len(df.columns) == 0:
        raise ValueError("O arquivo CSV não possui registros para análise.")

    return df


def classify_columns(df: pd.DataFrame) -> tuple[list[str], list[str]]:
    """Separa as colunas da base em Variáveis Categóricas e Variáveis Quantitativas."""
    categorical = df.select_dtypes(
        include=["object", "string", "category", "bool"]
    ).columns.tolist()
    quantitative = df.select_dtypes(include="number").columns.tolist()
    return categorical, quantitative


def filter_by_category(
    df: pd.DataFrame,
    column: str | None,
    selected_categories: list[object],
) -> pd.DataFrame:
    """Aplica o Filtro Categórico na Base Original e retorna a Base Filtrada sem mutação."""
    if column is None or column not in df.columns:
        return df.copy()
    return df[df[column].isin(selected_categories)].copy()


def compute_summary_metrics(df: pd.DataFrame, column: str) -> SummaryMetrics | None:
    """Calcula média, mediana, mínimo, máximo e desvio padrão ignorando valores ausentes."""
    series = _extract_numeric_series(df, column)
    if series.empty:
        return None
    std_val = float(series.std()) if len(series) >= 2 else None
    return SummaryMetrics(
        mean=float(series.mean()),
        median=float(series.median()),
        minimum=float(series.min()),
        maximum=float(series.max()),
        std=std_val,
    )


def compute_descriptive_table(df: pd.DataFrame) -> pd.DataFrame:
    """Retorna a tabela de estatísticas descritivas das Variáveis Quantitativas da base."""
    _, quantitative = classify_columns(df)
    if df.empty or not quantitative:
        return pd.DataFrame()
    return df[quantitative].describe()


def build_chart(
    df: pd.DataFrame,
    chart_type: str,
    column: str,
    bins: int = 15,
) -> Figure | None:
    """Constrói um Gráfico Matplotlib sobre a Base Filtrada ou retorna None sem dados suficientes."""
    if column not in df.columns or df.empty:
        return None

    if chart_type == CHART_HISTOGRAM:
        series = _extract_numeric_series(df, column)
        if series.empty:
            return None
        fig, ax = _create_styled_figure()
        ax.hist(series, bins=bins, color="#2563EB", edgecolor="black", alpha=0.85)
        ax.set_title(f"Distribuição de {column}")
        ax.set_xlabel(column)
        ax.set_ylabel("Frequência")
        fig.tight_layout()
        return fig

    if chart_type == CHART_BOXPLOT:
        series = _extract_numeric_series(df, column)
        if series.empty:
            return None
        fig, ax = _create_styled_figure()
        ax.boxplot(
            series,
            patch_artist=True,
            boxprops={"facecolor": "#60A5FA", "edgecolor": "#1E3A8A"},
            medianprops={"color": "#DC2626", "linewidth": 2},
        )
        ax.set_title(f"Boxplot de {column}")
        ax.set_xticks([1])
        ax.set_xticklabels([column])
        ax.set_xlabel("Variável analisada")
        ax.set_ylabel(column)
        fig.tight_layout()
        return fig

    if chart_type == CHART_BAR:
        counts = df[column].dropna().astype(str).value_counts()
        if counts.empty:
            return None
        fig, ax = _create_styled_figure()
        ax.bar(counts.index, counts.values, color="#0D9488", edgecolor="black", alpha=0.85)
        ax.set_title(f"Frequência por categoria em {column}")
        ax.set_xlabel(column)
        ax.set_ylabel("Frequência")
        ax.tick_params(axis="x", rotation=25)
        fig.tight_layout()
        return fig

    raise ValueError(f"Tipo de gráfico não suportado: {chart_type}")


def export_filtered_csv(df: pd.DataFrame) -> bytes:
    """Converte a Base Filtrada para CSV em UTF-8 sem coluna de índice."""
    return df.to_csv(index=False).encode("utf-8")


# ---------------------------------------------------------------------------
# Camada de Interface Gráfica (Streamlit)
# ---------------------------------------------------------------------------


def _build_metadata_table(df: pd.DataFrame) -> pd.DataFrame:
    """Monta tabela de metadados (tipos, nulos e distintos) da base."""
    return pd.DataFrame(
        {
            "Coluna": df.columns,
            "Tipo de dado": [str(dtype) for dtype in df.dtypes],
            "Valores nulos": df.isna().sum().values,
            "Valores distintos": df.nunique(dropna=True).values,
        }
    )


def _render_data_section(
    df_original: pd.DataFrame,
    df_filtered: pd.DataFrame,
    options: DataViewOptions,
) -> None:
    """Renderiza a seção de visualização, filtragem e exportação dos dados."""
    st.header("Visualização e Filtragem dos Dados")

    col1, col2, col3 = st.columns(3)
    col1.metric("Registros na Base Original", f"{len(df_original)}")
    col2.metric("Registros na Base Filtrada", f"{len(df_filtered)}")
    col3.metric("Colunas disponíveis", f"{df_original.shape[1]}")

    if options.inspected_column in df_filtered.columns:
        series = df_filtered[options.inspected_column]
        non_null_count = int(series.notna().sum())
        unique_count = int(series.nunique(dropna=True))
        st.info(
            f"Variável em destaque **{options.inspected_column}** "
            f"(tipo `{series.dtype}`): {non_null_count} valores válidos e "
            f"{unique_count} valores distintos na Base Filtrada."
        )

    if df_filtered.empty:
        st.warning(
            "Nenhum registro corresponde às categorias selecionadas no Filtro Categórico. "
            "Selecione ao menos uma categoria na barra lateral."
        )
    else:
        st.subheader(
            "Base Filtrada completa"
            if options.show_full_table
            else f"Primeiras {min(options.row_limit, len(df_filtered))} linhas da Base Filtrada"
        )
        preview = df_filtered if options.show_full_table else df_filtered.head(options.row_limit)
        st.dataframe(preview)

    if options.show_extra_info:
        st.subheader("Informações adicionais da Base Filtrada")
        st.dataframe(_build_metadata_table(df_filtered))

    st.divider()
    st.subheader("Exportação dos dados filtrados")
    csv_bytes = export_filtered_csv(df_filtered)
    st.download_button(
        label="Baixar dados filtrados",
        data=csv_bytes,
        file_name="dados_filtrados.csv",
        mime="text/csv",
        disabled=df_filtered.empty,
    )


def _render_statistics_section(
    df_filtered: pd.DataFrame,
    quantitative_cols: list[str],
) -> None:
    """Renderiza os Indicadores Estatísticos e a tabela descritiva da Base Filtrada."""
    st.header("Indicadores Estatísticos")

    if df_filtered.empty:
        st.warning("Não há registros na Base Filtrada para calcular estatísticas.")
        return

    if not quantitative_cols:
        st.info("A base carregada não possui Variáveis Quantitativas para análise estatística.")
        return

    selected_var = st.selectbox(
        "Selecione uma Variável Quantitativa",
        quantitative_cols,
        key="stats_quantitative_var",
    )

    metrics = compute_summary_metrics(df_filtered, selected_var)
    if metrics is None:
        st.info(f"A variável '{selected_var}' não possui valores numéricos válidos após a filtragem.")
    else:
        st.subheader(f"Indicadores de {selected_var}")
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Média", f"{metrics.mean:.2f}")
        c2.metric("Mediana", f"{metrics.median:.2f}")
        c3.metric("Mínimo", f"{metrics.minimum:.2f}")
        c4.metric("Máximo", f"{metrics.maximum:.2f}")
        c5.metric(
            "Desvio padrão",
            f"{metrics.std:.2f}" if metrics.std is not None else "N/A",
        )

    st.divider()
    st.subheader("Tabela de estatísticas descritivas")
    desc_table = compute_descriptive_table(df_filtered)
    if desc_table.empty:
        st.info("Sem dados numéricos suficientes para gerar a tabela descritiva.")
    else:
        st.dataframe(desc_table.round(2))


def _render_charts_section(
    df_filtered: pd.DataFrame,
    categorical_cols: list[str],
    quantitative_cols: list[str],
) -> None:
    """Renderiza os Gráficos interativos com Matplotlib sobre a Base Filtrada."""
    st.header("Visualização Gráfica com Matplotlib")

    if df_filtered.empty:
        st.warning("Não há registros na Base Filtrada para construir gráficos.")
        return

    chart_type = st.selectbox(
        "Selecione o tipo de gráfico",
        [CHART_HISTOGRAM, CHART_BOXPLOT, CHART_BAR],
        key="chart_type_select",
    )

    bins = 15
    if chart_type in QUANTITATIVE_CHARTS:
        if not quantitative_cols:
            st.info(
                f"Não há Variáveis Quantitativas disponíveis para construir o {chart_type}."
            )
            return
        selected_col = st.selectbox(
            "Selecione a Variável Quantitativa para o gráfico",
            quantitative_cols,
            key="chart_quantitative_col",
        )
        if chart_type == CHART_HISTOGRAM:
            bins = st.slider(
                "Quantidade de intervalos (bins) do histograma",
                min_value=5,
                max_value=40,
                value=15,
                key="histogram_bins_slider",
            )
    else:
        if not categorical_cols:
            st.info(
                "Não há Variáveis Categóricas disponíveis para construir o Gráfico de barras."
            )
            return
        selected_col = st.selectbox(
            "Selecione a Variável Categórica para o gráfico",
            categorical_cols,
            key="chart_categorical_col",
        )

    fig = build_chart(df_filtered, chart_type, selected_col, bins=bins)
    if fig is None:
        st.warning(
            f"Não há dados válidos suficientes na variável '{selected_col}' "
            f"para construir o {chart_type}."
        )
        return

    st.pyplot(fig)
    plt.close(fig)


def main() -> None:
    """Ponto de entrada da aplicação Streamlit."""
    st.set_page_config(
        page_title="Dashboard Interativo de Análise de Dados",
        page_icon="📊",
        layout="wide",
    )

    st.title("Dashboard Interativo de Análise de Dados")
    st.markdown(
        "Aplicação desenvolvida com **Python**, **Streamlit**, **Pandas** e **Matplotlib** "
        "para carregar bases CSV, aplicar filtros interativos, consultar indicadores "
        "estatísticos, construir gráficos e exportar os dados filtrados."
    )

    with st.expander("Instruções de utilização e sobre a ferramenta"):
        st.markdown(
            """
            1. **Carregue um arquivo CSV** utilizando o seletor abaixo (aceita separador `,` ou `;` e codificação UTF-8 ou Latin-1).
            2. Utilize o **Painel de Controle** na barra lateral para ajustar a quantidade de linhas, aplicar o **Filtro Categórico** e escolher o modo de visualização.
            3. Explore as abas **Dados**, **Estatísticas** e **Gráficos** — todos os cálculos e gráficos atualizam automaticamente conforme os filtros aplicados.
            4. Clique em **Baixar dados filtrados** para exportar o subconjunto filtrado em formato CSV.
            """
        )

    st.divider()

    uploaded_file = st.file_uploader("Selecione um arquivo CSV", type=["csv"])

    if uploaded_file is None:
        st.info(
            "Envie um arquivo CSV acima para iniciar a análise. "
            "Você pode testar com a base de exemplo `dados_vendas.csv` incluída no projeto."
        )
        return

    try:
        df_original = load_csv(uploaded_file.getvalue())
    except ValueError as err:
        st.error(str(err))
        return

    categorical_cols, quantitative_cols = classify_columns(df_original)

    with st.expander("Metadados da Base Original carregada"):
        st.write(
            f"**Arquivo:** `{uploaded_file.name}` | "
            f"**Linhas:** {df_original.shape[0]} | "
            f"**Colunas:** {df_original.shape[1]} "
            f"({len(categorical_cols)} categóricas, {len(quantitative_cols)} quantitativas)"
        )
        st.dataframe(_build_metadata_table(df_original))

    # --- Barra lateral (Etapa 3 e Etapa 4) ---
    st.sidebar.title("Painel de Controle")

    view_mode = st.sidebar.radio(
        "Seção de análise",
        [VIEW_TABS, VIEW_DATA, VIEW_STATS, VIEW_CHARTS],
    )

    st.sidebar.divider()
    st.sidebar.subheader("Exibição dos dados")
    inspected_column = st.sidebar.selectbox(
        "Selecione uma variável para destaque",
        df_original.columns.tolist(),
    )
    row_limit = st.sidebar.slider(
        "Quantidade de linhas exibidas",
        min_value=5,
        max_value=50,
        value=10,
    )
    show_full_table = st.sidebar.checkbox("Visualizar base completa", value=False)
    show_extra_info = st.sidebar.checkbox(
        "Mostrar informações adicionais da base",
        value=False,
    )
    view_options = DataViewOptions(
        row_limit=row_limit,
        show_full_table=show_full_table,
        show_extra_info=show_extra_info,
        inspected_column=inspected_column,
    )

    st.sidebar.divider()
    st.sidebar.subheader("Filtro Categórico")
    if categorical_cols:
        filter_col = st.sidebar.selectbox(
            "Variável Categórica para filtro",
            categorical_cols,
        )
        available_categories = df_original[filter_col].dropna().unique().tolist()
        selected_categories = st.sidebar.multiselect(
            "Selecione as categorias",
            available_categories,
            default=available_categories,
        )
        df_filtered = filter_by_category(df_original, filter_col, selected_categories)
    else:
        st.sidebar.info("Nenhuma Variável Categórica encontrada para filtragem.")
        df_filtered = df_original.copy()

    st.sidebar.divider()
    if st.sidebar.button("Confirmar seleção"):
        st.sidebar.success(
            f"Seleção confirmada! {len(df_filtered)} de {len(df_original)} registros ativos."
        )

    # --- Área Principal (Etapa 7) ---
    renderers = {
        VIEW_DATA: lambda: _render_data_section(df_original, df_filtered, view_options),
        VIEW_STATS: lambda: _render_statistics_section(df_filtered, quantitative_cols),
        VIEW_CHARTS: lambda: _render_charts_section(df_filtered, categorical_cols, quantitative_cols),
    }

    if view_mode == VIEW_TABS:
        tab_dados, tab_stats, tab_graficos = st.tabs(["Dados", "Estatísticas", "Gráficos"])
        with tab_dados:
            renderers[VIEW_DATA]()
        with tab_stats:
            renderers[VIEW_STATS]()
        with tab_graficos:
            renderers[VIEW_CHARTS]()
    else:
        renderers[view_mode]()


if __name__ == "__main__":
    main()
