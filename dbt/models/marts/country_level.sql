-- Puts every country on one scale: 100 = France in November and December 2026
with last_months as (
    select geo, avg(value) as value_now from {{ ref('stg_country_months') }} where month >= '2026-11-01' group by 1
)
select c.country, c.role, m.geo, m.month, m.value, m.value / l.value_now * c.search_index as level
from {{ ref('stg_country_months') }} m
join last_months l on l.geo = m.geo
join {{ ref('countries') }} c on c.geo = m.geo
