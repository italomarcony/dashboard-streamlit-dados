# Respostas das Questões – Atividade Prática (Streamlit, Pandas e Matplotlib)

Este documento reúne as respostas às questões propostas ao longo das **Etapas 1 a 8**, o checklist verificado da **Etapa 9** e a reflexão completa da **Etapa 10**, tomando como referência a aplicação desenvolvida em `app.py` e a base `dados_vendas.csv`.

---

## Etapa 1 – Preparação do ambiente

**Questão:** *Qual é a principal diferença entre executar um programa Python convencional no terminal e desenvolver uma interface utilizando Streamlit?*

Em um programa Python convencional executado no terminal, a interação é linear e textual (`input()`/`print()`): o usuário precisa executar comandos, digitar parâmetros no console e interpretar saídas em texto puro, sendo difícil explorar cenários ou visualizar gráficos de forma interativa. Já com o **Streamlit**, o próprio script Python é servido como uma aplicação web acessível no navegador, com componentes visuais (botões, seletores, tabelas, abas e gráficos) que reagem automaticamente às ações do usuário sem exigir conhecimento de HTML, CSS ou JavaScript.

---

## Etapa 2 – Carregamento e apresentação dos dados

- **Qual é a função do `st.file_uploader()`?**
  Ele cria um componente de envio de arquivos na interface web, permitindo que o usuário escolha um arquivo local (neste projeto, restrito a `.csv` via `type=["csv"]`) e disponibiliza seu conteúdo em memória para o Python ler diretamente com o Pandas (`load_csv(uploaded_file.getvalue())`), sem precisar alterar caminhos fixos no código.

- **Qual é a diferença entre `st.write()` e `st.dataframe()`?**
  `st.write()` é uma função genérica ("canivete suíço") capaz de renderizar diversos tipos de objetos (texto Markdown, números, dicionários, DataFrames e figuras) escolhendo automaticamente uma exibição padrão. Já `st.dataframe()` é especializado em tabelas interativas: permite ordenação por colunas, rolagem horizontal/vertical, busca interna e dimensionamento limpo para inspeção de bases tabulares.

- **Como o Streamlit atualiza a interface quando o usuário modifica um componente?**
  O Streamlit segue um modelo de **reexecução reativa de cima para baixo**: sempre que o usuário interage com um widget (como alterar um `slider`, selecionar categorias no `multiselect` ou trocar de gráfico), o Streamlit reexecuta o script `app.py` inteiro do início ao fim com os novos valores dos widgets, recalculando filtros, estatísticas e gráficos e atualizando a página no navegador automaticamente.

---

## Etapa 3 – Construção da barra lateral e componentes interativos

**Questão:** *Como os componentes interativos facilitam a utilização de uma aplicação por usuários que não conhecem Python?*

Os componentes interativos (`selectbox`, `multiselect`, `slider`, `checkbox`, `radio`, `button`) traduzem operações técnicas de programação — como fatiamento de DataFrames, filtragem booleana, troca de colunas ou ajuste de parâmetros de gráficos — em controles visuais intuitivos. Assim, funcionários da empresa podem explorar diferentes recortes de vendas apenas clicando e arrastando controles na barra lateral, sem nunca abrir um editor de código ou escrever comandos Pandas/Matplotlib.

---

## Etapa 4 – Aplicação de filtros com Pandas

- **Qual é a diferença entre a base original e a base filtrada?**
  A **Base Original** (`df_original`) preserva integralmente todos os registros carregados do arquivo CSV (ex.: 120 vendas em `dados_vendas.csv`) e nunca é modificada em memória. A **Base Filtrada** (`df_filtered`) é um novo DataFrame derivado da Base Original contendo apenas os registros que atendem às categorias escolhidas no **Filtro Categórico** (`filter_by_category`).

