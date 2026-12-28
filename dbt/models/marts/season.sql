-- The normal month pattern, from five countries where the marketplace has been open since 2018 or before
with around as (
    select geo, month, level,
        (avg(level) over (partition by geo order by month rows between 5 preceding and 6 following)
       + avg(level) over (partition by geo order by month rows between 6 preceding and 5 following)) / 2 as year_average
    from {{ ref('country_level') }} where geo in ('FR', 'LT', 'PL', 'CZ', 'BE')
), by_country as (
    select geo, extract(month from month) as month_number, median(level / year_average) as factor
    from around where month between '2022-01-01' and '2026-03-01' group by 1, 2
), typical as (select month_number, median(factor) as factor from by_country group by 1)
select cast(month_number as integer) as month_number, factor / avg(factor) over () as factor from typical
