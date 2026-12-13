"""Executa as cinco análises fora do Power BI e grava os CSVs em resultados/.

Uso: python scripts/00_exportar_resultados.py
Requer: pandas, scikit-learn, mlxtend.
"""
from pathlib import Path
import runpy

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
SAIDA = BASE / "resultados"


def main():
    dataset = pd.read_csv(BASE / "Base_Editora_RP_Tratada.csv", encoding="utf-8-sig", keep_default_na=True)
    SAIDA.mkdir(exist_ok=True)
    praticas = [
        ("01_regressao.py", "ML_Regressao"),
        ("02_classificacao.py", "ML_Classificacao"),
        ("03_clusters.py", "ML_Clusters"),
        ("04_apriori.py", "ML_Apriori"),
        ("05_decisao.py", "ML_Decisao"),
    ]
    for script, nome in praticas:
        dados = runpy.run_path(str(BASE / "scripts" / script), init_globals={"dataset": dataset.copy()})
        dados["resultado"].to_csv(SAIDA / f"{nome}.csv", index=False, encoding="utf-8-sig")
        print(f"{nome}: {len(dados['resultado'])} linhas")
        if script == "02_classificacao.py":
            dados["metricas"].to_csv(SAIDA / "ML_Metricas.csv", index=False, encoding="utf-8-sig")
            print(dados["metricas"].round(3).to_string(index=False))
        if script == "03_clusters.py":
            dados["perfil"].to_csv(SAIDA / "ML_Perfil_Clusters.csv", index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    main()
