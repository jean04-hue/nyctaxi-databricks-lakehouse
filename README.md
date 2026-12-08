# 🚕 NYC Taxi Data Lakehouse | Databricks, Delta Lake & CI/CD

Pipeline completo de Engenharia de Dados (End-to-End) estruturado sob a **Arquitetura Medalhão**, aplicando boas práticas de governança, qualidade de dados, cargas incrementais e automação DataOps.

## 🏗️ Arquitetura e Fluxo de Dados

```text
[Dados Brutos (Parquet)] ➔ [Unity Catalog Volume] ➔ [Camada Bronze (Raw)] 
       ➔ [Camada Silver (Data Quality + MERGE ACID)] ➔ [Camada Gold (Analítico)] 
       ➔ [Databricks SQL Warehouse] ➔ [Data App (Streamlit)]
```

### 🛠️ Stack Tecnológica
* **Processamento & Storage:** Databricks, PySpark, Spark SQL, Delta Lake (ACID), Parquet, Unity Catalog.
* **Orquestração:** Databricks Workflows parametrizado com `dbutils.widgets` e agendamento (`Schedule`).
* **DataOps & CI/CD:** Git/GitHub, GitHub Actions (Linting com `Flake8` + Testes Unitários com `Pytest`), DevSecOps (*Secret Scanning*).
* **Visualização:** Streamlit & Databricks SQL Connector.

## 📂 Estrutura do Repositório
* `00_setup/`: Scripts SQL de criação de *Schemas* e *Volumes* gerenciados no Unity Catalog.
* `01_bronze/`: Ingestão fiel dos dados brutos com metadados de auditoria e filtro dinâmico por período (`AAAA-MM`).
* `02_silver/`: Padronização de tipos (*Schema Enforcement*), filtros de *Data Quality*, deduplicação e carga incremental via **`MERGE INTO` (Upsert)** utilizando *Deletion Vectors*.
* `03_gold/`: Modelagem analítica agregada (faturamento por região/CEP e demanda horária) pronta para consumo de BI.
* `tests/`: Testes unitários automatizados validando regras de negócio da camada Silver.
* `.github/workflows/`: Esteira de CI/CD executada automaticamente a cada `push` ou `pull_request` na branch `main`.
* `app_nyctaxi.py`: Dashboard interativo em Streamlit conectado diretamente à camada Gold.

## 🚀 Como Executar o Data App Localmente
1. Instale as dependências: `pip install streamlit databricks-sql-connector pandas`
2. Defina seu token de acesso: `export DATABRICKS_TOKEN="seu_token"`
3. Inicie o painel: `streamlit run app_nyctaxi.py`
