import requests
import pandas as pd


# Série que você vinha usando
CODIGO_SERIE = 433

def buscar_ipca_periodo(data_inicial, data_final, codigo_serie=CODIGO_SERIE):
    url = (
        f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo_serie}/dados"
        f"?formato=json&dataInicial={data_inicial}&dataFinal={data_final}"
    )

    response = requests.get(url, timeout=30)
    response.raise_for_status()

    dados = response.json()

    if not dados:
        return pd.DataFrame(columns=["data", "valor"])

    df = pd.DataFrame(dados)
    df["data"] = pd.to_datetime(df["data"], format="%d/%m/%Y")
    df["valor"] = (
        df["valor"]
        .astype(str)
        .str.replace(",", ".", regex=False)
        .astype(float)
    )

    return df


def buscar_ipca_completo():
    # como a API hoje exige janela de até 10 anos,
    # dividimos em blocos
    periodos = [
        ("01/01/1994", "31/12/2003"),
        ("01/01/2004", "31/12/2013"),
        ("01/01/2014", "31/12/2023"),
        ("01/01/2024", "31/12/2026"),
    ]

    dfs = []

    for data_inicial, data_final in periodos:
        df = buscar_ipca_periodo(data_inicial, data_final)
        if not df.empty:
            dfs.append(df)

    if not dfs:
        raise ValueError("Não foi possível obter dados do IPCA da API.")

    df_final = pd.concat(dfs, ignore_index=True)
    df_final = df_final.drop_duplicates(subset=["data"]).sort_values("data").reset_index(drop=True)

    return df_final


if __name__ == "__main__":
    df = buscar_ipca_completo()
    print(df.head())
    print(df.tail())