-- Project 01: physical model in PostgreSQL 16
-- Each project gets its own schema, so projects never clash.
drop schema if exists p01_pokemon cascade;
create schema p01_pokemon;
set search_path to p01_pokemon;

-- ---------- Entities ----------

create table generation (
    id      integer primary key,           -- surrogate key from PokeAPI
    name    text not null unique,          -- natural key, still unique
    region  text not null
);

create table pokemon (
    id             integer primary key,
    name           text    not null unique,
    height         integer not null check (height > 0),   -- decimetres
    weight         integer not null check (weight > 0),   -- hectograms
    generation_id  integer not null
        references generation (id) on delete restrict       -- decision 1
);

create table type (
    id    integer primary key,
    name  text not null unique
);

create table ability (
    id      integer primary key,
    name    text not null unique,
    effect  text
);

create table stat (
    id    integer primary key,
    name  text not null unique
);

create table move (
    id        integer primary key,
    name      text not null unique,
    power     integer check (power >= 0),                     -- null: status moves have no power
    accuracy  integer check (accuracy between 0 and 100),
    type_id   integer not null references type (id) on delete restrict
);

-- ---------- Junction tables (many-to-many) ----------

create table pokemon_ability (
    pokemon_id  integer not null references pokemon (id) on delete cascade,   -- decision 2
    ability_id  integer not null references ability (id) on delete restrict, -- decision 3
    is_hidden   boolean not null,
    slot        integer not null check (slot between 1 and 3),
    primary key (pokemon_id, ability_id)
);

create table pokemon_stat (
    pokemon_id  integer not null references pokemon (id) on delete cascade,
    stat_id     integer not null references stat (id) on delete restrict,
    base_stat   integer not null check (base_stat between 1 and 255),
    primary key (pokemon_id, stat_id)
);

create table pokemon_move (
    pokemon_id     integer not null references pokemon (id) on delete cascade,
    move_id        integer not null references move (id) on delete restrict,
    learn_method   text    not null,
    level_learned  integer check (level_learned >= 0),   -- null unless learned by level-up
    primary key (pokemon_id, move_id, learn_method)
);

-- pokemon_type

create table pokemon_type (
    pokemon_id  integer not null references pokemon (id) on delete cascade,  -- a detail of the Pokémon
    type_id     integer not null references type (id) on delete restrict,   -- protect shared reference data
    slot        integer not null check (slot in (1, 2)),                   -- 1 = primary, 2 = secondary
    primary key (pokemon_id, type_id),
    unique (pokemon_id, slot)                                              -- one type per slot
);