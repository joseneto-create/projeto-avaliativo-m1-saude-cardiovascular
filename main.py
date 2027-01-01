"""Ponto de entrada da pipeline de limpeza.

Execução:
    python main.py

Saídas:
    dados/processados/treino_limpo.csv
    dados/processados/teste_limpo.csv
    logs/pipeline.log
"""

from pathlib import Path

from pipeline_limpeza import PipelineLimpeza

BASE = Path(__file__).resolve().parent


def main():
    """Executa a pipeline com os caminhos padrão do projeto."""
    pipeline = PipelineLimpeza(
        caminho_entrada=BASE
        / "dados/brutos/heart_disease_health_indicators_BRFSS2015.csv",
        caminho_treino=BASE / "dados/processados/treino_limpo.csv",
        caminho_teste=BASE / "dados/processados/teste_limpo.csv",
        caminho_log=BASE / "logs/pipeline.log",
    )
    resumo = pipeline.executar()
    print("\nPipeline concluída.")
    print(f"Bruto: {resumo['linhas_brutas']} linhas")
    print(
        f"Sem duplicatas: {resumo['linhas_sem_duplicatas']} linhas "
        f"({resumo['duplicatas_removidas']} cópias removidas)"
    )
    print(f"Treino: {resumo['linhas_treino']} linhas")
    print(f"Teste: {resumo['linhas_teste']} linhas")
    print(f"Parâmetros (só do treino): {resumo['parametros_imputacao']}")


if __name__ == "__main__":
    main()
