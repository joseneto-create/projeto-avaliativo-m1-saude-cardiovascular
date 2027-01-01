"""Divisão em treino e teste."""

import logging

from sklearn.model_selection import train_test_split


class DivisorDados:
    """Divide os dados em treino (80%) e teste (20%).

    A divisão é estratificada pela variável alvo, para preservar a
    proporção de 0 e 1 nos dois conjuntos, e usa semente fixa para
    ser reproduzível. Ela acontece ANTES de aprender qualquer
    parâmetro de imputação, para não vazar informação do teste.

    Parameters
    ----------
    alvo : str
        Nome da variável alvo.
    test_size : float
        Proporção destinada ao teste.
    random_state : int
        Semente fixa.
    logger : logging.Logger, optional
        Logger usado para registrar a divisão.
    """

    def __init__(self, alvo="HeartDiseaseorAttack", test_size=0.2,
                 random_state=42, logger=None):
        self.alvo = alvo
        self.test_size = test_size
        self.random_state = random_state
        self.logger = logger or logging.getLogger(__name__)

    def dividir(self, df):
        """Divide o DataFrame e retorna (treino, teste)."""
        treino, teste = train_test_split(
            df,
            test_size=self.test_size,
            random_state=self.random_state,
            stratify=df[self.alvo],
        )
        treino = treino.reset_index(drop=True)
        teste = teste.reset_index(drop=True)
        self.logger.info(
            "Divisão %d/%d com semente %d e estratificação por %s: "
            "treino=%d, teste=%d",
            int((1 - self.test_size) * 100),
            int(self.test_size * 100),
            self.random_state,
            self.alvo,
            len(treino),
            len(teste),
        )
        for nome, conjunto in [("treino", treino), ("teste", teste)]:
            proporcao = (
                conjunto[self.alvo].value_counts(normalize=True).to_dict()
            )
            self.logger.info(
                "Proporção do alvo em %s: %s", nome, proporcao
            )
        return treino, teste
