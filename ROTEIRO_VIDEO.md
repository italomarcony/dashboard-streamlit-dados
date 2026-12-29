# Roteiro de Apresentação em Vídeo (Etapa 11)

- **Duração sugerida:** 6 a 8 minutos (dentro da faixa de 5 a 10 minutos solicitada).
- **Preparação antes de gravar:**
  1. Deixe o terminal aberto na pasta `dashboard-streamlit` com o ambiente virtual ativado.
  2. Tenha o arquivo `app.py` aberto no editor (VS Code ou similar) para mostrar os trechos principais do código.
  3. Deixe o arquivo `dados_vendas.csv` fácil de localizar na pasta do projeto para fazer o upload ao vivo.

---

## Bloco 1 – Introdução e execução da aplicação (0:00 – 1:00)

- **O que fazer na tela:**
  - Mostre brevemente a estrutura da pasta (`app.py`, `requirements.txt`, `dados_vendas.csv`).
  - No terminal, execute:
    ```bash
    streamlit run app.py
    ```
  - Aguarde o navegador abrir na tela inicial do dashboard (ainda sem arquivo carregado).
- **O que falar:**
  - Apresente-se e contextualize o objetivo da atividade: criar um **Dashboard Interativo de Análise de Dados** com **Streamlit**, **Pandas** e **Matplotlib** para uma pequena empresa explorar planilhas CSV sem precisar programar.
  - Destaque o estado inicial sem arquivo: a mensagem orientativa (`st.info`) e o `st.expander("Instruções de utilização e sobre a ferramenta")` garantem que não haja erro quando nenhum CSV foi enviado ainda.

---

## Bloco 2 – Carregamento da base CSV e barra lateral (1:00 – 2:30)

- **O que fazer na tela:**
  - Clique em **Browse files** no `st.file_uploader()` e selecione `dados_vendas.csv`.
  - Abra rapidamente o `st.expander("Metadados da Base Original carregada")` mostrando os 120 registros, 10 colunas (5 categóricas e 5 quantitativas) e contagem de nulos.
  - Na barra lateral (**Painel de Controle**):
    - Troque a opção em **"Selecione uma variável para destaque"** (ex.: `Valor_Total`) e mostre o cartão `st.info` atualizando na hora.
    - Arraste o `slider` **"Quantidade de linhas exibidas"** (de 10 para 25) e marque/desmarque **"Visualizar base completa"** e **"Mostrar informações adicionais da base"**.
    - Clique no botão **"Confirmar seleção"** para exibir a confirmação em verde (`st.success`).
- **O que falar:**
  - Explique como os componentes interativos na barra lateral (`st.sidebar`) permitem que qualquer funcionário explore a base sem mexer no código.
  - Mencione que a função `load_csv()` trata automaticamente separadores `,`/`;` e codificações `utf-8`/`latin-1`.

---

## Bloco 3 – Filtragem com Pandas e estado vazio (2:30 – 3:45)

- **O que fazer na tela:**
  - Na barra lateral, em **Filtro Categórico**, escolha `Regiao`.
  - No `multiselect`, deixe apenas **Sudeste** e **Sul** selecionadas -> mostre os cartões no topo comparando **Registros na Base Original (120)** vs **Registros na Base Filtrada**.
  - Deixe apenas **1 categoria** (ex.: `Sul`) e observe a atualização imediata.
  - Remova todas as categorias do `multiselect` (filtro vazio) -> mostre o aviso amigável (`st.warning`), sem nenhum erro de execução, e o botão de download desabilitado.
  - Restaure 2 ou 3 categorias (ex.: `Sudeste` e `Sul`) para seguir com a demonstração.
- **O que falar:**
  - Destaque a diferença entre a **Base Original** (intacta) e a **Base Filtrada** (gerada via `df[df[column].isin(selected_categories)].copy()`), e que todas as abas seguintes consomem exclusivamente a Base Filtrada.

---

## Bloco 4 – Indicadores estatísticos (3:45 – 4:45)

- **O que fazer na tela:**
  - Clique na aba **Estatísticas**.
  - Selecione `Valor_Total` no `st.selectbox`.
  - Aponte os **5 indicadores** organizados com `st.columns(5)` e `st.metric()` (**Média**, **Mediana**, **Mínimo**, **Máximo** e **Desvio padrão**) e role brevemente até a **Tabela de estatísticas descritivas** (`describe()`).
  - Altere rapidamente o filtro de `Regiao` na barra lateral (ex.: filtre apenas `Nordeste`) e mostre os indicadores mudando em tempo real.
- **O que falar:**
  - Explique que o Pandas calcula as medidas ignorando valores ausentes (`dropna()`) e que recalcular após o filtro garante coerência analítica.

---

## Bloco 5 – Gráficos com Matplotlib e organização visual (4:45 – 6:15)

- **O que fazer na tela:**
  - Clique na aba **Gráficos**.
  - **Histograma:** selecione `Valor_Total`, mova o `slider` de **bins** (ex.: de 15 para 8 e depois para 25) mostrando o gráfico atualizando dinamicamente.
  - **Boxplot:** troque o tipo de gráfico para **Boxplot** em `Valor_Total` e aponte os pontos isolados no topo (os pedidos corporativos de alto valor — *outliers* — presentes na base `dados_vendas.csv`).
  - **Gráfico de barras:** troque para **Gráfico de barras** e selecione `Categoria` (ou `Canal_Venda`), destacando títulos, rótulos nos eixos X e Y e atualização conforme o filtro lateral.
  - Mostre também o `st.sidebar.radio("Seção de análise")` alternando de **"Todas (Abas)"** para uma seção focada e voltando para **"Todas (Abas)"**.
- **O que falar:**
  - Explique a diferença entre o Histograma (distribuição de variável quantitativa em intervalos), o Boxplot (quartis e identificação de valores extremos) e o Gráfico de Barras (frequência de variável categórica).

---

## Bloco 6 – Exportação CSV e walkthrough do código (6:15 – 7:45)

- **O que fazer na tela:**
  - Volte à aba **Dados**, clique em **"Baixar dados filtrados"** (`st.download_button`) e abra rapidamente o arquivo `dados_filtrados.csv` baixado para comprovar que contém apenas as regiões filtradas (sem índice extra).
  - Alterne para o editor com `app.py` aberto e percorra em ~1 minuto as funções principais:
    1. `load_csv()` e `classify_columns()` — leitura robusta e detecção de colunas categóricas/quantitativas com Pandas.
    2. `filter_by_category()` — filtragem sem mutar a Base Original.
    3. `compute_summary_metrics()` e `compute_descriptive_table()` — indicadores estatísticos com Pandas.
    4. `build_chart()` — criação dos três gráficos Matplotlib com `st.pyplot(fig)` + `plt.close(fig)`.
    5. `export_filtered_csv()` e `main()` — integração da camada Streamlit (`sidebar`, `tabs`, `columns`, `expander`, `download_button`).
- **O que falar:**
  - Resuma o papel de cada biblioteca: **Streamlit** constrói a interface web reativa, **Pandas** lê, filtra e analisa os dados tabulares, e **Matplotlib** gera os gráficos estatísticos.
  - Encerre agradecendo e mostrando que o projeto também conta com `requirements.txt` e testes automatizados (`pytest`) validando todas as funções principais.
