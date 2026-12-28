-- The first month of fast growth, found by the same rule for every country
with x as (
    select country, role, geo, month, level,
        avg(level) over (partition by geo order by month rows between 12 preceding and 1 preceding) as before,
        lead(level) over (partition by geo order by month) as next_level,
        count(*) over (partition by geo order by month rows between 12 preceding and 1 preceding) as n
    from {{ ref('country_level') }}
)
select country, role, geo, min(month) as start_month from x
where n = 12 and level >= {{ var('jump') }} * before and next_level >= 2.5 * before
  and level >= case when role = 'closed' then {{ var('min_level_closed') }} else {{ var('min_level') }} end
group by 1, 2, 3
