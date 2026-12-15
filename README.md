# Business Financial Analysis

Projeto de análise de dados financeiros utilizando Python, com foco na comparação histórica de **ArcelorMittal, Vale e Itaú Unibanco**.

## Objetivo

Coletar, tratar e analisar dados financeiros para comparar o desempenho histórico e a volatilidade das empresas.

## Tecnologias

- Python
- Pandas
- yfinance
- Matplotlib

## Empresas analisadas

| Empresa | Ticker |
|---|---|
| ArcelorMittal | MT |
| Vale | VALE3.SA |
| Itaú Unibanco | ITUB4.SA |

## Etapas do projeto

1. Coleta de dados com Yahoo Finance.
2. Tratamento e organização dos dados com Pandas.
3. Análise exploratória (EDA).
4. Cálculo dos retornos diários.
5. Identificação de valores extremos.
6. Cálculo do retorno acumulado.
7. Cálculo da volatilidade anualizada.
8. Visualização dos resultados com Matplotlib.

## Resultados

| Empresa | Retorno acumulado | Volatilidade anualizada |
|---|---:|---:|
| ArcelorMittal | 2.609,87% | 53,91% |
| Itaú Unibanco | 5.158,11% | 34,30% |
| Vale | 3.932,35% | 39,15% |

*Resultados históricos do período analisado, não representando projeções futuras.*

## Estrutura

```text
business-financial-analysis/
├── data/
│   ├── raw/
│   └── processed/
├── imagens/
├── src/
│   └── analise-acoes.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Como executar

```bash
git clone https://github.com/Markalvs/business-financial-analysis.git

cd business-financial-analysis

python -m venv .venv

.venv\Scripts\activate

pip install -r requirements.txt

python src/analise-acoes.py
```

## Autor

**Mark Alves**

Engenharia de Produção | Python | Análise de Dados

[GitHub](https://github.com/Markalvs)