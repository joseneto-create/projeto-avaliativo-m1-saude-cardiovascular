"""Leitura e inspeção inicial da base bruta."""

import logging

import pandas as pd


class LeitorDados:
    """Lê o CSV bruto e resume sua estrutura.

    Parameters
    ----------
    caminho : str ou Path
        Caminho do arquivo CSV bruto.
    logger : logging.Logger, optional
        Logger usado para registrar a leitura.
    """

    def __init__(self, caminho, logger=None):
        self.caminho = caminho
        self.logger = logger or logging.getLogger(__name__)

    def ler(self):
        """Lê o CSV e retorna um DataFrame.

        Returns
        -------
        pandas.DataFrame
            Dados brutos, sem nenhuma alteração.
        """
        self.logger.info("Lendo arquivo bruto: %s", self.caminho)
        df = pd.read_csv(self.caminho)
        self.logger.info(
            "Leitura concluída: %d linhas x %d colunas", df.shape[0], df.shape[1]
        )
        return df

    def inspecionar(self, df):
        """Resume estrutura, tipos e uma amostra dos dados.

        Parameters
        ----------
        df : pandas.DataFrame
            Dados a inspecionar.

        Returns
        -------
        dict
            Dicionário com shape, colunas, tipos e amostra.
        """
        resumo = {
            "linhas": int(df.shape[0]),
            "colunas": int(df.shape[1]),
            "nomes_colunas": list(df.columns),
            "tipos": {col: str(tipo) for col, tipo in df.dtypes.items()},
            "amostra": df.head(5).to_dict(orient="records"),
        }
        self.logger.info(
            "Inspeção: %d linhas x %d colunas; colunas=%s",
            resumo["linhas"],
            resumo["colunas"],
            resumo["nomes_colunas"],
        )
        return resumo
