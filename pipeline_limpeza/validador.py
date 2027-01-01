"""Validação da qualidade dos dados brutos.

Os domínios abaixo seguem o dicionário da base BRFSS 2015 e as
anotações que acompanham o material da disciplina. Um valor fora
desses domínios não é, por si só, um diagnóstico clínico: é um
código inválido ou um valor implausível que precisa de decisão
documentada antes de qualquer análise.
"""

import logging

import pandas as pd

# Domínios documentados por coluna.
DOMINIOS = {
    "HeartDiseaseorAttack": {0, 1},
    "HighBP": {0, 1},
    "HighChol": {0, 1},
    "CholCheck": {0, 1},
    "Smoker": {0, 1},
    "Stroke": {0, 1},
    "Diabetes": {0, 1, 2},
    "PhysActivity": {0, 1},
    "Fruits": {0, 1},
    "Veggies": {0, 1},
    "HvyAlcoholConsump": {0, 1},
    "AnyHealthcare": {0, 1},
    "NoDocbcCost": {0, 1},
    "GenHlth": {1, 2, 3, 4, 5},
    "MentHlth": set(range(0, 31)),
    "PhysHlth": set(range(0, 31)),
    "DiffWalk": {0, 1},
    "Sex": {0, 1},
    "Age": set(range(1, 14)),
    "Education": set(range(1, 7)),
    "Income": set(range(1, 9)),
}

# BMI: valores documentados como plausíveis na base. Valores fora
# desse intervalo são tratados como inválidos, não como extremos.
BMI_MIN_VALIDO = 12
BMI_MAX_VALIDO = 98


class ValidadorDados:
    """Verifica ausentes, duplicados, códigos inválidos e extremos.

    Parameters
    ----------
    coluna_id : str
        Nome da coluna de identificador didático.
    alvo : str
        Nome da variável alvo.
    logger : logging.Logger, optional
        Logger usado para registrar os achados.
    """

    def __init__(self, coluna_id="id_registro_didatico",
                 alvo="HeartDiseaseorAttack", logger=None):
        self.coluna_id = coluna_id
        self.alvo = alvo
        self.logger = logger or logging.getLogger(__name__)

    def verificar_ausentes(self, df):
        """Conta valores ausentes por coluna."""
        ausentes = df.isna().sum()
        resultado = {
            col: int(n) for col, n in ausentes.items() if n > 0
        }
        self.logger.info("Ausentes por coluna: %s", resultado)
        return resultado

    def verificar_duplicados(self, df):
        """Conta duplicados exatos e por identificador.

        Distingue três casos: (a) linha inteira repetida, (b) mesmo
        ID repetido e (c) mesmo conteúdo com ID diferente. Só (a) e
        (b) indicam cópia; (c) pode ser outro participante.
        """
        linhas_duplicadas = int(df.duplicated().sum())
        ids_duplicados = int(df[self.coluna_id].duplicated().sum())
        colunas_sem_id = [
            c for c in df.columns if c != self.coluna_id
        ]
        conteudo_duplicado = int(
            df.duplicated(subset=colunas_sem_id).sum()
        )
        resultado = {
            "linhas_totalmente_duplicadas": linhas_duplicadas,
            "ids_duplicados": ids_duplicados,
            "ids_unicos": int(df[self.coluna_id].nunique()),
            "conteudo_duplicado_ignorando_id": conteudo_duplicado,
        }
        self.logger.info("Duplicados: %s", resultado)
        return resultado

    def verificar_codigos(self, df):
        """Conta valores fora dos domínios documentados."""
        invalidos = {}
        for coluna, dominio in DOMINIOS.items():
            if coluna not in df.columns:
                continue
            fora = df[~df[coluna].isin(dominio) & df[coluna].notna()]
            if len(fora):
                invalidos[coluna] = {
                    "quantidade": int(len(fora)),
                    "valores": sorted(fora[coluna].unique().tolist()),
                }
        # BMI não está em DOMINIOS porque é contínuo.
        if "BMI" in df.columns:
            fora_bmi = df[
                (df["BMI"] < BMI_MIN_VALIDO)
                | (df["BMI"] > BMI_MAX_VALIDO)
            ]
            if len(fora_bmi):
                invalidos["BMI"] = {
                    "quantidade": int(len(fora_bmi)),
                    "valores": sorted(fora_bmi["BMI"].unique().tolist()),
                }
        self.logger.warning("Códigos fora do domínio: %s", invalidos)
        return invalidos

    def verificar_extremos(self, df):
        """Resume valores extremos de BMI sem decidir por si só.

        BMI entre 61 e 98 é extremo, mas está dentro do intervalo
        documentado; por isso é apenas registrado, não corrigido.
        """
        bmi = df["BMI"].dropna()
        resultado = {
            "bmi_min": float(bmi.min()),
            "bmi_max": float(bmi.max()),
            "bmi_mediana": float(bmi.median()),
            "bmi_p95": float(bmi.quantile(0.95)),
            "bmi_p99": float(bmi.quantile(0.99)),
            "bmi_maior_que_60_ate_98": int(
                ((bmi > 60) & (bmi <= BMI_MAX_VALIDO)).sum()
            ),
        }
        self.logger.info("Extremos de BMI: %s", resultado)
        return resultado

    def validar(self, df):
        """Executa todas as verificações e devolve o relatório."""
        relatorio = {
            "ausentes": self.verificar_ausentes(df),
            "duplicados": self.verificar_duplicados(df),
            "codigos_invalidos": self.verificar_codigos(df),
            "extremos": self.verificar_extremos(df),
            "alvo": {
                "contagem": {
                    str(k): int(v)
                    for k, v in df[self.alvo].value_counts().items()
                },
                "proporcao": {
                    str(k): round(float(v), 4)
                    for k, v in df[self.alvo]
                    .value_counts(normalize=True)
                    .items()
                },
            },
        }
        return relatorio
