
# ============================================================
# PROJETO: BUSINESS FINANCIAL ANALYSIS
# Empresas: ArcelorMittal, Vale e Itaú Unibanco
# Objetivo: Coleta, tratamento e análise de dados financeiros
# ============================================================


# ============================================================
# 1. IMPORTAÇÃO DAS BIBLIOTECAS
# ============================================================

import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt

from pathlib import Path


# ============================================================
# 2. CONFIGURAÇÃO DOS DIRETÓRIOS
# ============================================================

DATA_RAW = Path("data/raw")
DATA_PROCESSED = Path("data/processed")
IMAGES = Path("imagens")

DATA_RAW.mkdir(parents=True, exist_ok=True)
DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
IMAGES.mkdir(parents=True, exist_ok=True)


# ============================================================
# 3. CONFIGURAÇÃO DAS EMPRESAS
# ============================================================

EMPRESAS = {
    "ArcelorMittal": "MT",
    "Vale": "VALE3.SA",
    "Itaú Unibanco": "ITUB4.SA"
}

NOMES_ARQUIVOS = {
    "ArcelorMittal": "arcelormittal",
    "Vale": "vale",
    "Itaú Unibanco": "itau"
}


# ============================================================
# 4. FUNÇÃO DE EXPORTAÇÃO
# ============================================================

def exportar_dados(dados, caminho):

    if dados.empty:
        print(f"Arquivo não atualizado: {caminho}")
        return

    dados.to_csv(
        caminho,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"Arquivo salvo: {caminho}")


# ============================================================
# 5. COLETA DOS DADOS HISTÓRICOS
# ============================================================

def coletar_acoes(ticker, nome):

    print(f"\nColetando dados de {nome}...")

    empresa = yf.Ticker(ticker)

    # Solicita o histórico completo com preços ajustados.
    dados = empresa.history(
        period="max",
        auto_adjust=True
    )

    if dados.empty:

        print(f"Nenhum dado encontrado para {nome}.")

        return empresa, pd.DataFrame()

    # Transforma o índice em coluna.
    dados = dados.reset_index()

    # Padroniza o nome da coluna de data.
    if "Datetime" in dados.columns:
        dados = dados.rename(
            columns={"Datetime": "Date"}
        )

    print(f"\nDADOS HISTÓRICOS - {nome}")
    print(dados.head())

    return empresa, dados


# ============================================================
# 6. COLETA E EXPORTAÇÃO DAS EMPRESAS
# ============================================================

dados_empresas = {}

for nome, ticker in EMPRESAS.items():

    empresa, dados = coletar_acoes(
        ticker,
        nome
    )

    dados_empresas[nome] = {
        "empresa": empresa,
        "ticker": ticker,
        "dados": dados
    }

    arquivo = (
        NOMES_ARQUIVOS[nome] + "_stock.csv"
    )

    exportar_dados(
        dados,
        DATA_RAW / arquivo
    )


# ============================================================
# 7. COLETA DAS RECEITAS TRIMESTRAIS
# ============================================================

def coletar_receita(empresa, nome):

    print(f"\nConsultando receita trimestral de {nome}...")

    try:

        demonstrativos = empresa.quarterly_income_stmt

        if demonstrativos.empty:

            print(f"Demonstrativo vazio para {nome}.")

            return pd.DataFrame(
                columns=["Date", "Revenue"]
            )

        # Indicadores aceitos, em ordem de prioridade.
        indicadores_prioritarios = [
            "Total Revenue",
            "Operating Revenue",
            "Revenue"
        ]

        # Localiza os indicadores disponíveis.
        indicadores_disponiveis = {
            str(indicador).strip().lower(): indicador
            for indicador in demonstrativos.index
        }

        indicador_escolhido = None

        for indicador in indicadores_prioritarios:

            chave = indicador.lower()

            if chave in indicadores_disponiveis:

                indicador_escolhido = (
                    indicadores_disponiveis[chave]
                )

                break

        # Não utiliza custos como se fossem receitas.
        if indicador_escolhido is None:

            print(
                f"Nenhum indicador de receita válido "
                f"encontrado para {nome}."
            )

            print(
                "Indicadores disponíveis:",
                demonstrativos.index.tolist()
            )

            return pd.DataFrame(
                columns=["Date", "Revenue"]
            )

        # Extrai a receita trimestral.
        receita = demonstrativos.loc[
            indicador_escolhido
        ].T.reset_index()

        receita.columns = [
            "Date",
            "Revenue"
        ]

        receita = receita.dropna(
            subset=["Revenue"]
        )

        receita = receita.sort_values(
            "Date"
        ).reset_index(drop=True)

        print(f"\nRECEITA TRIMESTRAL - {nome}")
        print(
            f"Indicador utilizado: {indicador_escolhido}"
        )
        print(receita)

        return receita

    except Exception as erro:

        print(
            f"Erro ao coletar receita de {nome}: {erro}"
        )

        return pd.DataFrame(
            columns=["Date", "Revenue"]
        )


