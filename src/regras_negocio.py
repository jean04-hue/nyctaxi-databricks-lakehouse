import pandas as pd

def limpar_dados_corridas(df: pd.DataFrame) -> pd.DataFrame:
    """Remove corridas com distância ou valor zerado/negativo e calcula receita por km."""
    df_limpo = df[
        (df["distancia_km"] > 0) & 
        (df["valor_corrida_usd"] > 0)
    ].copy()

    df_limpo["receita_por_km"] = (df_limpo["valor_corrida_usd"] / df_limpo["distancia_km"]).round(2)
    return df_limpo