- **O que acontece quando o usuário seleciona apenas uma categoria?**
  A Base Filtrada passa a conter somente as linhas correspondentes àquela única categoria (por exemplo, apenas vendas da região `Sul`). Consequentemente, a contagem de registros exibida diminui, os 5 indicadores estatísticos e a tabela `describe()` são recalculados apenas para aquele recorte, os gráficos refletem somente aquele subconjunto e a exportação CSV incluirá apenas essas linhas.

- **Como o Pandas e o Streamlit trabalham em conjunto nessa funcionalidade?**
  O Streamlit captura as escolhas do usuário por meio de `st.sidebar.selectbox()` (qual Variável Categórica filtrar) e `st.sidebar.multiselect()` (quais categorias manter) e dispara a reexecução do script; o Pandas executa a filtragem booleana vetorizada (`df[df[column].isin(selected_categories)].copy()`) e devolve o DataFrame filtrado para o Streamlit renderizar tabelas, métricas, gráficos e o botão de download.

---

## Etapa 5 – Construção de indicadores estatísticos

- **Qual é a vantagem de utilizar `st.metric()`?**
  O `st.metric()` destaca números-chave em formato de cartão visual (rótulo claro + valor em tipografia grande), facilitando a leitura executiva imediata dos principais indicadores (Média, Mediana, Mínimo, Máximo e Desvio Padrão) sem que o usuário precise procurar esses valores no meio de uma tabela densa.

- **Como `st.columns()` contribui para a organização da interface?**
  `st.columns()` divide a largura da tela em colunas lado a lado (como `st.columns(5)` para os 5 indicadores estatísticos), aproveitando melhor o espaço horizontal, evitando rolagem vertical excessiva e permitindo comparar métricas rapidamente em uma única linha visual.

- **Por que os indicadores devem ser recalculados após a aplicação dos filtros?**
  Porque o objetivo do filtro é analisar um subconjunto específico do negócio (como uma região ou uma categoria de produto). Se os indicadores continuassem usando a Base Original, mostrariam números inconsistentes com a tabela e os gráficos filtrados, levando o usuário a interpretações equivocadas.

---

## Etapa 6 – Construção de gráficos com Matplotlib

- **Qual é a função de `st.pyplot()`?**
  `st.pyplot(fig)` recebe uma figura gerada pelo Matplotlib (`matplotlib.figure.Figure`) e a renderiza dentro da página web do Streamlit. Em seguida, chamar `plt.close(fig)` libera a memória da figura no servidor, evitando vazamento de recursos após múltiplas interações.

- **Qual é a diferença entre histograma e gráfico de barras?**
  O **Histograma** representa a distribuição de frequência de uma **Variável Quantitativa** contínua ou numérica agrupada em intervalos contíguos (*bins*), mostrando concentração, assimetria e dispersão. Já o **Gráfico de Barras** representa a contagem (frequência) de categorias discretas de uma **Variável Categórica**, onde cada barra corresponde a uma categoria independente (ex.: `Eletrônicos`, `Informática`, `Escritório`).

- **Por que o boxplot é útil na identificação de valores extremos?**
  O **Boxplot** resume visualmente os quartis (Q1, mediana/Q2 e Q3) e o intervalo interquartil (IQR = Q3 − Q1), traçando "bigodes" até os limites esperados e plotando explicitamente como pontos isolados quaisquer valores que fiquem fora desses limites (*outliers*). Em `dados_vendas.csv`, por exemplo, pedidos corporativos de grande volume em `Valor_Total` aparecem imediatamente como pontos acima do limite superior.

- **Como os componentes interativos permitem modificar os gráficos sem alterar manualmente o código?**
  Os valores retornados por `st.selectbox()` (tipo de gráfico e coluna analisada) e `st.slider()` (quantidade de `bins` do histograma, de 5 a 40) são passados como argumentos diretos para a função `build_chart(df_filtered, chart_type, selected_col, bins=bins)`. Cada mudança no widget reexecuta a função com os novos parâmetros e redesenha a figura dinamicamente.

---

## Etapa 7 – Organização visual da interface