# ============================================================
# 8. EXPORTAÇÃO DAS RECEITAS
# ============================================================

receitas_empresas = {}

for nome, informacoes in dados_empresas.items():

    receita = coletar_receita(
        informacoes["empresa"],
        nome
    )

    receitas_empresas[nome] = receita

    arquivo = (
        NOMES_ARQUIVOS[nome] + "_revenue.csv"
    )

    exportar_dados(
        receita,
        DATA_RAW / arquivo
    )


# ============================================================
# 9. CÁLCULO DOS RETORNOS DIÁRIOS
# ============================================================

def calcular_retornos(dados, nome, ticker):

    if dados.empty:
        return pd.DataFrame()

    resultado = dados[
        ["Date", "Close"]
    ].copy()

    resultado["Company"] = nome
    resultado["Ticker"] = ticker

    # Variação percentual em relação ao pregão anterior.
    resultado["Daily_Return_Pct"] = (
        resultado["Close"].pct_change() * 100
    )

    # Remove a primeira observação, sem retorno calculável.
    resultado = resultado.dropna(
        subset=["Daily_Return_Pct"]
    )

    return resultado


# ============================================================
# 10. CONSOLIDAÇÃO DOS RETORNOS
# ============================================================

lista_retornos = []

for nome, informacoes in dados_empresas.items():

    retornos = calcular_retornos(
        informacoes["dados"],
        nome,
        informacoes["ticker"]
    )

    if not retornos.empty:
        lista_retornos.append(retornos)


if lista_retornos:

    stock_returns = pd.concat(
        lista_retornos,
        ignore_index=True
    )

    # Padroniza as datas.
    stock_returns["Date"] = pd.to_datetime(
        stock_returns["Date"],
        utc=True
    ).dt.tz_convert(None)

    stock_returns = stock_returns.sort_values(
        ["Company", "Date"]
    ).reset_index(drop=True)

    # Organiza as colunas.
    stock_returns = stock_returns[
        [
            "Date",
            "Company",
            "Ticker",
            "Close",
            "Daily_Return_Pct"
        ]
    ]

    exportar_dados(
        stock_returns,
        DATA_PROCESSED / "stock_returns.csv"
    )

    print("\nRETORNOS DIÁRIOS CALCULADOS!")
    print(stock_returns.head())

else:

    stock_returns = pd.DataFrame()

    print("\nNão foi possível calcular os retornos.")


# ============================================================
# 11. CONSOLIDAÇÃO DAS RECEITAS
# ============================================================

lista_receitas = []

for nome, receita in receitas_empresas.items():

    if not receita.empty:

        resultado = receita.copy()

        resultado["Company"] = nome

        resultado["Ticker"] = (
            dados_empresas[nome]["ticker"]
        )

        resultado["Frequency"] = "Quarterly"

        lista_receitas.append(resultado)


if lista_receitas:

    financial_summary = pd.concat(
        lista_receitas,
        ignore_index=True
    )

    financial_summary = financial_summary[
        [
            "Company",
            "Ticker",
            "Date",
            "Revenue",
            "Frequency"
        ]
    ]

    exportar_dados(
        financial_summary,
        DATA_PROCESSED / "financial_summary.csv"
    )

    print("\nRESUMO FINANCEIRO EXPORTADO!")
    print(financial_summary)

