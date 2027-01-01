# Decisões de limpeza — Projeto Avaliativo M1 — Saúde Cardiovascular

Base: pesquisa de saúde cardiovascular, BRFSS 2015 (CDC), arquivo
`dados/brutos/heart_disease_health_indicators_BRFSS2015.csv`.
Variável alvo: `HeartDiseaseorAttack` — 0 indica ausência de relato de
doença cardíaca, 1 indica relato de doença coronariana ou infarto.
A variável não representa parada cardíaca nem informa se um evento
ocorrerá no futuro.

Inspeção da base bruta (Fase 1): **254.880 linhas × 23 colunas**.
Após a remoção das cópias exatas: **253.680 linhas**.

Os números abaixo são os verificados na execução da pipeline
(`logs/pipeline.log`). Sempre que um número muda depois da remoção
das duplicatas, os dois valores são informados: bruto → após dedup.

---

## 1. Identificadores repetidos — `id_registro_didatico`

| Item | Detalhe |
|---|---|
| Problema | 1.200 linhas totalmente duplicadas; 1.200 IDs repetidos; 253.680 IDs únicos (1 a 253.680). Cada ID repetido aparece 2 vezes e, nas 1.200 duplicatas, todas as outras colunas são idênticas. |
| Colunas afetadas | `id_registro_didatico` e, por consequência, a linha inteira |
| Ação escolhida | Remover a cópia, mantendo a primeira ocorrência (`drop_duplicates`, `keep="first"`), **antes da divisão** treino/teste. |
| Justificativa | São cópias exatas da mesma linha, não dois registros independentes. Mantê-las inflaria a contagem e poderia colocar a mesma cópia em treino e em teste, vazando informação entre os conjuntos. |
| Impacto | 254.880 → 253.680 linhas (−1.200, −0,47%). |
| Alternativa considerada | Manter as cópias e tratá-las como observações válidas. Rejeitada: não há evidência de que sejam participantes distintos, pois o ID — que deveria ser único — se repete com conteúdo idêntico. |

## 2. Conteúdo repetido com IDs diferentes

| Item | Detalhe |
|---|---|
| Problema | Ignorando o ID, há 24.006 linhas a mais em conteúdo repetido, em 11.655 grupos, totalizando 35.844 linhas envolvidas. |
| Colunas afetadas | Todas as colunas de resposta, exceto `id_registro_didatico` |
| Ação escolhida | **Manter todas essas linhas.** |
| Justificativa | Respostas iguais com IDs diferentes podem pertencer a participantes diferentes. As variáveis são em grande parte binárias ou categóricas com poucos valores possíveis, então colisões de resposta são esperadas. Não há como afirmar que são a mesma pessoa. |
| Impacto | Nenhuma linha removida por esse motivo. |
| Alternativa considerada | Remover todas as linhas com conteúdo repetido. Rejeitada: apagaria participantes legítimos e distorceria a distribuição das respostas. |

## 3. Valores ausentes — `BMI`, `MentHlth`, `PhysHlth`

| Item | Detalhe |
|---|---|
| Problema | Bruto: `BMI` 5.025 ausentes (1,97%), `PhysHlth` 2.209 (0,87%), `MentHlth` 804 (0,32%). Total de 8.038 células ausentes. Após dedup: `BMI` 5.000, `PhysHlth` 2.200, `MentHlth` 800. Só 6 linhas têm `MentHlth` e `PhysHlth` ausentes ao mesmo tempo. Alvo, ID e demais colunas não têm ausentes. |
| Ação escolhida | Imputação com a **mediana calculada somente no treino**: `BMI` = 27,0; `MentHlth` = 0,0; `PhysHlth` = 0,0. Os mesmos valores foram aplicados ao teste. |
| Justificativa | As proporções de ausentes são pequenas (menos de 2% por coluna) e a mediana é robusta aos valores extremos de `BMI`. `MentHlth` e `PhysHlth` são contagens de dias de 0 a 30, muito concentradas em 0, por isso a mediana 0 é a escolha mais conservadora. |
| Impacto | Treino: `BMI` 4.531, `MentHlth` 638 e `PhysHlth` 1.742 valores preenchidos. Teste: `BMI` 1.169, `MentHlth` 162 e `PhysHlth` 458. Nenhuma linha foi apagada. Ao final, treino e teste têm 0 ausentes. |
| Alternativa considerada | Apagar as linhas com qualquer ausente. Rejeitada: apagaria cerca de 8 mil linhas no bruto por um problema que afeta poucas colunas. Outra alternativa, imputar com a média, foi rejeitada para `BMI` porque a média (28,58) é puxada pelos extremos de até 160. |

