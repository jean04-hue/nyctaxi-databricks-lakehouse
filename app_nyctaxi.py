import os
import streamlit as st
import pandas as pd
from databricks import sql

# =====================================================================
# 1. CONFIGURAÇÃO DA PÁGINA WEB
# =====================================================================
st.set_page_config(page_title="Dashboard Táxis NY - Lakehouse", layout="wide")
st.title("🚕 Painel Analítico: Corridas de Táxi em Nova York")
st.markdown("Dados consumidos diretamente da **Camada Gold (Delta Lake)** no Databricks.")

# =====================================================================
# 2. CONEXÃO COM O DATABRICKS (Substitua pelos seus dados)
# =====================================================================
SERVER_HOSTNAME = "dbc-58ee475a-595e.cloud.databricks.com" # Ex: databricks.com
HTTP_PATH       = "/sql/1.0/warehouses/f5edf375448cf1bd"       # Ex: /sql/1.0/warehouses/abcdef12345
ACCESS_TOKEN    = os.getenv("DATABRICKS_TOKEN", "COLE_SEU_TOKEN_AQUI")

# O decorador @st.cache_data guarda os dados na memória por 10 minutos
# Evita que o site fique lento recarregando o banco a cada clique
@st.cache_data(ttl=600)
def carregar_dados_gold(query):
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
# 3. LEITURA DAS TABELAS GOLD E VISUALIZAÇÃO
# =====================================================================
try:
    df_cep = carregar_dados_gold("SELECT * FROM workspace.nyctaxi_lakehouse.gold_metricas_por_cep")
    df_hora = carregar_dados_gold("SELECT * FROM workspace.nyctaxi_lakehouse.gold_demanda_horaria")

    # Cartões de Métricas Gerais (KPIs) no topo
    col1, col2, col3 = st.columns(3)
    col1.metric("Total de Corridas Analisadas", f"{df_cep['total_corridas'].sum():,}")
    col2.metric("Faturamento Total (USD)", f"$ {df_cep['faturamento_total_usd'].sum():,.2f}")
    col3.metric("Ticket Médio Geral (USD)", f"$ {df_cep['ticket_medio_usd'].mean():.2f}")

    st.divider()

    # Gráficos lado a lado
    graf1, graf2 = st.columns(2)

    with graf1:
        st.subheader("📈 Demanda de Corridas por Hora do Dia")
        # Cria um gráfico de barras nativo do Streamlit
        st.bar_chart(data=df_hora, x="hora_do_dia", y="total_corridas")

    with graf2:
        st.subheader("🏆 Top 10 Regiões (CEP) por Faturamento")
        top_10_cep = df_cep.head(10)
        st.bar_chart(data=top_10_cep, x="cep_embarque", y="faturamento_total_usd")

    st.subheader("📋 Tabela Detalhada (Camada Gold)")
    st.dataframe(df_cep, use_container_width=True)

except Exception as e:
    st.error(f"Erro ao conectar no Databricks. Verifique suas credenciais: {e}")
