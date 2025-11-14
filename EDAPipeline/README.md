# EDAPipeline — EDA simples

Este repositório contém um script simples para realizar uma Análise Exploratória de Dados (EDA) sobre um dataset existente. O objetivo é servir como exemplo para integração em pipelines (por exemplo, Jenkins).

Conteúdo relevante:

- `eda.py`: script Python que carrega um dataset (CSV local ou nome do seaborn), gera estatísticas, plots e salva artefatos.
- `requirements.txt`: dependências Python necessárias.
- `Jenkinsfile`: pipeline de exemplo para Jenkins (instala dependências, executa o script e arquiva artefatos).

Como usar localmente

1. Criar e ativar um virtualenv (macOS/Linux):

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r EDAPipeline/requirements.txt
```

2. Rodar o EDA usando um dataset do seaborn (padrão `titanic`):

```bash
python EDAPipeline/eda.py --name titanic --output-dir artifacts
```

3. Ou usar um CSV local:

```bash
python EDAPipeline/eda.py --dataset /caminho/para/meu.csv --output-dir artifacts
```

Os artefatos (plots, CSVs e `report.md`) serão salvos em um subdiretório de `artifacts/` com timestamp.

Integração com Jenkins

O `Jenkinsfile` de exemplo cria um venv, instala dependências e executa o `eda.py`. O estágio `post` arquiva os artefatos gerados.

Notas

- O script usa datasets do pacote `seaborn` por conveniência; se você estiver offline ou preferir, passe um CSV local com `--dataset`.
- Para datasets muito grandes, ajuste o script para processar por amostras ou aumentar recursos do agente Jenkins.