## 4. Códigos inválidos — `HighBP = 9` e `Age = 99`

| Item | Detalhe |
|---|---|
| Problema | Bruto: `HighBP = 9` em 652 linhas (0,26%); `Age = 99` em 402 linhas (0,16%). Após dedup: 650 e 400, respectivamente. Os domínios documentados são 0/1 para `HighBP` e 1 a 13 para `Age`. |
| Ação escolhida | Converter esses códigos para ausente e depois imputar com a **moda do treino**: `HighBP` = 0 e `Age` = 9. |
| Justificativa | 9 e 99 são códigos típicos de "não sabe / não respondeu" em pesquisas, não valores válidos da variável. Transformá-los em ausente preserva o restante da linha. A moda é a escolha adequada para variáveis categóricas/binárias: `HighBP` 0 é o valor mais frequente e `Age` 9 é a categoria mais frequente. |
| Impacto | Treino: `HighBP` 529 e `Age` 327 valores imputados. Teste: `HighBP` 121 e `Age` 73. Nenhuma linha apagada; ao final, `HighBP` só tem 0/1 e `Age` só tem 1 a 13. |
| Alternativa considerada | Apagar as linhas com código inválido. Rejeitada: são 1.054 linhas no bruto e o restante das respostas é válido. Manter 9 e 99 como se fossem categorias válidas também foi rejeitado, pois distorceria qualquer análise dessas variáveis. |

## 5. Valores extremos e códigos inválidos de `BMI`

| Item | Detalhe |
|---|---|
| Problema | Bruto: `BMI` mínimo −5 e máximo 160; mediana 27; percentil 95 = 40; percentil 99 = 51. Valores fora de 12 a 98: 706 no bruto (201 com −5 e 505 com 120 a 160); após dedup, 700 (200 com −5 e 500 com 120 a 160). Valores entre 61 e 98: 792 linhas no bruto. |
| Ação escolhida | Converter `BMI < 12` ou `BMI > 98` para ausente e imputar com a mediana do treino (27,0). **Manter** os valores de 61 a 98 como observados, sem winsorização nem remoção. |
| Justificativa | −5 é impossível para um IMC e 120 a 160 são implausíveis como IMC registrado nessa base; tratá-los como erro de registro é a decisão documentada. Já 61 a 98 está dentro do intervalo documentado: é extremo, mas um valor extremo não é necessariamente um erro e não deve ser interpretado como diagnóstico clínico. Removê-lo seria apagar informação real sem evidência de erro. |
| Impacto | Os 700 valores inválidos após dedup entraram na contagem de imputação de `BMI` (total imputado: 5.700, somando 5.000 ausentes originais + 700 inválidos). Ao final, `BMI` nos dois conjuntos fica entre 12 e 98. Os 792 valores de 61 a 98 foram preservados. |
| Alternativa considerada | Apagar as linhas com `BMI` inválido ou extremo, ou limitar (winsorizar) os extremos a um teto. Rejeitadas: a primeira perderia linhas válidas nas demais colunas; a segunda criaria valores artificiais sem base no dicionário da base. |

## 6. Outras colunas — sem problemas encontrados

| Item | Detalhe |
|---|---|
| Problema | Nenhum código fora do domínio em `HighChol`, `CholCheck`, `Smoker`, `Stroke`, `Diabetes` (0–2), `PhysActivity`, `Fruits`, `Veggies`, `HvyAlcoholConsump`, `AnyHealthcare`, `NoDocbcCost`, `GenHlth` (1–5), `MentHlth` e `PhysHlth` (0–30), `DiffWalk`, `Sex`, `Education` (1–6) e `Income` (1–8). |
| Ação escolhida | Nenhuma correção. Apenas padronização de tipos (ver seção 8). |
| Justificativa | Sem evidência de problema, não há o que corrigir. Corrigir sem evidência criaria erro. |
| Impacto | Nenhum. |

## 7. Divisão em treino e teste

