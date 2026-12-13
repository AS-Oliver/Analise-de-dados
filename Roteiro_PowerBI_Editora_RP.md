# Roteiro Power BI + Python — Base da Editora (leitura de livros)

Adaptação do projeto de referência (`mateusvalente/analise-de-dados`, e-commerce) para o dataset `editora_rp_dataset_sujo_outliers.csv`. A estrutura é a mesma: **8 páginas**, 1280×720, com 5 páginas alimentadas por scripts Python.

## 1. Equivalência com o projeto de referência

| Referência (e-commerce) | Esta atividade (editora) |
|---|---|
| `Eventos` (1.600 linhas) | `Leituras` (1.000 linhas, base tratada) |
| `pagamento_aprovado` (sim/nao) | `obra_bem_avaliada` (sim quando `avaliacao_obra` ≥ 4) |
| `dispositivo` | `livro` |
| `origem_trafego` | `subgenero` |
| `quantidade_cliques` → `tempo_site_seg` | `qualidade_texto_score` → `avaliacao_obra` |
| Apriori em `Itens_Pedido` (produtos) | Apriori em livros e subgêneros lidos pelo mesmo `usuario_id` |
| Decisão: contatar não aprovados (R$ 8) | Decisão: contatar leitores que avaliaram mal (R$ 5) |

## 2. Arquivos

- `Base_Editora_RP_Tratada.xlsx`: abas `Leituras`, `Log_Limpeza` e `Dicionario`.
- `Base_Editora_RP_Tratada.csv`: mesma base em CSV.
- `scripts/00_limpeza.py`: limpeza (gera a base tratada a partir do CSV sujo).
- `scripts/01_regressao.py` a `05_decisao.py`: os cinco scripts para colar no Power BI.
- `scripts/00_exportar_resultados.py`: roda tudo fora do Power BI e grava `resultados/*.csv`.
- `resultados/`: CSVs prontos, para conferir o que o Power BI deve mostrar.

## 3. Preparação

1. Instale o Python 3.11 ou 3.12 e rode: `python -m pip install pandas numpy matplotlib scikit-learn mlxtend openpyxl`.
2. No Power BI Desktop: *Arquivo > Opções e configurações > Opções > Script do Python* e selecione a pasta do Python.
3. *Obter dados > Pasta de trabalho do Excel* → `Base_Editora_RP_Tratada.xlsx` → marque **somente `Leituras`** → *Transformar dados*.
4. No Power Query, confira os tipos: `data_leitura` = Data; `idade_usuario`, `capitulo`, `tempo_leitura_min` = Número inteiro; `avaliacao_capitulo`, `avaliacao_obra`, `qualidade_texto_score`, `aderencia_genero` = Número decimal; o resto = Texto.
5. Crie as colunas de data, seguindo o tutorial da referência:
   - *Adicionar Coluna > Data > Ano > Ano* → renomeie para `AnoReferencia`.
   - Selecione `data_leitura` de novo → *Data > Mês > Início do mês* → renomeie para `MesReferencia` (tipo Data, não texto).
6. Não há relacionamentos: esta versão usa uma única tabela.

### As 6 consultas Python

Para cada uma: botão direito em `Leituras` → *Referência* → renomeie → *Transformar > Executar script Python* → cole o script → clique em **Table** na linha `resultado` (e `metricas` / `perfil` quando indicado).

| Nome da consulta | Script | Tabela(s) a abrir |
|---|---|---|
| `ML_Regressao_Python` | `01_regressao.py` | resultado |
| `ML_Classificacao_Python` | `02_classificacao.py` | resultado |
| `ML_Metricas_Python` | `02_classificacao.py` | metricas |
| `ML_Clusters_Python` | `03_clusters.py` | resultado |
| `ML_Apriori_Python` | `04_apriori.py` | resultado |
| `ML_Decisao_Python` | `05_decisao.py` | resultado |

Se o Python não funcionar no seu computador, importe os CSVs de `resultados/` com *Obter dados > Texto/CSV* e use os mesmos nomes de consulta. Depois, *Fechar e Aplicar*.

## 4. Medidas DAX (tabela `Leituras`)

