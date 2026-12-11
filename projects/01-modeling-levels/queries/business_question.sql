-- Business question: which type combinations give the highest base-stat totals?

with stat_totals as (
    -- one row per Pokemon: the sum of its six base stats
    select pokemon_id, sum(base_stat) as base_stat_total
    from p01_pokemon.pokemon_stat
    group by pokemon_id
),

type_combos as (
    -- one row per Pokemon: turn its 1-2 type rows into two columns
    select
        pt.pokemon_id,
        max(t.name) filter (where pt.slot = 1) as primary_type,
        coalesce(max(t.name) filter (where pt.slot = 2), '-') as secondary_type
    from p01_pokemon.pokemon_type as pt
    join p01_pokemon.type as t on t.id = pt.type_id
    group by pt.pokemon_id
)

select
    tc.primary_type,
    tc.secondary_type,
    count(*) as pokemon_count,
    round(avg(st.base_stat_total)) as avg_base_stat_total,
    max(st.base_stat_total) as max_base_stat_total
from type_combos as tc
join stat_totals as st using (pokemon_id)
group by tc.primary_type, tc.secondary_type
order by avg_base_stat_total desc
limit 10;