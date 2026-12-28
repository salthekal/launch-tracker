with p as (
    select state_code, state, population, median_income,
        avg(case when week between '2026-02-01' and '2026-03-22' then level end) as level_start,
        avg(case when week >= '2026-11-22' then level end) as level_now
    from {{ ref('state_level') }} group by 1, 2, 3, 4
), us as (select sum(level_now * population) / sum(population) as us_level, sum(level_now * population) as us_total from p)
select p.*, us.us_level, rank() over (order by level_start desc) as rank_start, rank() over (order by level_now desc) as rank_now,
    level_now * population / us_total as share_of_us,
    greatest(0, us.us_level - level_now) * population / us_total as gain_if_average
from p cross join us
