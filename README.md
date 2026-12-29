# 📊 Dashboard Interativo de Análise de Dados

Aplicação web interativa desenvolvida em Python com **Streamlit**, **Pandas** e **Matplotlib** para exploração de bases CSV, filtragem categórica, cálculo de indicadores estatísticos, visualização gráfica e exportação de dados filtrados.

## Como executar

```bash
pip install -r requirements.txt
streamlit run app.py
```

Após abrir no navegador, faça upload do arquivo `dados_vendas.csv` (incluso no repositório) ou de qualquer outro arquivo CSV (compatível com separadores `,` ou `;` e codificação `UTF-8` ou `Latin-1`).

## Principais funcionalidades

- **Carregamento e visualização**: upload de CSV, seleção de quantidade de linhas (5 a 50), visualização da base completa, destaque de variável e metadados da base em `st.expander()`.
- **Barra lateral (`Painel de Controle`)**: modo de visualização (`st.radio`), seleção de variável (`st.selectbox`), **Filtro Categórico** (`st.multiselect`), controles de exibição (`st.slider`, `st.checkbox`) e botão de confirmação (`st.button` + `st.success`).
- **Indicadores estatísticos**: 5 métricas em colunas (`Média`, `Mediana`, `Mínimo`, `Máximo` e `Desvio padrão`) e tabela descritiva completa (`describe()`), recalculados dinamicamente sobre a Base Filtrada.
- **Gráficos com Matplotlib**: **Histograma** (com `slider` de `bins`), **Boxplot** (destacando *outliers*) e **Gráfico de barras** para variáveis categóricas.
- **Exportação**: download da Base Filtrada em CSV UTF-8 sem índice (`dados_filtrados.csv`).

## Estrutura do projeto

- `app.py` — código completo e autocontido da aplicação Streamlit.
- `requirements.txt` — dependências (`streamlit`, `pandas`, `matplotlib`).
- `dados_vendas.csv` — base de exemplo com 120 vendas de uma pequena empresa.
- `tests/test_app.py` — suíte de testes automatizados (`pytest` + `AppTest`).
- `RESPOSTAS_ATIVIDADE.md` — respostas às questões teóricas (Etapas 1–8), checklist (Etapa 9) e reflexão (Etapa 10).
- `ROTEIRO_VIDEO.md` — roteiro cronometrado de apresentação em vídeo (Etapa 11).

## Executar os testes

```bash
pytest -v
```
