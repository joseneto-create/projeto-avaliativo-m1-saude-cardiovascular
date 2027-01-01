"""Classe coordenadora da pipeline de limpeza.

Ordem de execução:
1. Leitura e inspeção da base bruta.
2. Validação (ausentes, duplicados, códigos, extremos).
3. Remoção de cópias exatas por ID.
4. Conversão de códigos inválidos em ausente.
5. Divisão treino/teste (80/20, estratificada, semente 42).
6. Aprendizado dos parâmetros de imputação SOMENTE no treino.
7. Imputação, coluna derivada e padronização de tipos nos dois
   conjuntos, com as mesmas regras.
8. Exportação e conferência dos arquivos finais.
"""

import logging
from pathlib import Path

from .divisao import DivisorDados
from .exportador import ExportadorDados
from .leitor import LeitorDados
from .limpeza import LimpadorDados
from .validador import ValidadorDados


def configurar_log(caminho_log):
    """Configura o log em arquivo e no console."""
    caminho_log = Path(caminho_log)
    caminho_log.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(caminho_log, encoding="utf-8"),
            logging.StreamHandler(),
        ],
        force=True,
    )
    return logging.getLogger("pipeline_limpeza")


class PipelineLimpeza:
    """Coordena leitura, validação, limpeza, divisão e exportação.

    Parameters
    ----------
    caminho_entrada : str ou Path
        CSV bruto de entrada.
    caminho_treino : str ou Path
        CSV de treino limpo a gerar.
    caminho_teste : str ou Path
        CSV de teste limpo a gerar.
    caminho_log : str ou Path
        Arquivo de log da execução.
    """

    def __init__(self, caminho_entrada, caminho_treino, caminho_teste,
                 caminho_log):
        self.caminho_entrada = Path(caminho_entrada)
        self.caminho_treino = Path(caminho_treino)
        self.caminho_teste = Path(caminho_teste)
        self.logger = configurar_log(caminho_log)

        self.leitor = LeitorDados(self.caminho_entrada, self.logger)
        self.validador = ValidadorDados(logger=self.logger)
        self.limpador = LimpadorDados(logger=self.logger)
        self.divisor = DivisorDados(logger=self.logger)
        self.exportador = ExportadorDados(self.logger)

    def executar(self):
        """Executa a pipeline completa e devolve o resumo.

        Returns
        -------
        dict
            Quantidades antes/depois, parâmetros aprendidos no
            treino e caminhos dos arquivos gerados.
        """
        self.logger.info("=== Início da pipeline de limpeza ===")
        self.logger.info("Entrada: %s", self.caminho_entrada)

        # 1 e 2. Leitura, inspeção e validação da base bruta.
        df = self.leitor.ler()
        self.leitor.inspecionar(df)
        relatorio = self.validador.validar(df)
        linhas_brutas = len(df)

        # 3. Remover cópias exatas, antes da divisão.
        df = self.limpador.remover_duplicatas_exatas(df)
        linhas_sem_duplicatas = len(df)

        # 4. Códigos inválidos viram ausente (regra de domínio).
        df = self.limpador.converter_invalidos_para_ausente(df)

        # 5. Divisão, antes de aprender qualquer parâmetro.
        treino, teste = self.divisor.dividir(df)

        # 6. Parâmetros de imputação, somente no treino.
        self.limpador.ajustar_parametros(treino)

        # 7. Mesmas regras nos dois conjuntos.
        treino = self.limpador.aplicar_imputacao(treino)
        teste = self.limpador.aplicar_imputacao(teste)
        treino = self.limpador.criar_coluna_derivada(treino)
        teste = self.limpador.criar_coluna_derivada(teste)
        treino = self.limpador.padronizar_tipos(treino)
        teste = self.limpador.padronizar_tipos(teste)

        # Verificação final: não pode restar ausente nem inválido.
        for nome, conjunto in [("treino", treino), ("teste", teste)]:
            ausentes = int(conjunto.isna().sum().sum())
            self.logger.info(
                "Verificação final de %s: %d ausentes, %d linhas",
                nome, ausentes, len(conjunto),
            )
            if ausentes:
                raise ValueError(
                    f"Conjunto {nome} ainda tem {ausentes} ausentes."
                )

        # 8. Exportação e conferência.
        self.exportador.exportar(treino, self.caminho_treino)
        self.exportador.exportar(teste, self.caminho_teste)
        self.exportador.conferir(self.caminho_treino, len(treino))
        self.exportador.conferir(self.caminho_teste, len(teste))

        resumo = {
            "linhas_brutas": linhas_brutas,
            "linhas_sem_duplicatas": linhas_sem_duplicatas,
            "duplicatas_removidas": linhas_brutas - linhas_sem_duplicatas,
            "linhas_treino": len(treino),
            "linhas_teste": len(teste),
            "parametros_imputacao": self.limpador.parametros,
            "relatorio_validacao": relatorio,
            "treino": str(self.caminho_treino),
            "teste": str(self.caminho_teste),
        }
        self.logger.info("=== Fim da pipeline de limpeza ===")
        self.logger.info("Resumo: %s", resumo)
        return resumo
