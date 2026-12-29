# Manter lógica de análise e interface Streamlit em um único `app.py`

A atividade exige a entrega de um único arquivo `app.py` executável diretamente via `streamlit run app.py`. Decidimos manter as funções puras de análise (leitura CSV, filtragem, estatísticas, gráficos e exportação) e a camada de interface Streamlit dentro de `app.py`, separadas por responsabilidade e protegidas por `if __name__ == "__main__":`, para garantir entrega autocontida sem sacrificar a testabilidade via TDD.

## Considered Options

- **Separar em `src/analytics.py` + `app.py`**: rejeitada porque o avaliador pode baixar e executar apenas `app.py` isoladamente, o que causaria `ModuleNotFoundError`.
- **Inline completo sem funções puras**: rejeitada porque acopla regras de negócio aos widgets do Streamlit e impede testes automatizados confiáveis nas costuras puras.