- **Qual é a vantagem de utilizar abas (`st.tabs()`)?**
  As abas agrupam tarefas distintas (**Dados**, **Estatísticas** e **Gráficos**) em painéis separados dentro da mesma tela, reduzindo a poluição visual e o excesso de rolagem vertical, ao mesmo tempo em que mantêm a troca entre visões instantânea.

- **Em quais situações uma mensagem de aviso é necessária?**
  Mensagens de orientação e aviso (`st.info()`, `st.warning()`, `st.error()`) são essenciais sempre que há estados previsíveis sem dados ou com entrada inválida: quando nenhum CSV foi carregado ainda, quando o CSV enviado está vazio ou corrompido, quando um filtro não retorna nenhum registro, ou quando não existem variáveis compatíveis (por exemplo, tentar gerar um histograma em uma base sem colunas numéricas). Elas evitam erros de execução (*tracebacks*) na tela e dizem ao usuário exatamente como prosseguir.

- **Como a organização visual influencia a experiência do usuário?**
  Uma hierarquia clara (`st.title`, `st.header`, `st.subheader`, `st.divider`), controles concentrados na barra lateral (`st.sidebar`), informações complementares recolhíveis (`st.expander`) e métricas em colunas diminuem a carga cognitiva, orientam o olhar para o que importa e transmitem confiança a usuários não técnicos.

---

## Etapa 8 – Exportação dos dados filtrados

**Questão:** *Qual é a importância de permitir a exportação dos dados em aplicações de análise?*

A exportação em CSV (`st.download_button`) fecha o ciclo analítico: depois de explorar e filtrar os dados no dashboard, o usuário consegue levar exatamente o recorte desejado para outros fluxos de trabalho da empresa — como enviar um relatório por e-mail, abrir no Excel/Google Sheets, anexar em apresentações ou arquivar evidências de uma análise específica.

---

## Etapa 9 – Verificação dos 10 testes obrigatórios

| # | Cenário de teste | Resultado esperado / verificado |
|---|---|---|
| 1 | Carregar base CSV válida (`dados_vendas.csv`) | Lê 120 linhas e 10 colunas sem erros; suporta também `;` e `latin-1`. |
| 2 | Alterar quantidade de linhas exibidas (`slider` 5–50) | Atualiza imediatamente o recorte exibido na tabela de prévia. |
| 3 | Selecionar diferentes variáveis (`selectbox`) | Atualiza destaque da variável na aba Dados, indicadores na aba Estatísticas e variável nos Gráficos. |
| 4 | Aplicar filtros usando `multiselect` | Recalcula `Base Filtrada` preservando a `Base Original` intacta. |
| 5 | Verificar atualização dos indicadores estatísticos | Os 5 cartões `st.metric()` e a tabela `describe()` mudam em tempo real com o filtro. |
| 6 | Alternar entre os três gráficos | Alterna entre Histograma, Boxplot e Gráfico de Barras com variáveis compatíveis e rótulos nos dois eixos. |
| 7 | Modificar quantidade de intervalos do histograma (`slider`) | Redesenha o histograma imediatamente com o número de `bins` escolhido (5 a 40). |
| 8 | Exportar os dados filtrados (`st.download_button`) | Gera `dados_filtrados.csv` em UTF-8 sem índice contendo apenas as linhas filtradas. |
| 9 | Nenhum arquivo carregado | Exibe mensagem amigável via `st.info()` sem exceções (validado automaticamente via `AppTest`). |
| 10 | Filtro sem registros (todas as categorias desmarcadas) | Exibe `st.warning()`, desabilita o botão de download e impede erros nas abas de Estatísticas e Gráficos. |

---

## Etapa 10 – Análise e reflexão

**a) Qual é a principal finalidade do Streamlit?**
Transformar scripts Python de análise de dados em aplicações web interativas de forma rápida e produtiva, fornecendo componentes de interface (inputs, layouts, tabelas e gráficos) diretamente em Python, sem necessidade de desenvolver frontend separado em HTML, CSS ou JavaScript.

