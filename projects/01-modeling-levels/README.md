# 01 · Conceptual, logical and physical modeling

> Level 1 (Foundations) · Sector: Gaming · Status: in progress

## Scenario

PixelForge Studio is designing the database for a creature-battle game. Designers, analysts and database engineers must agree on the model before anything is built.

## Business question

> Which creature type combinations give the highest base-stat totals, so designers can rebalance the game?

## Data source

| API | Base URL | Authentication |
|---|---|---|
| PokeAPI | https://pokeapi.co/api/v2/ | none |

## Step 1: Conceptual model

**Entities:** Pokemon, Type, Ability, Move, Generation

```mermaid
erDiagram
    GENERATION ||--o{ POKEMON : introduces
    POKEMON }o--o{ TYPE : has
    POKEMON }o--o{ ABILITY : has
    POKEMON }o--o{ MOVE : learns
```

| Relationship | Cardinality | Facts that belong to the relationship |
|---|---|---|
| Generation – Pokemon | one-to-many | — |
| Pokemon – Type | many-to-many | slot (primary or secondary type) |
| Pokemon – Ability | many-to-many | is_hidden, slot |
| Pokemon – Move | many-to-many | learn method, level learned |

**Rule learned:** put each fact where it depends on the whole key. `height` depends on the Pokemon alone, `is_hidden` on the Pokemon–ability pair.

## Step 2: Logical model

Entities get attributes and keys. Many-to-many relationships become junction tables with composite primary keys.

```mermaid
erDiagram
    GENERATION ||--o{ POKEMON : introduces
    POKEMON ||--o{ POKEMON_TYPE : has
    TYPE ||--o{ POKEMON_TYPE : "assigned to"
    POKEMON ||--o{ POKEMON_ABILITY : has
    ABILITY ||--o{ POKEMON_ABILITY : "belongs to"
    POKEMON ||--o{ POKEMON_STAT : has
    STAT ||--o{ POKEMON_STAT : measures
    POKEMON ||--o{ POKEMON_MOVE : learns
    MOVE ||--o{ POKEMON_MOVE : "learned by"
    TYPE ||--o{ MOVE : "type of"

    GENERATION { int id PK
        text name
        text region }
    POKEMON { int id PK
        text name UK
        int height
        int weight
        int generation_id FK }
    TYPE { int id PK
        text name UK }
    ABILITY { int id PK
        text name UK
        text effect }
    STAT { int id PK
        text name UK }
    MOVE { int id PK
        text name UK
        int power
        int accuracy
        int type_id FK }
    POKEMON_TYPE { int pokemon_id PK, FK
        int type_id PK, FK
        int slot }
    POKEMON_ABILITY { int pokemon_id PK, FK
        int ability_id PK, FK
        bool is_hidden
        int slot }
    POKEMON_STAT { int pokemon_id PK, FK
        int stat_id PK, FK
        int base_stat }
    POKEMON_MOVE { int pokemon_id PK, FK
        int move_id PK, FK
        text learn_method PK
        int level_learned }
```

**Design decisions**

| Decision | Why | Alternative |
|---|---|---|
| Surrogate `id` as primary key | Stable, unique by design, fast joins | Natural key `name`: can change or be translated |
| Natural key `name` kept with a unique constraint | Still blocks duplicates | — |
| Composite keys on junction tables | The pair is the identity; duplicates are impossible | Separate `id` plus a unique constraint |
| `POKEMON_STAT` added | Needed to answer the business question | — |

## Step 3: Physical model

PostgreSQL 16, schema `p01_pokemon`: see [`sql/01_create_tables.sql`](sql/01_create_tables.sql).

| Physical decision | Why |
|---|---|
| `not null` and `check` constraints | Business rules enforced by the database (e.g. base stat 1–255, at most two types) |
| `on delete restrict` on reference data | Deleting a shared type, ability or generation by mistake is blocked |
| `on delete cascade` on junction rows | Facts about a Pokémon disappear with the Pokémon, so there are no orphans |
| `unique (pokemon_id, slot)` on `pokemon_type` | One primary and one secondary type at most |

## Pipeline

1. **Extract:** [`ingest/load.py`](ingest/load.py) calls PokeAPI: generation 1, types, stats and 151 Pokémon (about 155 polite requests)
2. **Transform:** nested JSON lists become rows for the junction tables
3. **Load:** upserts in one transaction, parents before children; safe to rerun (idempotent)

Validated row counts: 151 Pokémon, 906 stat rows (151 × 6), 218 type rows (67 dual-type Pokémon).

## How to run

```powershell
docker compose up -d
Get-Content projects\01-modeling-levels\sql\01_create_tables.sql | docker exec -i odm-postgres psql -U odm -d data_modeling -v ON_ERROR_STOP=1
python projects\01-modeling-levels\ingest\load.py
Get-Content projects\01-modeling-levels\queries\business_question.sql | docker exec -i odm-postgres psql -U odm -d data_modeling -P pager=off
```

## Answer

Top combinations by average base-stat total (generation 1), from [`queries/business_question.sql`](queries/business_question.sql):

| Primary | Secondary | Pokémon | Avg total | Max total |
|---|---|---|---|---|
| dragon | flying | 1 | 600 | 600 |
| ice | flying | 1 | 580 | 580 |
| electric | flying | 1 | 580 | 580 |
| fire | flying | 2 | 557 | 580 |
| water | ice | 3 | 512 | 535 |
| psychic | – | 7 | 472 | 680 |

**Interpretation:** the top rows are single legendary Pokémon (Articuno, Zapdos, Moltres) or a single Pokémon (Dragonite), so they are not evidence that a type combination is overpowered. Combinations with at least 3 Pokémon (e.g. water/ice) are a better basis for rebalancing.

## Limitations and next steps

- Only generation 1 is loaded; `move` is modeled but not loaded yet.
- Legendary Pokémon distort averages. Adding `is_legendary` (from the `pokemon-species` endpoint) would let designers exclude them, which is a model change driven by the business question.