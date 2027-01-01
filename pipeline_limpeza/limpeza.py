"""Limpeza e tratamento dos dados.

Ordem adotada (e por quê):
1. Remover cópias exatas por ID, antes da divisão, para que a
   mesma cópia não caia em treino e em teste.
2. Converter códigos inválidos em ausente. É uma regra de domínio,
   não um parâmetro aprendido dos dados, por isso pode ser aplicada
   antes da divisão.
3. Dividir treino/teste (feito em DivisorDados).
4. Aprender os parâmetros de imputação SOMENTE no treino e
   aplicá-los aos dois conjuntos.

Colunas com imputação:
- BMI, MentHlth, PhysHlth: mediana do treino (robusta aos extremos).
- HighBP: moda do treino (0).
- Age: moda do treino (9).
"""

import logging

import pandas as pd

from .validador import BMI_MAX_VALIDO, BMI_MIN_VALIDO

COLUNAS_MEDIANA = ["BMI", "MentHlth", "PhysHlth"]
COLUNAS_MODA = ["HighBP", "Age"]

# Colunas que, após a imputação, voltam a ser inteiras.
COLUNAS_INTEIRAS = [
    "HighBP", "HighChol", "CholCheck", "Smoker", "Stroke", "Diabetes",
    "PhysActivity", "Fruits", "Veggies", "HvyAlcoholConsump",
    "AnyHealthcare", "NoDocbcCost", "GenHlth", "MentHlth", "PhysHlth",
    "DiffWalk", "Sex", "Age", "Education", "Income",
]


class LimpadorDados:
    """Aplica as regras de limpeza decididas na Fase 1.

    Parameters
    ----------
    coluna_id : str
        Nome da coluna de identificador didático.
    logger : logging.Logger, optional
        Logger usado para registrar cada alteração.
    """

    def __init__(self, coluna_id="id_registro_didatico", logger=None):
        self.coluna_id = coluna_id
        self.logger = logger or logging.getLogger(__name__)
        self.parametros = {}

    def remover_duplicatas_exatas(self, df):
        """Remove cópias exatas pelo ID, mantendo a primeira.

        Respostas iguais com IDs diferentes são mantidas: podem ser
        participantes diferentes.
        """
        antes = len(df)
        limpo = df.drop_duplicates(
            subset=[self.coluna_id], keep="first"
        ).reset_index(drop=True)
        removidos = antes - len(limpo)
        self.logger.info(
            "Duplicatas exatas removidas: %d (%d -> %d linhas)",
            removidos, antes, len(limpo),
        )
        return limpo

    def converter_invalidos_para_ausente(self, df):
        """Converte códigos inválidos em NaN, sem apagar a linha.

        - HighBP == 9 -> NaN
        - Age == 99 -> NaN
        - BMI < 12 ou BMI > 98 -> NaN (inclui -5 e 99 a 160)
        BMI entre 61 e 98 é mantido: é extremo, não é erro de código.
        """
        df = df.copy()
        contagem = {}

        for coluna, valor in [("HighBP", 9), ("Age", 99)]:
            n = int((df[coluna] == valor).sum())
            if n:
                df.loc[df[coluna] == valor, coluna] = pd.NA
                contagem[coluna] = n

        fora_bmi = (df["BMI"] < BMI_MIN_VALIDO) | (df["BMI"] > BMI_MAX_VALIDO)
        contagem["BMI"] = int(fora_bmi.sum())
        df.loc[fora_bmi, "BMI"] = pd.NA

        self.logger.info(
            "Códigos inválidos convertidos para ausente: %s", contagem
        )
        return df

    def ajustar_parametros(self, treino):
        """Calcula medianas e modas SOMENTE no treino.

        Parameters
        ----------
        treino : pandas.DataFrame
            Conjunto de treino, já sem duplicatas e com inválidos
            convertidos para ausente.
        """
        self.parametros = {}
        for coluna in COLUNAS_MEDIANA:
            self.parametros[coluna] = float(treino[coluna].median())
        for coluna in COLUNAS_MODA:
            self.parametros[coluna] = float(treino[coluna].mode().iloc[0])
        self.logger.info(
            "Parâmetros de imputação aprendidos no treino: %s",
            self.parametros,
        )
        return self.parametros

    def aplicar_imputacao(self, df):
        """Preenche ausentes com os parâmetros aprendidos no treino."""
        if not self.parametros:
            raise ValueError(
                "Ajuste os parâmetros no treino antes de imputar. "
                "Chame ajustar_parametros(treino) primeiro."
            )
        df = df.copy()
        for coluna, valor in self.parametros.items():
            n = int(df[coluna].isna().sum())
            if n:
                df[coluna] = df[coluna].fillna(valor)
                self.logger.info(
                    "Imputação em %s: %d valores preenchidos com %s",
                    coluna, n, valor,
                )
        return df

    def criar_coluna_derivada(self, df):
        """Cria soma_dias_saude_ruim = MentHlth + PhysHlth.

        É apenas a soma dos dias relatados, de 0 a 60. Dias de saúde
        física e mental podem coincidir, por isso a soma NÃO
        representa dias únicos e NÃO deve ser interpretada como
        diagnóstico clínico.
        """
        df = df.copy()
        df["soma_dias_saude_ruim"] = (
            df["MentHlth"] + df["PhysHlth"]
        )
        self.logger.info(
            "Coluna derivada criada: soma_dias_saude_ruim "
            "(0 a 60, soma de dias relatados, não dias únicos)"
        )
        return df

    def padronizar_tipos(self, df):
        """Converte colunas categóricas/binárias para inteiro.

        Falhas de conversão são registradas como aviso e a coluna é
        mantida como estava, para não perder informação em silêncio.
        """
        df = df.copy()
        for coluna in COLUNAS_INTEIRAS:
            if coluna not in df.columns:
                continue
            try:
                df[coluna] = df[coluna].astype("Int64")
            except (ValueError, TypeError) as erro:
                self.logger.warning(
                    "Conversão de %s para inteiro falhou: %s. "
                    "Coluna mantida como %s.",
                    coluna, erro, df[coluna].dtype,
                )
        df["soma_dias_saude_ruim"] = df["soma_dias_saude_ruim"].astype("Int64")
        df["HeartDiseaseorAttack"] = df["HeartDiseaseorAttack"].astype("int64")
        df["BMI"] = df["BMI"].astype("float64")
        return df
