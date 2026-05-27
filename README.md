# Spotify Data Engineering + BI

Projeto end-to-end de Engenharia de Dados e BI para consumir dados do Spotify, tratar e persistir informações em PostgreSQL, modelar um warehouse dimensional com dbt e automatizar tudo com Airflow.

## Objetivo
Analisar músicas, artistas, álbuns, gêneros, danceability, energy, valence, BPM/tempo, tendências musicais e correlação entre atributos de áudio e popularidade.

## Stack
- Python 3.12+
- PostgreSQL
- Docker e Docker Compose
- Apache Airflow
- dbt
- Pandas
- SQLAlchemy
- Spotipy
- Power BI ou Metabase
- Git/GitHub

## Arquitetura
```mermaid
flowchart LR
    A[Spotify API] --> B[Airflow DAGs]
    B --> C[Raw JSON/CSV]
    C --> D[Python ETL]
    D --> E[PostgreSQL Staging]
    E --> F[dbt Staging Models]
    F --> G[Warehouse Dimensionado]
    G --> H[Power BI / Metabase]
```

## Estrutura do projeto
- `airflow/`: DAGs, logs e dependências do Airflow.
- `app/`: extração, transformação, carga, configurações e utilitários.
- `data/`: camadas raw, staging e processed.
- `dbt/`: modelos staging, marts, seeds, snapshots e testes.
- `sql/`: scripts iniciais de schema e DDL.
- `docs/`: documentação técnica e de pipeline.
- `tests/`: validações do pipeline Python.

## Como executar
1. Copie `.env.example` para `.env` e preencha `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET` e `SPOTIFY_REDIRECT_URI`.
2. Suba os serviços com `docker compose up -d --build`.
3. Inicialize o Airflow com o serviço `airflow-init`.
4. Rode o app com `docker compose run --rm app python -m app.main run-all`.
5. Execute dbt com `docker compose run --rm dbt dbt run --profiles-dir /usr/app/dbt`.

## Variáveis de ambiente
- `SPOTIFY_CLIENT_ID`
- `SPOTIFY_CLIENT_SECRET`
- `SPOTIFY_REDIRECT_URI`
- `POSTGRES_HOST`
- `POSTGRES_PORT`
- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `DATABASE_URL`
- `APP_LOG_LEVEL`
- `RAW_DATA_DIR`
- `STAGING_DATA_DIR`
- `PROCESSED_DATA_DIR`

## Dashboards sugeridos
- Top 10 artistas por popularidade e seguidores
- Top músicas por popularidade e tempo de reprodução
- Distribuição de gêneros por artista e playlist
- Relação entre danceability, energy, valence e popularidade
- Evolução temporal de lançamentos e adições em playlists
- Análise de BPM por faixa etária musical

## Roadmap futuro
- Ingestão incremental com checkpoints de `playlist_snapshot_id`
- Orquestração de cargas incrementais no dbt
- Camada de qualidade com Great Expectations ou Soda
- Dashboard final com publicação automatizada
- Observabilidade com logs centralizados e métricas de execução
- CI/CD com testes, lint e build dos containers
