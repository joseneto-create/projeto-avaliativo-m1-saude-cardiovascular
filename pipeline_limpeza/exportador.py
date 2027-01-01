"""Exportação dos conjuntos limpos."""

import logging
from pathlib import Path

import pandas as pd


class ExportadorDados:
    """Exporta um DataFrame para CSV e confere o arquivo gerado.

    Parameters
    ----------
    logger : logging.Logger, optional
        Logger usado para registrar a exportação.
    """

    def __init__(self, logger=None):
        self.logger = logger or logging.getLogger(__name__)

    def exportar(self, df, caminho):
        """Salva o DataFrame em CSV, sem o índice.

        Parameters
        ----------
        df : pandas.DataFrame
            Dados limpos a exportar.
        caminho : str ou Path
            Caminho de destino do CSV.

        Returns
        -------
        Path
            Caminho do arquivo gerado.
        """
        caminho = Path(caminho)
        caminho.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(caminho, index=False)
        self.logger.info(
            "Exportado: %s (%d linhas x %d colunas)",
            caminho, df.shape[0], df.shape[1],
        )
        return caminho

    def conferir(self, caminho, linhas_esperadas=None):
        """Relê o CSV exportado e confere linhas e colunas."""
        df = pd.read_csv(caminho)
        self.logger.info(
            "Conferência de %s: %d linhas x %d colunas",
            caminho, df.shape[0], df.shape[1],
        )
        if linhas_esperadas is not None and len(df) != linhas_esperadas:
            raise ValueError(
                f"{caminho}: esperado {linhas_esperadas} linhas, "
                f"encontrado {len(df)}"
            )
        return df
