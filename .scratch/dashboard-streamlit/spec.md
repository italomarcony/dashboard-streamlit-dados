# Spec: Dashboard Interativo de Análise de Dados (Streamlit, Pandas e Matplotlib)

## Contexto e Objetivo

Construir uma aplicação web interativa em Python (`app.py`) utilizando **Streamlit**, **Pandas** e **Matplotlib** para uma pequena empresa explorar bases CSV sem precisar executar comandos Python.

Segue o vocabulário de [GLOSSARY.md](../../GLOSSARY.md) e a arquitetura de [ADR-0001](../../docs/adr/0001-app-py-autocontido.md) (`app.py` único e autocontido com funções puras testáveis separadas da camada de UI).

## Requisitos Funcionais

### 1. Estrutura Inicial e Carregamento (Etapas 1 e 2)
- Página configurada com título, `st.title()`, `st.header()`, `st.subheader()`, texto explicativo em `st.markdown()` e `st.divider()`.
- Carregamento de arquivo CSV via `st.file_uploader(type=["csv"])`.
- Leitura robusta suportando separadores `,` e `;` e fallback de codificação `utf-8` → `latin-1`.
- Exibição das primeiras linhas com `st.dataframe()`, quantidade de linhas e colunas da **Base Original** e da **Base Filtrada**.
- `st.checkbox()` para visualizar/ocultar a base completa.
- `st.slider()` para selecionar quantidade de linhas exibidas entre `5` e `50`.
- Estado inicial sem arquivo carregado deve exibir mensagem orientativa (`st.info()`) sem erro.
- Arquivo CSV inválido ou vazio deve exibir mensagem amigável (`st.error()` / `st.warning()`) sem traceback.

### 2. Barra Lateral e Componentes Interativos (Etapa 3)
- `st.sidebar.title("Painel de Controle")`.
- Componentes obrigatórios presentes e funcionais:
  - `st.sidebar`
  - `st.selectbox()` (seleção de variável/coluna da base e seleção de **Variável Categórica** para filtro)
  - `st.multiselect()` (seleção de categorias para o **Filtro Categórico**)
  - `st.slider()` (quantidade de linhas de 5 a 50 e quantidade de intervalos `bins` do histograma)
  - `st.checkbox()` (mostrar/ocultar base completa e mostrar/ocultar informações adicionais da base)
  - `st.radio()` com `["Todas (Abas)", "Visualização dos dados", "Estatísticas descritivas", "Gráficos"]` (padrão `"Todas (Abas)"`, conciliando Etapa 3 e Etapa 7)
  - `st.button()` na barra lateral apresentando mensagem de confirmação com `st.success()`

### 3. Filtragem com Pandas (Etapa 4)
- Identificação automática de colunas de **Variável Categórica** (`object`, `string`, `category`, `bool`) e **Variável Quantitativa** (numéricas).
- Seleção de uma **Variável Categórica** e suas categorias disponíveis (sem `NaN`) no `st.multiselect` (todas selecionadas por padrão).
- Derivação da **Base Filtrada** sem mutar a **Base Original**.
- Exibição da **Base Filtrada** com `st.dataframe()` e contagem explícita de registros remanescentes (ex: X de Y registros).
- Se não houver colunas categóricas, a **Base Filtrada** é uma cópia da **Base Original**.
- Se o filtro não retornar registros, exibir aviso claro (`st.warning()`) e evitar erros nas seções de estatísticas e gráficos.
- Todos os **Indicadores Estatísticos**, **Gráficos** e **Exportação** usam exclusivamente a **Base Filtrada**.

### 4. Indicadores Estatísticos (Etapa 5)
- Seleção de **Variável Quantitativa** via `st.selectbox()`.
- Cálculo sobre valores não nulos da **Base Filtrada**: média, mediana, mínimo, máximo e desvio padrão.
- Apresentação dos 5 **Indicadores Estatísticos** organizados com `st.columns(5)` usando `st.metric()`.
- Apresentação de tabela de estatísticas descritivas (`describe()`) com `st.dataframe()`.
- Mensagem informativa caso não haja colunas numéricas ou dados válidos na **Base Filtrada**.

### 5. Gráficos com Matplotlib (Etapa 6)
- Seleção do tipo de **Gráfico** (`Histograma`, `Boxplot`, `Gráfico de barras`) via `st.selectbox()` ou `st.radio()`.
- Três gráficos obrigatórios construídos com Matplotlib e exibidos com `st.pyplot(fig)` + `plt.close(fig)`:
  - **Histograma** para **Variável Quantitativa**, com `st.slider()` ajustando a quantidade de intervalos (`bins`).
  - **Boxplot** para **Variável Quantitativa**.
  - **Gráfico de barras** para **Variável Categórica** (frequência por categoria).
- Todos os gráficos possuem título e rótulos claros nos eixos X e Y.
- Mensagem informativa (`st.info()` / `st.warning()`) quando não houver dados suficientes para construir o gráfico selecionado.

### 6. Organização Visual (Etapa 7)
- Hierarquia visual com `st.title()`, `st.header()`, `st.subheader()`, `st.divider()`.
- `st.tabs(["Dados", "Estatísticas", "Gráficos"])` no modo padrão `"Todas (Abas)"`.
- `st.expander()` com instruções de uso e metadados da base de dados.
- `st.info()`, `st.warning()` e `st.error()` nos cenários apropriados.

### 7. Exportação dos Dados Filtrados (Etapa 8)
- Conversão da **Base Filtrada** para CSV UTF-8 sem índice (`index=False`).
- Botão `st.download_button(label="Baixar dados filtrados", file_name="dados_filtrados.csv", mime="text/csv")`.

### 8. Base CSV de Exemplo e Entregáveis
- `app.py` executável com `streamlit run app.py`.
- `requirements.txt` com `streamlit`, `pandas`, `matplotlib`.
- `dados_vendas.csv` com ~120 registros de vendas de uma pequena empresa, com colunas categóricas e quantitativas, alguns `NaN` e outliers suaves.
- `RESPOSTAS_ATIVIDADE.md` e `ROTEIRO_VIDEO.md`.

## Costuras de Teste Acordadas (`tdd`)
1. `load_csv(raw_bytes)`
2. `classify_columns(df)`
3. `filter_by_category(df, column, selected_categories)`
4. `compute_summary_metrics(df, column)` e `compute_descriptive_table(df)`
5. `build_chart(df, chart_type, column, bins)`
6. `export_filtered_csv(df)` + teste de fumaça da UI (`streamlit.testing.v1.AppTest`)
