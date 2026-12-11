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

_Coming next._