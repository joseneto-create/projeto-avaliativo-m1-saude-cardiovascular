# Projeto Avaliativo M1 — Saúde Cardiovascular

Pipeline orientada a objetos em Python para preparar uma base de
pesquisa de saúde cardiovascular para futuras análises: leitura,
inspeção, limpeza, divisão em treino/teste e exportação dos dados
limpos, com logs e documentação das decisões.

## Objetivo

Receber mais de 250 mil registros da pesquisa BRFSS 2015, avaliar
sua qualidade, tratar os problemas encontrados com critérios
justificados e entregar conjuntos de treino e teste organizados,
acompanhados das informações necessárias para que outra pessoa
entenda e reproduza o trabalho.

A variável alvo é `HeartDiseaseorAttack`: 0 indica ausência de
relato de doença cardíaca e 1 indica relato de doença coronariana
ou infarto. Ela é preservada nos arquivos finais. Este módulo
termina na preparação dos dados: **não há treinamento de modelo**,
balanceamento de classes nem escalonamento de variáveis.

## Origem da base

- Fonte: CDC — Behavioral Risk Factor Surveillance System (BRFSS),
  dados anuais de 2015:
  https://www.cdc.gov/brfss/annual_data/annual_2015.html
- Arquivo usado: `heart_disease_health_indicators_BRFSS2015.csv`
- A base original acompanha o material da disciplina. Baixe o CSV
  do link fornecido no AVA e salve-o em
  `dados/brutos/heart_disease_health_indicators_BRFSS2015.csv`.
- A variável `id_registro_didatico` é artificial e não identifica
  uma pessoa real. Ela foi usada apenas para verificar cópias
  exatas e foi mantida nos arquivos finais para rastreabilidade.

## Estrutura do repositório

```text
projeto-avaliativo-m1-saude-cardiovascular/
├── README.md
├── requirements.txt
├── main.py                     # ponto de entrada da pipeline
├── gerar_graficos.py           # gráficos da Fase 1 (base bruta)
├── pipeline_limpeza/           # classes da pipeline
│   ├── __init__.py
│   ├── leitor.py               # LeitorDados
│   ├── validador.py            # ValidadorDados
│   ├── limpeza.py              # LimpadorDados
│   ├── divisao.py              # DivisorDados
│   ├── exportador.py           # ExportadorDados
│   └── pipeline.py             # PipelineLimpeza (coordena tudo)
├── dados/
│   ├── brutos/                 # dados originais, antes da limpeza
│   └── processados/
│       ├── treino_limpo.csv
│       └── teste_limpo.csv
├── docs/
│   └── decisoes_limpeza.md     # justificativas das decisões
├── logs/
│   └── pipeline.log            # etapas e resultados da execução
└── saidas/
    └── graficos/               # alvo, BMI e categorias de Age
```

## Tecnologias

- Python 3.12.3
- pandas 3.1.2, numpy 2.6.0, matplotlib 3.11.2, seaborn 0.13.2,
  scikit-learn 1.10.0 (ver `requirements.txt`)

## Instalação

```bash
git clone <url-do-repositorio>
cd projeto-avaliativo-m1-saude-cardiovascular

python -m venv venv
source venv/bin/activate        # no Windows: venv\Scripts\activate

pip install -r requirements.txt
```

## Execução

Coloque o CSV bruto em
`dados/brutos/heart_disease_health_indicators_BRFSS2015.csv` e rode:

```bash
python main.py
```

Para gerar novamente os gráficos da inspeção:

```bash
python gerar_graficos.py
```

## O que a pipeline faz

1. **Leitura e inspeção** — lê o CSV e resume linhas, colunas,
   tipos e amostra.
2. **Validação** — verifica ausentes, duplicados, códigos fora
   dos domínios documentados e valores extremos.
3. **Limpeza** — remove as 1.200 cópias exatas por
   `id_registro_didatico` antes da divisão; converte códigos
   inválidos (`HighBP = 9`, `Age = 99`, `BMI < 12` ou `> 98`)
   para ausente; mantém respostas iguais com IDs diferentes.
4. **Divisão** — 80% treino / 20% teste, com semente fixa 42 e
   estratificação por `HeartDiseaseorAttack`, antes de aprender
   qualquer parâmetro.
5. **Imputação** — medianas e modas calculadas **somente no
   treino** e aplicadas aos dois conjuntos: `BMI` 27,0;
   `MentHlth` 0,0; `PhysHlth` 0,0; `HighBP` 0; `Age` 9.
6. **Transformação** — cria `soma_dias_saude_ruim`
   (`MentHlth + PhysHlth`, de 0 a 60) e padroniza os tipos,
   preservando os códigos originais.
7. **Exportação e conferência** — salva e relê os dois CSVs.

## Resultados da execução

- Base bruta: **254.880 linhas × 23 colunas**
- Após remover duplicatas exatas: **253.680 linhas**
- Treino: **202.944 linhas × 24 colunas**
  (183.830 com alvo 0; 19.114 com alvo 1 — 9,42%)
- Teste: **50.736 linhas × 24 colunas**
  (45.957 com alvo 0; 4.779 com alvo 1 — 9,42%)
- Ao final, treino e teste têm **0 valores ausentes** e
  **nenhum ID em comum**.

Os detalhes de cada decisão, com justificativa, impacto e
alternativa considerada, estão em
[`docs/decisoes_limpeza.md`](docs/decisoes_limpeza.md).
O registro completo da execução está em
[`logs/pipeline.log`](logs/pipeline.log).

## Limitações

- A imputação usa um único valor por coluna (mediana/moda);
  ela preserva a linha, mas reduz a variabilidade dessas colunas.
- `BMI` de 61 a 98 foi mantido como valor observado: é extremo,
  mas está dentro do intervalo documentado e não há evidência
  de que seja erro de registro.
- `soma_dias_saude_ruim` soma dias que podem coincidir; não
  representa dias únicos nem deve ser lida como diagnóstico.
- `HeartDiseaseorAttack` é um relato, não um diagnóstico
  confirmado nem uma previsão de evento futuro.

## Melhorias futuras

- Testar imputação por grupo (por exemplo, mediana de `BMI`
  por faixa de `Age`) e comparar o impacto.
- Adicionar testes automatizados para cada classe da pipeline.
- Registrar a inspeção inicial em um relatório gerado
  automaticamente, em vez de apenas no log.
- Avaliar, em um módulo posterior, modelos sobre os conjuntos
  gerados aqui, sem alterar a divisão já exportada.