else:

    financial_summary = pd.DataFrame()

    print("\nNenhuma receita válida foi encontrada.")


# ============================================================
# 12. GERAÇÃO DOS GRÁFICOS HISTÓRICOS
# ============================================================

def gerar_grafico(dados, nome):

    if dados.empty:

        print(f"Gráfico não gerado para {nome}.")
        return

    plt.figure(figsize=(12, 5))

    plt.plot(
        dados["Date"],
        dados["Close"],
        linewidth=1
    )

    plt.title(
        f"Histórico das ações - {nome}"
    )

    plt.xlabel("Data")
    plt.ylabel("Preço de fechamento ajustado")

    plt.grid(True)
    plt.tight_layout()

    arquivo = (
        NOMES_ARQUIVOS[nome] + "_historico.png"
    )

    plt.savefig(
        IMAGES / arquivo,
        dpi=300,
        bbox_inches="tight"
    )

    plt.show()
    plt.close()

    print(f"Gráfico salvo: {IMAGES / arquivo}")


for nome, informacoes in dados_empresas.items():

    gerar_grafico(
        informacoes["dados"],
        nome
    )


# ============================================================
# 13. RESUMO DA COLETA
# ============================================================

print("\n" + "=" * 55)
print("RESUMO DA COLETA")
print("=" * 55)

for nome, informacoes in dados_empresas.items():

    quantidade = len(informacoes["dados"])

    quantidade_receita = len(
        receitas_empresas[nome]
    )

    print(
        f"{nome}: {quantidade:,} registros históricos"
    )

    print(
        f"Receitas trimestrais: {quantidade_receita}"
    )

print(
    f"\nTotal de retornos calculados: {len(stock_returns)}"
)


# ============================================================
# 14. ANÁLISE EXPLORATÓRIA DOS DADOS
# ============================================================

if not stock_returns.empty:

    print("\nANÁLISE EXPLORATÓRIA DOS RETORNOS")

    # Informações do DataFrame.
    print("\nESTRUTURA DOS DADOS")
    stock_returns.info()

    # Estatísticas gerais.
    print("\nESTATÍSTICAS DESCRITIVAS")

    print(
        stock_returns["Daily_Return_Pct"].describe()
    )

    # Valores ausentes.
    print("\nVALORES AUSENTES")

    print(stock_returns.isnull().sum())

    # Registros duplicados.
    print("\nREGISTROS DUPLICADOS")

    print(stock_returns.duplicated().sum())

    # Quantidade por empresa.
    print("\nREGISTROS POR EMPRESA")

    print(
        stock_returns.groupby("Company").size()
    )

    # Retorno médio por empresa.
    print("\nRETORNO MÉDIO DIÁRIO")

    print(
        stock_returns.groupby("Company")[
            "Daily_Return_Pct"
        ].mean()
    )


# ============================================================
# 15. INVESTIGAÇÃO DE RETORNOS EXTREMOS
# ============================================================

if not stock_returns.empty:

    print("\nINVESTIGAÇÃO DE RETORNOS EXTREMOS")

    # Limite de investigação: variação absoluta >= 10%.
    # Não significa que o registro seja um erro.

    limite_extremo = 10

    retornos_extremos = stock_returns[
        stock_returns["Daily_Return_Pct"].abs()
        >= limite_extremo
    ].copy()

    print("\nRETORNOS EXTREMOS IDENTIFICADOS")

    if retornos_extremos.empty:

        print("Nenhum retorno extremo encontrado.")

    else:

        print(
            retornos_extremos[
                [
                    "Date",
                    "Company",
                    "Ticker",
                    "Close",
                    "Daily_Return_Pct"
                ]
            ].to_string(index=False)
        )

    exportar_dados(
        retornos_extremos,
        DATA_PROCESSED / "extreme_returns.csv"
    )


# ============================================================
# 16. ESTATÍSTICAS INDIVIDUAIS POR EMPRESA
# ============================================================

