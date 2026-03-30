import json
import pandas as pd
import os


CATEGORIAS_OBRIGATORIAS = ["arroz", "feijao", "oleo", "acucar", "cafe"]
CATEGORIAS_BONUS = ["macarrao", "farinha", "sal"]

REQUISITOS_CESTA = {
    "arroz": {"quantidade": 5, "unidade": "kg"},
    "feijao": {"quantidade": 2, "unidade": "kg"},
    "oleo": {"quantidade": 900, "unidade": "ml"},
    "acucar": {"quantidade": 1, "unidade": "kg"},
    "cafe": {"quantidade": 500, "unidade": "g"},
    "macarrao": {"quantidade": 1, "unidade": "kg"},
    "farinha": {"quantidade": 500, "unidade": "g"},
    "sal": {"quantidade": 1, "unidade": "kg"},
}


def normalizar_categoria(texto):
    if not texto:
        return "outros"

    t = str(texto).lower()

    if "arroz" in t:
        return "arroz"
    if "feijão" in t or "feijao" in t:
        return "feijao"
    if "óleo" in t or "oleo" in t:
        return "oleo"
    if "açúcar" in t or "acucar" in t:
        return "acucar"
    if "café" in t or "cafe" in t:
        return "cafe"
    if "macarrão" in t or "macarrao" in t:
        return "macarrao"
    if "farinha" in t:
        return "farinha"
    if "sal" in t:
        return "sal"

    return "outros"


def carregar_produtos_json(caminho_json):
    with open(caminho_json, "r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    df = pd.DataFrame(dados)

    if df.empty:
        raise ValueError("O arquivo JSON está vazio.")

    if "categoria" not in df.columns:
        raise ValueError("O JSON não possui a coluna 'categoria'.")

    if "preco" not in df.columns:
        raise ValueError("O JSON não possui a coluna 'preco'.")

    df["categoria"] = df["categoria"].apply(normalizar_categoria)
    df["preco"] = pd.to_numeric(df["preco"], errors="coerce")
    df = df.dropna(subset=["preco"]).copy()

    if df.empty:
        raise ValueError("Nenhum produto com preço válido foi encontrado no JSON.")

    return df


def converter_embalagem_para_base(embalagem):
    if not embalagem:
        return None, None

    partes = str(embalagem).lower().split()

    if len(partes) != 2:
        return None, None

    try:
        valor = float(partes[0].replace(",", "."))
    except ValueError:
        return None, None

    unidade = partes[1]

    if unidade == "kg":
        return valor * 1000, "g"
    if unidade == "g":
        return valor, "g"
    if unidade == "l":
        return valor * 1000, "ml"
    if unidade == "ml":
        return valor, "ml"

    return None, None


def montar_cesta(df, categorias, tipo="menor"):
    itens_escolhidos = []

    for categoria in categorias:
        df_cat = df[df["categoria"] == categoria].copy()

        if df_cat.empty:
            print(f"Aviso: não há produto da categoria '{categoria}' com preço válido.")
            continue

        requisito = REQUISITOS_CESTA.get(categoria)
        if not requisito:
            continue

        alvo_qtd = requisito["quantidade"]
        alvo_unidade = requisito["unidade"]

        opcoes = []

        for _, row in df_cat.iterrows():
            valor_base, unidade_base = converter_embalagem_para_base(row.get("embalagem"))

            if valor_base is None or unidade_base is None:
                continue

            if alvo_unidade == "kg":
                alvo_base = alvo_qtd * 1000
                alvo_base_unidade = "g"
            elif alvo_unidade == "g":
                alvo_base = alvo_qtd
                alvo_base_unidade = "g"
            elif alvo_unidade == "l":
                alvo_base = alvo_qtd * 1000
                alvo_base_unidade = "ml"
            else:
                alvo_base = alvo_qtd
                alvo_base_unidade = "ml"

            if unidade_base != alvo_base_unidade:
                continue

            unidades_necessarias = -(-alvo_base // valor_base)
            custo_total_item = float(row["preco"]) * unidades_necessarias

            opcoes.append({
                "categoria": row.get("categoria"),
                "nome": row.get("nome"),
                "referencia": row.get("referencia"),
                "embalagem": row.get("embalagem"),
                "preco_unitario": float(row.get("preco")),
                "unidades_necessarias": int(unidades_necessarias),
                "preco_total_item": float(custo_total_item),
                "url": row.get("url")
            })

        if not opcoes:
            print(f"Aviso: não foi possível calcular a categoria '{categoria}' por falta de embalagem válida.")
            continue

        df_opcoes = pd.DataFrame(opcoes)

        if tipo == "menor":
            item = df_opcoes.loc[df_opcoes["preco_total_item"].idxmin()]
        else:
            item = df_opcoes.loc[df_opcoes["preco_total_item"].idxmax()]

        itens_escolhidos.append(item.to_dict())

    df_cesta = pd.DataFrame(itens_escolhidos)

    if df_cesta.empty:
        return df_cesta, 0.0

    total = df_cesta["preco_total_item"].sum()
    return df_cesta, float(total)


def exibir_resultado(nome_cesta, df_cesta, total):
    print(f"\n{'=' * 70}")
    print(nome_cesta)
    print(f"{'=' * 70}")

    if df_cesta.empty:
        print("Nenhum item encontrado.")
        return

    colunas = [
        "categoria",
        "nome",
        "embalagem",
        "preco_unitario",
        "unidades_necessarias",
        "preco_total_item"
    ]

    print(df_cesta[colunas].to_string(index=False))
    print(f"\nTotal: R$ {total:.2f}")


def gerar_relatorios(caminho_json):
    df = carregar_produtos_json(caminho_json)

    cesta_min, total_min = montar_cesta(df, CATEGORIAS_OBRIGATORIAS, tipo="menor")
    cesta_max, total_max = montar_cesta(df, CATEGORIAS_OBRIGATORIAS, tipo="maior")

    categorias_com_bonus = CATEGORIAS_OBRIGATORIAS + CATEGORIAS_BONUS

    cesta_min_bonus, total_min_bonus = montar_cesta(df, categorias_com_bonus, tipo="menor")
    cesta_max_bonus, total_max_bonus = montar_cesta(df, categorias_com_bonus, tipo="maior")

    exibir_resultado("CESTA BÁSICA DE MENOR VALOR", cesta_min, total_min)
    exibir_resultado("CESTA BÁSICA DE MAIOR VALOR", cesta_max, total_max)
    exibir_resultado("CESTA + COMPLEMENTO DE MENOR VALOR", cesta_min_bonus, total_min_bonus)
    exibir_resultado("CESTA + COMPLEMENTO DE MAIOR VALOR", cesta_max_bonus, total_max_bonus)

    return {
        "cesta_min": cesta_min,
        "total_min": total_min,
        "cesta_max": cesta_max,
        "total_max": total_max,
        "cesta_min_bonus": cesta_min_bonus,
        "total_min_bonus": total_min_bonus,
        "cesta_max_bonus": cesta_max_bonus,
        "total_max_bonus": total_max_bonus
    }


if __name__ == "__main__":
    caminho = r"C:\Users\rafae\OneDrive\Documentos\cesta_basica\produtos_giassi.json"
    gerar_relatorios(caminho)