import pandas as pd
from src.regras_negocio import limpar_dados_corridas

def test_deve_limpar_corridas_invalidas_e_calcular_receita():
    # Dados de teste: 1 corrida válida (10 km, $25) e 2 inválidas
    dados_entrada = pd.DataFrame({
        "distancia_km": [10.0, 0.0, 5.0],
        "valor_corrida_usd": [25.00, 15.00, -10.00]
    })
    
    resultado = limpar_dados_corridas(dados_entrada)
    
    # Validações rigorosas do CI
    assert len(resultado) == 1, "Deveria sobrar apenas 1 corrida válida"
    assert resultado.iloc[0]["receita_por_km"] == 2.50, "Cálculo de receita por km incorreto"
