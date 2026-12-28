# Smart Supply AI

**Sistema inteligente de análise de demanda e gestão de estoque.**

O Smart Supply AI é um projeto desenvolvido em Python com o objetivo de explorar o uso de análise de dados e inteligência artificial na gestão de estoques e na cadeia de suprimentos. 
A proposta é simular movimentações de estoque, analisar padrões de demanda, identificar possíveis rupturas e, nas próximas etapas, desenvolver mecanismos de previsão e recomendação de reposição.

## Objetivos

- Gerar dados sintéticos de movimentação de estoque.
- Armazenar informações em um banco de dados SQLite.
- Analisar demanda, vendas, estoque e vendas perdidas.
- Construir visualizações para apoiar a análise operacional.
- Desenvolver futuramente modelos preditivos e recomendações de reposição.

## Tecnologias utilizadas

- **Python 3.9** — linguagem principal.
- **Pandas e NumPy** — manipulação e análise de dados.
- **Matplotlib** — visualização de dados.
- **SQLite** — armazenamento estruturado.
- **Unittest** — testes automatizados.
- **Git e GitHub** — versionamento e publicação.

## Estrutura do projeto

```text
smart-supply-ai/
├── app/
├── data/
│   ├── raw/
│   └── processed/
├── docs/
├── models/
├── notebooks/
├── reports/
│   └── figures/
├── src/
│   └── smart_supply/
│       ├── analysis.py
│       ├── data_generator.py
│       ├── database.py
│       ├── eda.py
│       ├── migrate_database.py
│       └── repositories/
│           ├── __init__.py
│           └── inventory_repository.py
├── tests/
├── .dockerignore
├── .gitignore
├── Dockerfile
├── README.md
└── requirements.txt
```

## Dados

O projeto utiliza dados sintéticos, gerados para simular movimentações de estoque em uma operação de varejo.

A base inicial contempla três produtos e um período simulado de 90 dias, totalizando 270 registros no arquivo CSV de origem.

Os dados são utilizados para estudar indicadores como:

- Demanda diária.
- Unidades vendidas.
- Estoque disponível.
- Vendas perdidas.
- Ocorrências de ruptura.

**Observação:** os dados são simulados e não representam operações comerciais reais.

## Banco de dados

O projeto utiliza SQLite para persistência dos dados.

As tabelas principais são:

- `products`
- `simulation_runs`
- `inventory_movements`

## Análise exploratória

O projeto contempla análises e visualizações relacionadas à demanda, evolução do estoque e vendas perdidas.

Os gráficos gerados são armazenados em `reports/figures/`.

## Instalação

Clone o repositório e entre na pasta do projeto:

```bash
git clone https://github.com/rebecamenezesgomes-source/smart-supply-ai.git
cd smart-supply-ai
```

Crie e ative um ambiente virtual:

```bash
python3 -m venv venv
source venv/bin/activate
```

Instale as dependências:

```bash
python -m pip install -r requirements.txt
```

## Inicialização do banco de dados

Com o ambiente virtual ativado:

```bash
PYTHONPATH=src python -m smart_supply.database
```

## Testes automatizados

Execute:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Os testes verificam funcionalidades do gerador de dados, banco de dados e repositório de movimentações.

## Roadmap

- [x] Estrutura inicial do projeto.
- [x] Geração de dados sintéticos.
- [x] Integração com SQLite.
- [x] Camada de repositório.
- [x] Testes automatizados iniciais.
- [x] Primeiras análises exploratórias.
- [ ] Aprimoramento da análise exploratória.
- [ ] Engenharia de atributos (*Feature Engineering*).
- [ ] Desenvolvimento de modelos de previsão de demanda.
- [ ] Motor inteligente de reposição de estoque.
- [ ] Dashboard interativo.
- [ ] Documentação técnica e publicação final.

## Status

Projeto em desenvolvimento.

Desenvolvido como projeto de estudos na área de Ciência de Dados, Machine Learning e Inteligência Artificial aplicada à cadeia de suprimentos.
