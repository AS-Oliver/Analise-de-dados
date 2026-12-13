"""Limpeza da base da editora (editora_rp_dataset_sujo_outliers.csv).

Uso: python scripts/00_limpeza.py caminho/do/csv_sujo.csv
Gera: Base_Editora_RP_Tratada.csv e Log_Limpeza.csv na pasta do projeto.
Nada é apagado sem registro: valores impossíveis viram vazio, extremos
plausíveis são apenas sinalizados (coluna outlier_tempo).
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
ORIGEM = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "editora_rp_dataset_sujo_outliers.csv"

UF_POR_CIDADE = {"Uberaba": "MG", "São Paulo": "SP", "Curitiba": "PR", "Goiânia": "GO"}
SUBGENEROS = {"darkromance": "dark romance", "dark_romance": "dark romance",
              "fantasia sombria": "fantasia sombria", "fantasia_sombria": "fantasia sombria",
              "fantasia": "fantasia", "infanto_juvenil": "infanto juvenil"}
log = []


def registrar(regra, qtd, detalhe):
    log.append({"regra": regra, "registros_afetados": int(qtd), "detalhe": detalhe})


bruto = pd.read_csv(ORIGEM, dtype=str, keep_default_na=False, encoding="utf-8-sig")
df = bruto.apply(lambda c: c.str.strip())
registrar("Linhas originais", len(df), "Total lido do CSV")

# 1) Duplicados por registro_id: 19 idênticos + 1 com conflito (RP-00010).
#    Fica a versão sem observação de erro; no conflito, a que não traz o valor inválido.
df = df.replace({"NA": "", "N/A": "", "nan": ""})
df["_pior"] = (df.observacao != "").astype(int)
dup = df.registro_id.duplicated().sum()
df = df.sort_values(["registro_id", "_pior"], kind="stable").drop_duplicates("registro_id").drop(columns="_pior")
df = df.sort_values("registro_id").reset_index(drop=True)
registrar("Duplicados removidos", dup, "Mesmo registro_id repetido (19 idênticos + 1 com valor inválido em RP-00010)")
assert df.registro_id.is_unique

# 2) Textos "NA" já foram convertidos em vazio no passo 1

# 3) Datas em três formatos: AAAA-MM-DD, DD/MM/AAAA e MM-DD-AAAA
def converter_data(texto):
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", texto):
        return pd.to_datetime(texto, format="%Y-%m-%d", errors="coerce")
    if re.fullmatch(r"\d{2}/\d{2}/\d{4}", texto):
        return pd.to_datetime(texto, format="%d/%m/%Y", errors="coerce")
    if re.fullmatch(r"\d{2}-\d{2}-\d{4}", texto):  # primeiro número nunca passa de 12 nesta base
        return pd.to_datetime(texto, format="%m-%d-%Y", errors="coerce")
    return pd.NaT

datas = df.data_leitura.apply(converter_data)
registrar("Datas padronizadas", datas.notna().sum(), "AAAA-MM-DD, DD/MM/AAAA e MM-DD-AAAA convertidos para data")
registrar("Datas inválidas", datas.isna().sum(), "Texto 'data_invalida' -> vazio (linha mantida)")
df["data_leitura"] = datas

# 4) Padronizações de texto
df["subgenero"] = df.subgenero.str.lower().map(SUBGENEROS)
registrar("Subgênero padronizado", len(df), "darkromance/dark_romance -> dark romance; fantasia_sombria -> fantasia sombria; infanto_juvenil -> infanto juvenil")
uf_antes = df.uf.copy()
df["uf"] = df.cidade.map(UF_POR_CIDADE)
registrar("UF corrigida pela cidade", (uf_antes != df.uf).sum(), "Cidade determina a UF (inclui 'mg' minúsculo e UFs trocadas)")
df["status_avaliacao"] = df.status_avaliacao.replace({"procesado": "processado"})
registrar("Erro de digitação", (bruto.status_avaliacao.str.strip() == "procesado").sum(), "'procesado' -> 'processado' (contagem na base bruta)")
for col, rotulo in [("classificacao_indicativa", "nao_informado"), ("comentario", "sem_comentario"),
                    ("interacao", "nao_informado"), ("status_avaliacao", "nao_informado")]:
    vazios = (df[col] == "").sum()
    df[col] = df[col].replace("", rotulo)
    registrar(f"Vazios em {col}", vazios, f"Preenchidos com '{rotulo}'")

# 5) Números
numericas = ["idade_usuario", "capitulo", "avaliacao_capitulo", "tempo_leitura_min",
             "avaliacao_obra", "qualidade_texto_score", "aderencia_genero"]
for col in numericas:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df["dado_corrigido"] = ""
def anular(mascara, coluna, motivo):
    df.loc[mascara, "dado_corrigido"] += f"{coluna}: {motivo}; "
    registrar(f"Valor impossível em {coluna}", mascara.sum(), f"{motivo} -> vazio")
    df.loc[mascara, coluna] = np.nan

anular(df.avaliacao_capitulo > 5, "avaliacao_capitulo", "nota fora da escala 1-5")
anular(df.qualidade_texto_score > 10, "qualidade_texto_score", "score fora da escala 0-10")
anular(df.idade_usuario < 10, "idade_usuario", "idade < 10 anos (marcada 'IDADE INVALIDA')")

# 6) Outlier plausível: regra do IQR em tempo_leitura_min (sinalizar, não apagar)
q1, q3 = df.tempo_leitura_min.quantile([0.25, 0.75])
limite = q3 + 1.5 * (q3 - q1)
df["outlier_tempo"] = np.where(df.tempo_leitura_min > limite, "sim", "nao")
registrar("Outlier de tempo_leitura_min", (df.outlier_tempo == "sim").sum(), f"Acima de Q3+1,5*IQR = {limite:.1f} min; mantido e sinalizado")

# 7) Coluna alvo para o BI
df["obra_bem_avaliada"] = np.where(df.avaliacao_obra >= 4, "sim", "nao")
registrar("Coluna criada: obra_bem_avaliada", (df.obra_bem_avaliada == "sim").sum(), "sim quando avaliacao_obra >= 4")
registrar("Linhas finais", len(df), "Base tratada")

ordem = ["registro_id", "data_leitura", "cidade", "uf", "usuario_id", "livro", "subgenero",
         "classificacao_indicativa", "idade_usuario", "capitulo", "avaliacao_capitulo", "comentario",
         "tempo_leitura_min", "avaliacao_obra", "tags", "interacao", "escritor_id",
         "qualidade_texto_score", "aderencia_genero", "status_avaliacao", "observacao",
         "obra_bem_avaliada", "outlier_tempo", "dado_corrigido"]
df = df[ordem]
df["dado_corrigido"] = df.dado_corrigido.str.strip("; ")
df.to_csv(BASE / "Base_Editora_RP_Tratada.csv", index=False, encoding="utf-8-sig", date_format="%Y-%m-%d")
pd.DataFrame(log).to_csv(BASE / "Log_Limpeza.csv", index=False, encoding="utf-8-sig")
print(pd.DataFrame(log).to_string(index=False))
