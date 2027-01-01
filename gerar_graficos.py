"""Gera os gráficos da Fase 1 a partir da base bruta.

Execução:
    python gerar_graficos.py

Saídas (em saidas/graficos/):
    alvo_heart_disease.png
    distribuicao_bmi.png
    categorias_age.png

Os gráficos usam a base bruta, antes da limpeza, para documentar
o que foi observado na inspeção.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

BASE = Path(__file__).resolve().parent


def main():
    """Lê a base bruta e salva os três gráficos de inspeção."""
    caminho = (
        BASE / "dados/brutos/heart_disease_health_indicators_BRFSS2015.csv"
    )
    saida = BASE / "saidas/graficos"
    saida.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(caminho)
    sns.set_theme(style="whitegrid")

    plt.figure(figsize=(7, 5))
    sns.countplot(x="HeartDiseaseorAttack", data=df)
    plt.title(
        "Distribuição de HeartDiseaseorAttack\n"
        "0 = sem relato | 1 = com relato"
    )
    plt.xlabel("HeartDiseaseorAttack")
    plt.ylabel("Quantidade")
    plt.tight_layout()
    plt.savefig(saida / "alvo_heart_disease.png", dpi=150)
    plt.close()

    plt.figure(figsize=(9, 5))
    sns.histplot(df["BMI"].dropna(), bins=60)
    plt.title("Distribuição de BMI")
    plt.xlabel("BMI")
    plt.ylabel("Quantidade")
    plt.tight_layout()
    plt.savefig(saida / "distribuicao_bmi.png", dpi=150)
    plt.close()

    plt.figure(figsize=(10, 5))
    ordem = sorted(df["Age"].dropna().unique())
    sns.countplot(x="Age", data=df, order=ordem)
    plt.title("Distribuição das categorias de Age")
    plt.xlabel("Age (categoria)")
    plt.ylabel("Quantidade")
    plt.tight_layout()
    plt.savefig(saida / "categorias_age.png", dpi=150)
    plt.close()

    print(f"Gráficos salvos em {saida}")


if __name__ == "__main__":
    main()