```
Total Registros = COUNTROWS(Leituras)
Aprovados = CALCULATE([Total Registros], Leituras[obra_bem_avaliada] = "sim")
Nao Aprovados = CALCULATE([Total Registros], Leituras[obra_bem_avaliada] = "nao")
Taxa Aprovacao = DIVIDE([Aprovados], [Total Registros])
```

Aqui "Aprovados" significa "obras bem avaliadas". Se preferir, renomeie para `Bem avaliadas`, mas mantenha os nomes iguais em todos os visuais.

Parâmetro da regressão: *Modelagem > Novo parâmetro > Intervalo numérico*, nome `Qualidade do texto`, de 0 a 10, incremento 0,5. Depois crie:

```
Avaliacao estimada = MAX(ML_Regressao_Python[intercepto]) + MAX(ML_Regressao_Python[coeficiente_qualidade]) * [Qualidade do texto Valor]
Categoria prevista = SELECTEDVALUE(ML_Classificacao_Python[prev_Logistica], "Escolha um registro")
```

O nome `[Qualidade do texto Valor]` é o que o Power BI gera para o parâmetro; ajuste se o seu aparecer diferente.

## 5. As 8 páginas

### Página 1: Indicadores
- 3 cartões: `Total Registros`, `Aprovados`, `Taxa Aprovacao`.
- Gráfico de colunas: eixo `livro`, valor `Total Registros`, legenda `obra_bem_avaliada`.
- Gráfico de barras: eixo `subgenero`, valor `Total Registros`, legenda `obra_bem_avaliada`.
- Segmentação: `cidade`.
- **Conferência:** 1.000 registros, 242 bem avaliados (24,2%).

### Página 2: Resumo mensal
- Gráfico de linhas: eixo `MesReferencia` (sem hierarquia de datas), valor `Aprovados`.
- Matriz: linhas `MesReferencia`, colunas `obra_bem_avaliada`, valor `Total Registros`.
- Segmentação: `AnoReferencia`.
- **Conferência:** jan/2025 a out/2025 (10 meses; registros por mês entre 83 e 110). 46 registros sem data aparecem em branco e ficam fora da série.

### Página 3: Diagnostico
- *Principais influenciadores*: analisar `obra_bem_avaliada` = sim; explicar por `livro`, `subgenero`, `cidade`, `tags`, `classificacao_indicativa`, `aderencia_genero` e `qualidade_texto_score`.
- *Árvore de decomposição*: analisar `Nao Aprovados`; explicar por `livro`, `subgenero`, `tags`, `cidade` e `classificacao_indicativa`.
- Não coloque `avaliacao_obra` em "Explicar por": ela define o alvo.
- **Esperado:** é provável que nenhum fator seja forte (a base é sintética). "Sem influenciadores" é resultado legítimo.

### Página 4: Regressao Python
- Dispersão: X = `qualidade_texto_score`, Y = `avaliacao_obra`, detalhes = `registro_id`. Ative a linha de tendência.
- Segmentação do parâmetro `Qualidade do texto` e cartão `Avaliacao estimada`.
- **Conferência:** intercepto ≈ 2,84; coeficiente ≈ 0,015; MAE ≈ 1,04; R² ≈ −0,008 (teste com 250 registros).

### Página 5: Classificacao Python
- Tabela `ML_Metricas_Python` (modelo, acuracia, precisao, recall, f1, auc_roc).
- Matriz: linhas `obra_bem_avaliada`, colunas `prev_Logistica`, valor Mínimo de `registro_id`.
- Segmentação `registro_id`, cartão `Categoria prevista` e tabela larga com a linha completa do registro (previsões e probabilidades dos três modelos).
- **Conferência (teste com 250 registros):**

| Modelo | Acurácia | Precisão | Recall | F1 | AUC |
|---|---|---|---|---|---|
| Logística | 0,504 | 0,186 | 0,317 | 0,235 | 0,463 |
| Árvore | 0,736 | 0,125 | 0,017 | 0,029 | 0,448 |
| RandomForest | 0,760 | 0,000 | 0,000 | 0,000 | 0,502 |

### Página 6: Clusters Python
- Dispersão: X = `pca_x`, Y = `pca_y`, legenda `cluster`, detalhes `registro_id`, tamanho `tamanho_ponto`.
- Tabela: `cluster`, `idade_usuario`, `tempo_leitura_min`, `avaliacao_obra`, `qualidade_texto_score`, `aderencia_genero`, `tipo_ponto`, com filtro `tipo_ponto = Centroide`.
- **Conferência (silhueta ≈ 0,14):**

