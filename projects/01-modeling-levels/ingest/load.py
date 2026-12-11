"""Load generation-1 Pokemon from PokeAPI into the p01_pokemon schema."""

import time

import psycopg
import requests

BASE_URL = "https://pokeapi.co/api/v2"
DSN = "postgresql://odm:odm@localhost:5433/data_modeling"
GENERATION_ID = 1
PAUSE_SECONDS = 0.1  # be polite to a free, shared API

session = requests.Session()
session.headers["User-Agent"] = "open-data-modeling (learning project)"


def get(path):
    """GET a PokeAPI path (or full URL) and return the JSON as Python objects."""
    url = path if path.startswith("http") else f"{BASE_URL}/{path}"
    response = session.get(url, timeout=30)
    response.raise_for_status()  # stop with an error on 4xx/5xx instead of continuing silently
    time.sleep(PAUSE_SECONDS)
    return response.json()


def id_from_url(url):
    """'https://pokeapi.co/api/v2/type/13/' -> 13"""
    return int(url.rstrip("/").split("/")[-1])


# ---------------------------------------------------------------- EXTRACT
def extract():
    generation = get(f"generation/{GENERATION_ID}")
    types = get("type?limit=100")["results"]
    stats = get("stat?limit=100")["results"]

    species_ids = sorted(id_from_url(s["url"]) for s in generation["pokemon_species"])
    pokemon = []
    for i, species_id in enumerate(species_ids, start=1):
        pokemon.append(get(f"pokemon/{species_id}"))
        if i % 25 == 0 or i == len(species_ids):
            print(f"  fetched {i}/{len(species_ids)} pokemon")
    return generation, types, stats, pokemon


# -------------------------------------------------------------- TRANSFORM
def transform(generation, types, stats, pokemon):
    rows = {
        "generation": [
            (generation["id"], generation["name"], generation["main_region"]["name"])
        ],
        "type": [(id_from_url(t["url"]), t["name"]) for t in types],
        "stat": [(id_from_url(s["url"]), s["name"]) for s in stats],
        "pokemon": [],
        "pokemon_type": [],
        "pokemon_ability": [],
        "pokemon_stat": [],
    }
    abilities = {}  # id -> name, collected from all pokemon (deduplicated)

    for p in pokemon:
        rows["pokemon"].append((p["id"], p["name"], p["height"], p["weight"], GENERATION_ID))
        for t in p["types"]:
            rows["pokemon_type"].append((p["id"], id_from_url(t["type"]["url"]), t["slot"]))
        for a in p["abilities"]:
            ability_id = id_from_url(a["ability"]["url"])
            abilities[ability_id] = a["ability"]["name"]
            rows["pokemon_ability"].append((p["id"], ability_id, a["is_hidden"], a["slot"]))
        for s in p["stats"]:
            rows["pokemon_stat"].append((p["id"], id_from_url(s["stat"]["url"]), s["base_stat"]))

    rows["ability"] = sorted(abilities.items())
    return rows


# ------------------------------------------------------------------- LOAD
# Parents first, then children: foreign keys require this order.
UPSERTS = [
    ("generation", """
        insert into p01_pokemon.generation (id, name, region) values (%s, %s, %s)
        on conflict (id) do update set name = excluded.name, region = excluded.region"""),
    ("type", """
        insert into p01_pokemon.type (id, name) values (%s, %s)
        on conflict (id) do update set name = excluded.name"""),
    ("stat", """
        insert into p01_pokemon.stat (id, name) values (%s, %s)
        on conflict (id) do update set name = excluded.name"""),
    ("ability", """
        insert into p01_pokemon.ability (id, name) values (%s, %s)
        on conflict (id) do update set name = excluded.name"""),
    ("pokemon", """
        insert into p01_pokemon.pokemon (id, name, height, weight, generation_id)
        values (%s, %s, %s, %s, %s)
        on conflict (id) do update set name = excluded.name, height = excluded.height,
            weight = excluded.weight, generation_id = excluded.generation_id"""),
    ("pokemon_type", """
        insert into p01_pokemon.pokemon_type (pokemon_id, type_id, slot) values (%s, %s, %s)
        on conflict (pokemon_id, type_id) do update set slot = excluded.slot"""),
    ("pokemon_ability", """
        insert into p01_pokemon.pokemon_ability (pokemon_id, ability_id, is_hidden, slot)
        values (%s, %s, %s, %s)
        on conflict (pokemon_id, ability_id) do update
            set is_hidden = excluded.is_hidden, slot = excluded.slot"""),
    ("pokemon_stat", """
        insert into p01_pokemon.pokemon_stat (pokemon_id, stat_id, base_stat) values (%s, %s, %s)
        on conflict (pokemon_id, stat_id) do update set base_stat = excluded.base_stat"""),
]


def load(rows):
    # One transaction: either everything is saved, or nothing is.
    with psycopg.connect(DSN) as conn, conn.cursor() as cur:
        for table, sql in UPSERTS:
            cur.executemany(sql, rows[table])
            print(f"  loaded {len(rows[table]):>4} rows into {table}")


if __name__ == "__main__":
    print("Extract...")
    raw = extract()
    print("Transform...")
    rows = transform(*raw)
    print("Load...")
    load(rows)
    print("Done.")