| Item | Detalhe |
|---|---|
| Problema | É preciso dividir sem vazar informação do teste e sem que cópias caiam nos dois conjuntos. |
| Ação escolhida | Divisão **80% treino / 20% teste**, com `random_state=42` e **estratificação por `HeartDiseaseorAttack`**, feita **depois** da remoção das duplicatas e **antes** de aprender qualquer parâmetro de imputação. |
| Justificativa | Remover as duplicatas antes evita que a mesma cópia seja distribuída entre os conjuntos. Dividir antes de aprender medianas e modas evita vazamento: os parâmetros foram calculados somente no treino (`BMI` 27,0; `MentHlth` 0,0; `PhysHlth` 0,0; `HighBP` 0; `Age` 9) e aplicados ao teste. A estratificação preserva a proporção do alvo, que é desbalanceada. |
| Impacto | Treino: **202.944 linhas** (183.830 com alvo 0 e 19.114 com alvo 1; 9,42% de 1). Teste: **50.736 linhas** (45.957 com alvo 0 e 4.779 com alvo 1; 9,42% de 1). Total: 253.680. Nenhum ID aparece nos dois conjuntos. A proporção final é a mesma da divisão porque nenhuma linha foi removida depois dela. |
| Alternativa considerada | Divisão sem estratificação. Rejeitada: com um alvo de apenas 9,42% de positivos, a estratificação garante que os dois conjuntos tenham a mesma proporção. Dividir depois da imputação também foi rejeitado, pois usaria o teste para definir parâmetros. |

## 8. Padronização e transformações

| Item | Detalhe |
|---|---|
| Problema | Na leitura, todas as colunas exceto ID e alvo vieram como `float64`, por causa dos ausentes e dos códigos inválidos. Os nomes já estavam padronizados e os códigos originais precisavam ser preservados. |
| Ação escolhida | Após a imputação, converter as colunas binárias e categóricas para inteiro (`Int64`) e manter `BMI` como `float64` e `HeartDiseaseorAttack` como `int64`. Nenhum nome de coluna foi alterado e nenhum código original válido foi recodificado. Falhas de conversão, se houvesse, seriam registradas como aviso no log — nenhuma ocorreu. |
| Justificativa | O tipo inteiro reflete a natureza das variáveis (códigos 0/1, categorias 1 a 13 etc.) e evita que um código seja tratado como número contínuo por engano. Preservar os códigos mantém a compatibilidade com o dicionário da base. |
| Impacto | Treino e teste finais têm 24 colunas (23 originais + 1 derivada), 0 ausentes. |

### Coluna derivada: `soma_dias_saude_ruim`

- **Definição:** `MentHlth + PhysHlth`, calculada após a imputação.
- **Intervalo:** 0 a 60 nos dois conjuntos.
- **Finalidade:** um indicador simples da soma dos dias relatados com saúde mental ou física ruim nos últimos 30 dias.
- **Limitação:** dias de saúde física e mental **podem coincidir**; a soma **não** representa dias únicos e **não** deve ser interpretada como diagnóstico clínico. O máximo 60 só ocorre se os 30 dias ruins de cada tipo não se sobrepuserem, o que não pode ser verificado com esses dados.

## 9. O que NÃO foi feito (e por quê)

- **Não foi treinado nem comparado nenhum modelo.** O módulo termina na preparação dos dados.
- **Não foi feito balanceamento de classes.** O alvo é desbalanceado (90,58% de 0 e 9,42% de 1), mas isso é uma característica da base, não um erro de limpeza.
- **Não foi feito escalonamento de variáveis.** Não é necessário para a entrega deste módulo.
- **Não foram removidas linhas por valores extremos de `BMI` entre 61 e 98.** Ver seção 5.

## 10. Reprodutibilidade

A pipeline foi executada novamente a partir da base original com
`python main.py`. O log em `logs/pipeline.log` registra data e hora,
entradas e saídas, quantidades antes e depois de cada alteração e
os parâmetros aprendidos no treino. Os arquivos gerados foram
conferidos após a exportação:

- `dados/processados/treino_limpo.csv` — 202.944 linhas × 24 colunas
- `dados/processados/teste_limpo.csv` — 50.736 linhas × 24 colunas
- 0 valores ausentes nos dois conjuntos; 0 IDs em comum entre eles;
  `HeartDiseaseorAttack` preservado como variável alvo nos dois.
