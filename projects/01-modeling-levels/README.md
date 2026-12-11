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

_Coming next._

## Step 3: Physical model

_Coming next._