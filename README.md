# Análise preditiva no Power BI com Python: base da editora

Projeto acadêmico de análise de dados que trata uma base "suja" de leituras de livros de uma editora e aplica técnicas de Machine Learning com Python, para exibir os resultados em um relatório do Power BI.

É uma adaptação do projeto de referência [`mateusvalente/analise-de-dados`](https://github.com/mateusvalente/analise-de-dados) (e-commerce) para o dataset `editora_rp_dataset_sujo_outliers.csv`. A estrutura é a mesma: 8 páginas no Power BI, sendo 5 alimentadas por scripts Python.

## Objetivo

Mostrar na prática como os dados são organizados, limpos, analisados e usados para identificar padrões e fazer previsões, com:

- limpeza e preparação de dados (duplicados, datas, nulos e outliers);
- regressão, classificação, clusterização e regras de associação (Apriori);
- apoio à decisão com cenários e restrição de orçamento;
- relatório interativo no Power BI.

## Estrutura do repositório

```
.
├── Base_Editora_RP_Tratada.xlsx    # base tratada (abas Leituras, Log_Limpeza, Dicionario)
├── Base_Editora_RP_Tratada.csv     # mesma base em CSV
├── Log_Limpeza.csv                 # regras de limpeza aplicadas e quantidade de registros afetados
├── Roteiro_PowerBI_Editora_RP.md   # passo a passo para montar o relatório
├── scripts/
│   ├── 00_limpeza.py               # limpa o CSV original e gera a base tratada
│   ├── 01_regressao.py             # regressão linear
│   ├── 02_classificacao.py         # regressão logística, árvore de decisão e random forest
│   ├── 03_clusters.py              # K-Means + PCA
│   ├── 04_apriori.py               # regras de associação
│   ├── 05_decisao.py               # priorização de ações dentro de um orçamento
│   └── 00_exportar_resultados.py   # roda 01 a 05 fora do Power BI e grava os CSVs
└── resultados/                     # saídas dos scripts (ML_*.csv)
```

O arquivo original (`editora_rp_dataset_sujo_outliers.csv`) não está versionado aqui. Para refazer a limpeza, coloque-o na raiz do projeto ou passe o caminho como argumento.

## A base de dados

Registros de leitura de 4 livros por leitores de 4 cidades (Uberaba, São Paulo, Curitiba e Goiânia). A base original tem 1.020 linhas e 21 colunas. Depois do tratamento, são 1.000 linhas e 24 colunas.

Principais tratamentos (detalhes em `Log_Limpeza.csv` e na aba `Log_Limpeza`):

| Problema | Tratamento |
|---|---|
| 20 `registro_id` repetidos | Removidos (19 idênticos e 1 com valor inválido) |
| Datas em 3 formatos e `data_invalida` | Padronizadas. Barra = dia/mês/ano; hífen = mês-dia-ano. 46 datas inválidas ficaram vazias |
| Subgênero escrito de formas diferentes | Unificado em 4 categorias |
| `uf` inconsistente com a cidade | Corrigida a partir da cidade |
| `procesado`, "NA" e vazios em textos | Corrigidos ou preenchidos com `nao_informado` / `sem_comentario` |
| Valores fora da escala (score 20, idade 8) | Convertidos em vazio |
| `tempo_leitura_min` = 500 (outlier) | Mantido e sinalizado em `outlier_tempo`; os scripts o excluem |

Colunas criadas: `obra_bem_avaliada` (sim quando `avaliacao_obra` ≥ 4), `outlier_tempo` e `dado_corrigido`.

## Análises

| Técnica | O que o script faz |
|---|---|
| Regressão linear | Estima `avaliacao_obra` a partir de `qualidade_texto_score` |
| Classificação | Prevê `obra_bem_avaliada` com 3 modelos (Logística, Árvore e Random Forest), sem variáveis que vazam o alvo |
| Clusterização | K-Means (3 grupos) sobre idade, tempo de leitura, avaliação, qualidade e aderência ao gênero, com projeção PCA |
| Apriori | Regras entre livros e subgêneros lidos pelo mesmo leitor (`usuario_id`) |
| Decisão | Prioriza contatos de reengajamento de leitores que avaliaram mal, com orçamento de R$ 500 |

## Como executar

### Requisitos

- Python 3.11 ou 3.12
- Power BI Desktop (Windows) com o Python configurado em *Arquivo > Opções > Script do Python*

```bash
python -m pip install pandas numpy matplotlib scikit-learn mlxtend openpyxl
```

### Rodar fora do Power BI

```bash
# 1) (opcional) refazer a limpeza a partir do CSV original
python scripts/00_limpeza.py caminho/para/editora_rp_dataset_sujo_outliers.csv

# 2) gerar os CSVs em resultados/
python scripts/00_exportar_resultados.py
```

### Montar o relatório no Power BI

O passo a passo completo está em [`Roteiro_PowerBI_Editora_RP.md`](Roteiro_PowerBI_Editora_RP.md). Em resumo:

1. Importe a aba `Leituras` de `Base_Editora_RP_Tratada.xlsx`.
2. Crie `AnoReferencia` e `MesReferencia` no Power Query.
3. Crie 6 consultas de referência que executam os scripts de `scripts/` (o Power BI entrega a tabela ao script como `dataset`).
4. Monte as 8 páginas: Indicadores, Resumo mensal, Diagnostico, Regressao Python, Classificacao Python, Clusters Python, Apriori Python e Decisao Python.

## Resultados (conferência)

| Análise | Resultado |
|---|---|
| Base | 1.000 registros; 242 obras bem avaliadas (24,2%) |
| Regressão | intercepto ≈ 2,84; coeficiente ≈ 0,015; MAE ≈ 1,04; R² ≈ −0,008 |
| Classificação (teste = 250) | Logística: acurácia 0,504, AUC 0,463. Árvore: acurácia 0,736, AUC 0,448. Random Forest: acurácia 0,760, AUC 0,502 |
| Clusters | 3 grupos; silhueta ≈ 0,14 |
| Apriori | 35 regras; maior confiança: *A Santa Que Me Condena → dark romance* (≈ 81,5%, lift ≈ 1,15) |
| Decisão | 377 contatos elegíveis; 100 dentro do orçamento; ganho líquido acumulado ≈ R$ 350,59 |

## Limitações e interpretação

- A base é **sintética** e as variáveis numéricas têm correlação próxima de zero. Por isso os modelos têm desempenho fraco (R² ≈ 0, AUC ≈ 0,5, silhueta baixa). Isso reflete os dados, não um erro de configuração.
- A acurácia alta da Árvore e do Random Forest vem do desbalanceamento (cerca de 76% dos registros são "nao"). Recall e F1 mostram que quase não identificam as obras bem avaliadas.
- O Apriori mostra coocorrência, não causalidade nem ordem de leitura.
- Na classificação, `avaliacao_obra`, `avaliacao_capitulo`, `interacao` e `status_avaliacao` ficam fora dos atributos para evitar vazamento de informação (*target leakage*).
- A página de decisão usa hipóteses didáticas (custo de contato R$ 5, leitor retido vale R$ 30, +3 p.p. de retenção por ponto de aderência ao gênero). Não são estimativas causais.

## Créditos

- Projeto de referência e material didático: [mateusvalente/analise-de-dados](https://github.com/mateusvalente/analise-de-dados).
- Atividade desenvolvida para a disciplina de análise de dados (UNIUBE).