if not stock_returns.empty:

    print("\nESTATÍSTICAS POR EMPRESA")

    estatisticas_empresa = (
        stock_returns
        .groupby("Company")["Daily_Return_Pct"]
        .agg(
            Observacoes="count",
            Retorno_Medio="mean",
            Mediana="median",
            Desvio_Padrao="std",
            Minimo="min",
            Maximo="max"
        )
        .reset_index()
    )

    print(
        estatisticas_empresa.to_string(index=False)
    )

    exportar_dados(
        estatisticas_empresa,
        DATA_PROCESSED / "company_statistics.csv"
    )


# ============================================================
# 17. IDENTIFICAÇÃO DO PERÍODO HISTÓRICO COMUM
# ============================================================

if not stock_returns.empty:

    print("\nPERÍODO HISTÓRICO COMUM")

    datas_por_empresa = {
        nome: set(
            dados["Date"].dt.normalize()
        )
        for nome, dados in stock_returns.groupby("Company")
    }

    # Interseção das datas disponíveis nas três empresas.
    datas_comuns = set.intersection(
        *datas_por_empresa.values()
    )

    if datas_comuns:

        inicio_comum = min(datas_comuns)
        fim_comum = max(datas_comuns)

        print(
            f"Data inicial: {inicio_comum.date()}"
        )

        print(
            f"Data final: {fim_comum.date()}"
        )

        print(
            f"Dias em comum: {len(datas_comuns)}"
        )

        common_period = stock_returns[
            stock_returns["Date"].dt.normalize().isin(
                datas_comuns
            )
        ].copy()

        exportar_dados(
            common_period,
            DATA_PROCESSED / "common_period_returns.csv"
        )

    else:

        print(
            "Não foram encontradas datas comuns."
        )


# ============================================================
# 18. RESUMO FINAL
# ============================================================

print("\n" + "=" * 55)
print("RESUMO FINAL DA ANÁLISE")
print("=" * 55)

if not stock_returns.empty:

    print(
        f"Total de observações: {len(stock_returns)}"
    )

    print(
        "Valores ausentes:",
        stock_returns.isnull().sum().sum()
    )

    print(
        "Registros duplicados:",
        stock_returns.duplicated().sum()
    )

    print(
        "Retornos extremos:",
        len(retornos_extremos)
    )

print("\nPROJETO EXECUTADO COM SUCESSO!")


# ============================================================
# ANÁLISE DE DESEMPENHO E RISCO
# ============================================================

print("\n===== ANÁLISE DE DESEMPENHO E RISCO =====")

# Carregar os retornos do período comum
common_period_returns = pd.read_csv(
    DATA_PROCESSED / "common_period_returns.csv"
)

common_period_returns["Date"] = pd.to_datetime(
    common_period_returns["Date"]
)

# Organizar os retornos em formato de tabela
retornos_pivot = common_period_returns.pivot(
    index="Date",
    columns="Company",
    values="Daily_Return_Pct"
)

# Calcular retorno acumulado
retorno_acumulado = (
    (1 + retornos_pivot / 100).prod() - 1
) * 100

# Calcular volatilidade anualizada
volatilidade = retornos_pivot.std() * (252 ** 0.5)

# Consolidar resultados
indicadores = pd.DataFrame({
    "Retorno_Acumulado_Pct": retorno_acumulado,
    "Volatilidade_Anualizada_Pct": volatilidade
})

# Exportar resultados
indicadores.to_csv(
    DATA_PROCESSED / "performance_risk.csv",
    encoding="utf-8-sig"
)

# Exibir resultados
print("\nIndicadores de desempenho:")
print(indicadores.round(2))

# ============================================================
# GRÁFICO DE RETORNO ACUMULADO
# ============================================================

retorno_diario = retornos_pivot / 100

indice_acumulado = (1 + retorno_diario).cumprod()

indice_acumulado = indice_acumulado * 100

plt.figure(figsize=(12, 6))

for empresa in indice_acumulado.columns:
    plt.plot(
        indice_acumulado.index,
        indice_acumulado[empresa],
        label=empresa
    )

plt.title("Desempenho acumulado das empresas")
plt.xlabel("Data")
plt.ylabel("Índice de desempenho (base 100)")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(
    IMAGES / "retorno_acumulado.png",
    dpi=300
)

plt.close()

print("\nAnálise de desempenho concluída.")
print("Resultados salvos em data/processed/")
print("Gráfico salvo em imagens/")
