-- Every US state on one scale: 100 = West Virginia, 22 November to 26 December 2026
with now as (select area, avg(value) as value_now from {{ ref('stg_us_weeks') }} where week >= '2026-11-22' group by 1)
select s.state_code, s.state, s.population, s.median_income, w.week, w.value / n.value_now * s.search_index as level
from {{ ref('stg_us_weeks') }} w join now n on n.area = w.area join {{ ref('us_states') }} s on s.state_code = w.area
