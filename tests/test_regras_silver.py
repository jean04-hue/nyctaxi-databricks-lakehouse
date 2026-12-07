import pandas as pd

def aplicar_regras_qualidade(df: pd.DataFrame) -> pd.DataFrame:
    df_limpo = df[
        (df["distancia_milhas"] > 0) & 
        (df["valor_corrida_usd"] > 0)
    ].copy()
    return df_limpo

def test_deve_remover_corridas_invalidas():
    dados_teste = pd.DataFrame({
        "distancia_milhas": [5.2, 0.0, 3.1],
        "valor_corrida_usd": [18.50, 10.00, -5.00]
    })
    
    resultado = aplicar_regras_qualidade(dados_teste)
    
    assert len(resultado) == 1
    assert resultado.iloc[0]["valor_corrida_usd"] == 18.50
