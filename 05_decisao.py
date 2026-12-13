import pandas as pd

# Campanha simulada de reengajamento: contatar leitores que NÃO avaliaram bem a obra.
df = dataset.copy()
for coluna in ("aderencia_genero", "avaliacao_obra"):
    df[coluna] = pd.to_numeric(df[coluna], errors="coerce")
df = df[df.obra_bem_avaliada.eq("nao") & df.aderencia_genero.notna()].copy()

# Hipóteses didáticas; os incrementos não são estimativas causais.
custo_contato = 5.0          # R$ por contato
valor_leitor = 30.0          # receita assumida de um leitor retido (R$)
incremento = 0.03 * df.aderencia_genero   # 3 p.p. de retenção por ponto de aderência (0 a 10)
df["ganho_esperado_bruto"] = valor_leitor * incremento
df["ganho_esperado_liquido"] = df.ganho_esperado_bruto - custo_contato
df["custo_acao"] = custo_contato
df = df[df.ganho_esperado_liquido > 0]
df = df.sort_values(["ganho_esperado_liquido", "registro_id"], ascending=[False, True])
df["custo_acumulado"] = df.custo_acao.cumsum()
df["ganho_liquido_acumulado"] = df.ganho_esperado_liquido.cumsum()
df["ordem_prioridade"] = range(1, len(df) + 1)
df["selecionado"] = df.custo_acumulado.le(500).map({True: "sim", False: "nao"})

resultado = df[["registro_id", "livro", "subgenero", "aderencia_genero", "avaliacao_obra",
                "ganho_esperado_bruto", "custo_acao", "ganho_esperado_liquido",
                "custo_acumulado", "ganho_liquido_acumulado", "ordem_prioridade", "selecionado"]]