| Grupo | Idade | Tempo (min) | Avaliação | Qualidade | Aderência |
|---|---|---|---|---|---|
| 1 | 29,98 | 52,49 | 3,11 | 7,97 | 5,71 |
| 2 | 26,11 | 57,75 | 2,59 | 4,02 | 3,08 |
| 3 | 21,96 | 66,91 | 3,13 | 3,95 | 7,77 |

### Página 7: Apriori Python
- Segmentação: `antecedentes`.
- Tabela: `antecedentes`, `consequentes`, `lift`, `confianca_pct`, `suporte_pct`, ordenada por confiança.
- **Conferência:** 35 regras. A de maior confiança é "Livro: A Santa Que Me Condena → Subgênero: dark romance" (confiança ≈ 81,5%, suporte ≈ 41,3%, lift ≈ 1,15). O maior lift é "A Santa Que Me Condena → infanto juvenil" (≈ 1,31).

### Página 8: Decisao Python
- Gráfico de colunas: eixo `livro`, valor `ganho_esperado_liquido`, tooltip `custo_acumulado`.
- Segmentação: `selecionado`.
- Caixa de texto com as hipóteses: custo de contato R$ 5; leitor retido vale R$ 30; incremento de 3 p.p. de retenção por ponto de `aderencia_genero` (0 a 10); orçamento de R$ 500. São hipóteses didáticas, não efeito causal.
- Opcional: gráfico de linhas com X = `ordem_prioridade`, Y = `ganho_liquido_acumulado`, filtro `selecionado = sim`.
- **Conferência:** 377 contatos elegíveis; 100 cabem no orçamento (custo R$ 500); ganho líquido acumulado ≈ R$ 350,59.

## 6. Como a base foi tratada

Detalhes completos na aba `Log_Limpeza`. Resumo:

- 20 `registro_id` repetidos removidos (19 idênticos e 1 com valor inválido em `RP-00010`). 1.020 → 1.000 linhas.
- Datas em 3 formatos padronizadas. Com barra é dia/mês/ano; com hífen é mês-dia-ano (o primeiro número nunca passa de 12). 46 `data_invalida` ficaram vazias, e as linhas foram mantidas.
- `subgenero` unificado (darkromance/dark_romance, fantasia sombria/fantasia_sombria, infanto_juvenil).
- `uf` corrigida pela cidade (791 registros alterados, incluindo `mg` em minúsculo), porque a UF original muitas vezes contradizia a cidade.
- `procesado` → `processado`; vazios e "NA" em textos viram `nao_informado` / `sem_comentario`.
- Valores impossíveis viram vazio: `qualidade_texto_score` = 20 e `idade_usuario` = 8. A `avaliacao_capitulo` = 9 saiu junto com a duplicata.
- Outlier plausível: `tempo_leitura_min` = 500 (acima de Q3 + 1,5×IQR = 183,6 min) foi mantido e sinalizado em `outlier_tempo`. Os scripts o excluem.

## 7. Interpretação

- Esta base é sintética e as variáveis numéricas têm correlação próxima de zero. Por isso a regressão tem R² ≈ 0, a classificação tem AUC ≈ 0,5 e o silhouette dos clusters é baixo. **Isso não é erro de configuração**: nada na base permite prever a avaliação. Discuta isso no relatório em vez de esconder.
- A Árvore e o Random Forest têm acurácia alta (0,74 e 0,76) só porque a classe "nao" é maioria (≈ 76%). Recall e F1 mostram que quase não acertam os bem avaliados.
- Apriori mostra coocorrência (quem lê A também lê B), não causalidade nem ordem temporal. Os lifts próximos de 1 indicam associações fracas.
- Não usei `avaliacao_obra`, `avaliacao_capitulo`, `interacao` e `status_avaliacao` como atributos da classificação, para evitar vazamento (target leakage).

## 8. Checklist de entrega no AVA

- [ ] 8 páginas com os nomes: Indicadores, Resumo mensal, Diagnostico, Regressao Python, Classificacao Python, Clusters Python, Apriori Python, Decisao Python.
- [ ] Números de conferência de cada página batem com os acima.
- [ ] Salvar como `.pbix` e anexar no diário de bordo do AVA.
