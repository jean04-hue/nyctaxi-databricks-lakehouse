import os
import streamlit as st
import pandas as pd
from databricks import sql

# =====================================================================
# 1. CONFIGURAÇÃO VISUAL DA PÁGINA
# =====================================================================
st.set_page_config(
    page_title="Lakehouse NYC Taxi - Star Schema",
    page_icon="🚕",
    layout="wide"
)

st.title("🚕 Painel Analítico: Star Schema (NYC Taxi Lakehouse)")
st.markdown("Consultas analíticas cruzando **Tabela Fato** e **Dimensões** na **Camada Gold (Delta Lake)**.")

# =====================================================================
# 2. CREDENCIAIS DE CONEXÃO (Atualize com os dados da sua conta nova)
# =====================================================================
SERVER_HOSTNAME = "dbc-04e1faab-3349.cloud.databricks.com"
HTTP_PATH       = "/sql/1.0/warehouses/b54984948460d57e"
ACCESS_TOKEN    = os.getenv("DATABRICKS_TOKEN", "COLE_SEU_NOVO_TOKEN_AQUI")

@st.cache_data(ttl=600)
def consultar_star_schema(query: str) -> pd.DataFrame:
    with sql.connect(
        server_hostname=SERVER_HOSTNAME,
        http_path=HTTP_PATH,
        access_token=ACCESS_TOKEN
    ) as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(query)
            colunas = [desc[0] for desc in cursor.description]
            dados = cursor.fetchall()
            return pd.DataFrame(dados, columns=colunas)

# =====================================================================
# 3. CONSULTA ANALÍTICA (JOIN ENTRE FATO E DIMENSÕES)
# =====================================================================
query_estrela = """
SELECT 
    loc_emb.regiao_ny AS regiao_embarque,
    loc_emb.codigo_postal AS cep_embarque,
    tmp.tipo_dia,
    tmp.turno,
    tmp.hora,
    COUNT(*) AS total_corridas,
    ROUND(SUM(f.valor_corrida_usd), 2) AS faturamento_usd,
    ROUND(AVG(f.valor_corrida_usd), 2) AS ticket_medio_usd,
    ROUND(AVG(f.receita_por_km_usd), 2) AS receita_por_km_usd,
    ROUND(AVG(f.duracao_minutos), 1) AS duracao_media_min
FROM workspace.nyctaxi_lakehouse.gold_fato_corridas f
JOIN workspace.nyctaxi_lakehouse.gold_dim_localizacao loc_emb 
    ON f.sk_localizacao_embarque = loc_emb.sk_localizacao
JOIN workspace.nyctaxi_lakehouse.gold_dim_tempo tmp 
    ON f.sk_tempo = tmp.sk_tempo
GROUP BY 
    loc_emb.regiao_ny, 
    loc_emb.codigo_postal, 
    tmp.tipo_dia, 
    tmp.turno, 
    tmp.hora
"""

try:
    with st.spinner("Consultando Star Schema no Databricks SQL Warehouse..."):
        df_analitico = consultar_star_schema(query_estrela)

    # Barra lateral com filtros vindos das Tabelas Dimensão
    st.sidebar.header("🔍 Filtros Dimensionais")
    
    regioes = ["TODAS"] + sorted(df_analitico["regiao_embarque"].unique().tolist())
    regiao_sel = st.sidebar.selectbox("Região de Embarque (Dim Localização):", regioes)

    turnos = ["TODOS"] + sorted(df_analitico["turno"].unique().tolist())
    turno_sel = st.sidebar.selectbox("Turno do Dia (Dim Tempo):", turnos)

    # Aplicando os filtros
    df_filtrado = df_analitico.copy()
    if regiao_sel != "TODAS":
        df_filtrado = df_filtrado[df_filtrado["regiao_embarque"] == regiao_sel]
    if turno_sel != "TODOS":
        df_filtrado = df_filtrado[df_filtrado["turno"] == turno_sel]

    # Cartões de Métricas (KPIs)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total de Corridas", f"{df_filtrado['total_corridas'].sum():,}".replace(",", "."))
    col2.metric("Faturamento Total", f"$ {df_filtrado['faturamento_usd'].sum():,.2f}")
    col3.metric("Receita Média / Km", f"$ {df_filtrado['receita_por_km_usd'].mean():.2f}")
    col4.metric("Duração Média", f"{df_filtrado['duracao_media_min'].mean():.1f} min")

    st.divider()

    # Gráficos analíticos
    graf1, graf2 = st.columns(2)

    with graf1:
        st.subheader("🏙️ Faturamento por Região de Nova York")
        df_regiao = df_filtrado.groupby("regiao_embarque", as_index=False)["faturamento_usd"].sum()
        st.bar_chart(data=df_regiao, x="regiao_embarque", y="faturamento_usd", color="#0068C9")

    with graf2:
        st.subheader("⏰ Demanda por Hora do Dia")
        df_hora = df_filtrado.groupby("hora", as_index=False)["total_corridas"].sum()
        st.bar_chart(data=df_hora, x="hora", y="total_corridas", color="#F63366")

    st.subheader("📊 Visão Analítica Consolidada (Fato + Dimensões)")
    st.dataframe(df_filtrado, use_container_width=True, hide_index=True)

except Exception as erro:
    st.error(f"Erro ao conectar no Databricks. Verifique o Token, Hostname e HTTP Path.\nDetalhe: {erro}")