**b) Qual é o papel do Pandas na aplicação desenvolvida?**
O Pandas é o motor de manipulação e análise de dados: realiza a leitura do CSV em um `DataFrame`, identifica automaticamente tipos de colunas (categóricas e quantitativas), executa a filtragem sem alterar a Base Original, trata valores ausentes (`dropna()`), calcula estatísticas descritivas (`mean`, `median`, `min`, `max`, `std`, `describe`) e serializa a Base Filtrada de volta para CSV.

**c) Qual é o papel do Matplotlib?**
O Matplotlib é responsável pela construção das visualizações gráficas (Histograma, Boxplot e Gráfico de Barras), permitindo controle preciso sobre intervalos (`bins`), cores, títulos, rótulos dos eixos, rotação de legendas e grade visual, entregando figuras prontas para exibição no Streamlit via `st.pyplot()`.

**d) Qual componente do Streamlit você considerou mais útil? Justifique.**
O `st.sidebar.multiselect()` combinado com `st.tabs()` foi o conjunto mais útil. O `multiselect` entrega o maior ganho analítico ao usuário final, pois permite recortar dinamicamente qualquer combinação de categorias com impacto imediato em toda a aplicação (tabelas, métricas, gráficos e exportação); já o `st.tabs()` mantém essa riqueza de análises limpa e organizada sem sobrecarregar a tela.

**e) Como os componentes interativos modificam o comportamento da aplicação?**
Cada componente interativo funciona como uma variável de entrada reativa: ao mudar seu valor, o Streamlit reexecuta o script com o novo estado, fazendo com que a filtragem em Pandas, os cálculos estatísticos, as figuras Matplotlib e o arquivo CSV de exportação sejam recalculados automaticamente em cadeia.

**f) Qual é a diferença entre apresentar uma tabela estática e desenvolver um dashboard interativo?**
Uma tabela estática oferece apenas uma fotografia fixa dos dados, exigindo esforço manual do usuário para somar, filtrar ou gerar gráficos em outra ferramenta sempre que surge uma nova pergunta. Um dashboard interativo permite investigação exploratória em tempo real: o usuário testa hipóteses, isola segmentos, compara distribuições e extrai recortes prontos em poucos segundos.

**g) Quais dificuldades foram encontradas durante o desenvolvimento?**
1. **Compatibilidade de tipos textuais no Pandas 3**: versões recentes do Pandas utilizam dtype `string`/`str` em vez de apenas `object`, exigindo incluir `"string"` em `select_dtypes(include=["object", "string", "category", "bool"])` para detectar corretamente as Variáveis Categóricas.
2. **Backend gráfico do Matplotlib em ambiente web/testes**: o backend padrão `TkAgg` pode gerar avisos de thread em execuções automatizadas; configurar `matplotlib.use("Agg")` antes do `pyplot` garantiu estabilidade e rapidez.
3. **Conciliar `st.radio()` e `st.tabs()` sem redundância**: solucionado oferecendo `"Todas (Abas)"` como opção padrão do `st.sidebar.radio()` ao lado das três seções individuais.
4. **Tratar casos de borda previsíveis**: arquivos CSV separados por `;` ou em `latin-1`, desvios padrão com apenas 1 registro válido (`NaN`) e filtros vazios precisaram de validações explícitas para nunca exibir erros técnicos ao usuário.

**h) Que novas funcionalidades poderiam ser adicionadas para melhorar a aplicação?**
- **Filtros combinados e numéricos**: permitir filtrar simultaneamente por mais de uma Variável Categórica e por faixas de valores numéricos (`st.slider` de intervalo mínimo/máximo) ou datas.
- **Gráficos adicionais**: gráfico de dispersão (*scatter plot*) para analisar correlação entre duas Variáveis Quantitativas e séries temporais quando houver coluna de data.
- **Matriz de correlação e detecção automática de outliers**: exibir correlações entre variáveis numéricas e listar os registros classificados como valores extremos.
- **Exportação de gráficos e relatório**: permitir baixar o gráfico atual em PNG e gerar um resumo estatístico em Excel (`.xlsx`) ou PDF.
