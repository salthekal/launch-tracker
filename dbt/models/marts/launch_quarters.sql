-- Every launch in 3-month steps. The base is months 5 to 7, where the US is in October to December 2026
with q as (
    select geo, country, role, start_month, cast(floor((month_number - 5) / 3.0) as integer) as quarters_after_base,
        avg(level) as level, avg(level_adjusted) as level_adjusted, count(*) as months
    from {{ ref('launch_curve') }} where month_number >= 5 group by 1, 2, 3, 4, 5
)
select q.*, 5 + 3 * q.quarters_after_base as first_month_number, b.level as base_level,
    q.level / b.level as growth, q.level_adjusted / b.level_adjusted as growth_adjusted
from q join q b on b.geo = q.geo and b.quarters_after_base = 0
where q.months = 3
