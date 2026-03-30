import os

from processamento.processamento import gerar_relatorios
from processamento.calculo_ipca import estimar_valores_passados


def main():
    print("=" * 70)
    print("INICIANDO PIPELINE - CESTA BÁSICA")
    print("=" * 70)

    # caminho do JSON (fixo no seu projeto)
    caminho_json = caminho_json = r"C:\Users\rafae\OneDrive\Documentos\cesta_basica\produtos_giassi.json"

    caminho_json = os.path.abspath(caminho_json)

    print(f"\nLendo produtos de: {caminho_json}")

    if not os.path.exists(caminho_json):
        print("ERRO: arquivo produtos_giassi.json não encontrado!")
        return

    # =========================
    # 1. PROCESSAR CESTAS
    # =========================
    resultados = gerar_relatorios(caminho_json)

    total_min = resultados["total_min"]
    total_max = resultados["total_max"]
    total_min_bonus = resultados["total_min_bonus"]
    total_max_bonus = resultados["total_max_bonus"]

    # =========================
    # 2. CALCULAR IPCA
    # =========================
    print("\n" + "=" * 70)
    print("CÁLCULO DO IPCA (VALORES HISTÓRICOS)")
    print("=" * 70)

    print("\nCesta mínima ao longo dos anos:")
    print(estimar_valores_passados(total_min).tail(10))

    print("\nCesta máxima ao longo dos anos:")
    print(estimar_valores_passados(total_max).tail(10))

    print("\nCesta mínima + bônus ao longo dos anos:")
    print(estimar_valores_passados(total_min_bonus).tail(10))

    print("\nCesta máxima + bônus ao longo dos anos:")
    print(estimar_valores_passados(total_max_bonus).tail(10))

    print("\n" + "=" * 70)
    print("PIPELINE FINALIZADO COM SUCESSO")
    print("=" * 70)


if __name__ == "__main__":
    main()