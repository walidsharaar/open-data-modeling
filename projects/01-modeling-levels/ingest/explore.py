import requests

BASE_URL = "https://pokeapi.co/api/v2"

# 1. Request: ask the API for one Pokemon
response = requests.get(f"{BASE_URL}/pokemon/pikachu", timeout=30)

# 2. Status code: 200 means OK
print("Status:", response.status_code)

# 3. Response body: JSON becomes a Python dictionary
data = response.json()
print("Type of data:", type(data))
print("Top-level keys:", list(data.keys()))

# Single values (attributes): read them directly
print("Name:", data["name"], "| Height:", data["height"], "| Weight:", data["weight"])

# Lists (relationships): loop over them
for t in data["types"]:
    print("Type:", t["type"]["name"], "in slot", t["slot"])

for a in data["abilities"]:
    print("Ability:", a["ability"]["name"], "| hidden:", a["is_hidden"])

for s in data["stats"]:
    print("Stat:", s["stat"]["name"], "=", s["base_stat"])