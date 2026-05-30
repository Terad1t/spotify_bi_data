# Spotify Data Engineering + BI

Projeto end-to-end de Engenharia de Dados e BI para consumir dados do Spotify, tratar e persistir informações em PostgreSQL, modelar um warehouse dimensional com dbt e automatizar tudo com Airflow.

## Objetivo
Analisar músicas, artistas, álbuns, gêneros, danceability, energy, valence, BPM/tempo, tendências musicais e correlação entre atributos de áudio e popularidade.

## Onde os dados entram
Os dados entram pela Spotify API. O ponto de ingestao principal esta em [app/extract/spotify_extractor.py](app/extract/spotify_extractor.py), chamado pela DAG [airflow/dags/extract_spotify_data.py](airflow/dags/extract_spotify_data.py) e tambem pelo CLI em [app/main.py](app/main.py).

O fluxo fica assim:
- Extração grava o bruto em `data/raw`
- Transformação gera o payload curado em `data/processed`
- Carga escreve as tabelas `staging` e `warehouse` no PostgreSQL
- dbt le os dados de `staging` e publica as camadas analiticas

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
    E --> F[dbt Sources + Staging Models]
    F --> G[Warehouse Dimensionado]
    G --> H[Power BI / Metabase]
```

## Orquestracao
- [airflow/dags/extract_spotify_data.py](airflow/dags/extract_spotify_data.py): extrai playlists, tracks, artistas, albuns e audio features da Spotify API.
- [airflow/dags/transform_spotify_data.py](airflow/dags/transform_spotify_data.py): transforma o payload bruto em dados curados.
- [airflow/dags/load_data_warehouse.py](airflow/dags/load_data_warehouse.py): carrega `staging` e `warehouse` no PostgreSQL.
- [airflow/dags/run_dbt_models.py](airflow/dags/run_dbt_models.py): executa `dbt run`, `dbt test` e `dbt docs generate` apos a carga.

Horario padrao dos DAGs:
- `02:00` - extract
- `02:30` - transform
- `03:00` - load
- `03:30` - dbt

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
2. Suba um PostgreSQL local e crie os bancos `airflow` e `spotify_dw`.
3. Aplique os scripts de schema em `sql/001_create_schemas.sql` e `sql/002_create_warehouse_tables.sql` no banco `spotify_dw`.
4. Suba a stack com `docker compose up -d --build`.
5. Abra o Airflow em `http://localhost:8080` com `admin / admin`.
6. Para executar tudo localmente sem depender do schedule, use `docker compose run --rm app python -m app.main run-all`.
7. Para rodar por etapas, use `extract`, `transform`, `load` e depois `dbt`.
8. Se preferir o Airflow, dispare os DAGs na ordem de dependencias: `extract_spotify_data` -> `transform_spotify_data` -> `load_data_warehouse` -> `run_dbt_models`.

Comandos uteis:
- `docker compose run --rm app python -m app.main extract`
- `docker compose run --rm app python -m app.main transform`
- `docker compose run --rm app python -m app.main load`
- `docker compose run --rm dbt dbt run --profiles-dir /usr/app/dbt`
- `docker compose run --rm dbt dbt test --profiles-dir /usr/app/dbt`
- `docker compose run --rm dbt dbt docs generate --profiles-dir /usr/app/dbt`

Observacao:
- Dentro dos containers, o projeto aponta para `host.docker.internal`.
- Se voce rodar a aplicacao fora do Docker, use `localhost` no `.env`.
- Nao use `http://127.0.0.1:8080/callback` para o Spotify, porque a porta 8080 e do Airflow.
- Para o callback do Spotify, use `http://127.0.0.1:8888/callback`.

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
