import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

# Pergunta: a qualidade do texto ajuda a estimar a avaliação da obra?
df = dataset.copy()
for coluna in ("qualidade_texto_score", "avaliacao_obra"):
    df[coluna] = pd.to_numeric(df[coluna], errors="coerce")
df = df.dropna(subset=["registro_id", "qualidade_texto_score", "avaliacao_obra"])
df = df[df.outlier_tempo.eq("nao")]

treino, teste = train_test_split(df, test_size=0.25, random_state=42)
modelo = LinearRegression().fit(treino[["qualidade_texto_score"]], treino.avaliacao_obra)
previsao = modelo.predict(teste[["qualidade_texto_score"]])

resultado = teste[["registro_id", "qualidade_texto_score", "avaliacao_obra"]].copy()
resultado["avaliacao_prevista"] = previsao
resultado["residuo"] = resultado.avaliacao_obra - resultado.avaliacao_prevista
resultado["MAE_teste"] = mean_absolute_error(teste.avaliacao_obra, previsao)
resultado["R2_teste"] = r2_score(teste.avaliacao_obra, previsao)
resultado["intercepto"] = modelo.intercept_
resultado["coeficiente_qualidade"] = modelo.coef_[0]
