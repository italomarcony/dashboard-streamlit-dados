# Dashboard de Análise de Dados

Ferramenta interativa para exploração, filtragem, cálculo de indicadores estatísticos, visualização gráfica e exportação de bases de dados tabulares de uma pequena empresa.

## Language

**Base Original**:
O conjunto completo de registros carregado a partir de um arquivo CSV enviado pelo usuário, mantido intacto durante toda a sessão.
_Avoid_: Planilha bruta, tabela principal, dataset cru

**Base Filtrada**:
O subconjunto de registros derivado da **Base Original** após a aplicação do **Filtro Categórico**, usado como única fonte para **Indicador Estatístico**, **Gráfico** e **Exportação**.
_Avoid_: Tabela recortada, dados selecionados, resultado

**Variável Categórica**:
Uma coluna qualitativa da **Base Original** cujos valores distintos representam grupos ou categorias usados para filtragem ou contagem de frequências.
_Avoid_: Coluna texto, atributo qualitativo, dimensão

**Variável Quantitativa**:
Uma coluna numérica da **Base Original** sobre a qual são calculados cada **Indicador Estatístico** e gráficos de distribuição.
_Avoid_: Coluna número, campo métrico, medida

**Filtro Categórico**:
A seleção de uma **Variável Categórica** e de zero, uma ou mais de suas categorias disponíveis para derivar a **Base Filtrada**.
_Avoid_: Busca, corte, filtro de tabela

**Indicador Estatístico**:
Uma medida descritiva resumida (média, mediana, mínimo, máximo ou desvio padrão) calculada sobre os valores não nulos de uma **Variável Quantitativa** na **Base Filtrada**.
_Avoid_: KPI, métrica solta, resumo numérico

**Gráfico**:
Uma visualização construída sobre a **Base Filtrada** em um de três formatos obrigatórios: Histograma ou Boxplot (para **Variável Quantitativa**) ou Gráfico de Barras (para **Variável Categórica**).
_Avoid_: Plot, figura, chart

**Exportação**:
O arquivo CSV gerado sob demanda contendo exclusivamente os registros atuais da **Base Filtrada**, sem coluna de índice artificial.
_Avoid_: Download, backup, relatório
