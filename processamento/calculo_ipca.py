import pandas as pd
from API.api_ipca import buscar_ipca_completo


def calcular_ipca_anual():
    df = buscar_ipca_completo().copy()

    # valor mensal do IPCA vem em %
    # ex.: 0,45 => fator 1,0045
    df["fator_mensal"] = 1 + (df["valor"] / 100)

    df["ano"] = df["data"].dt.year

    # acumulado anual = produto dos fatores mensais - 1
    ipca_anual = (
        df.groupby("ano")["fator_mensal"]
        .prod()
        .reset_index()
    )

    ipca_anual["ipca_acumulado_ano"] = (ipca_anual["fator_mensal"] - 1) * 100

    return ipca_anual[["ano", "fator_mensal", "ipca_acumulado_ano"]]


def estimar_valores_passados(valor_atual, ano_base=None):
    ipca_anual = calcular_ipca_anual().copy()

    if ano_base is None:
        ano_base = int(ipca_anual["ano"].max())

    if ano_base not in ipca_anual["ano"].values:
        raise ValueError(f"O ano base {ano_base} não foi encontrado nos dados do IPCA.")

    fatores = dict(zip(ipca_anual["ano"], ipca_anual["fator_mensal"]))

    anos = sorted(fatores.keys())

    resultados = []

    for ano in anos:
        if ano > ano_base:
            continue

        fator_entre_ano_e_base = 1.0

        # para deflacionar do ano_base até um ano anterior,
        # multiplicamos os fatores dos anos posteriores ao ano desejado
        for a in range(ano + 1, ano_base + 1):
            if a in fatores:
                fator_entre_ano_e_base *= fatores[a]

        valor_estimado = valor_atual / fator_entre_ano_e_base

        resultados.append({
            "ano": ano,
            "valor_estimado": round(valor_estimado, 2)
        })

    return pd.DataFrame(resultados)


if __name__ == "__main__":
    ipca_anual = calcular_ipca_anual()
    print(ipca_anual.tail())

    exemplo = estimar_valores_passados(100.0)
    print(exemplo.tail())