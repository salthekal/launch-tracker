select s.country, s.role, s.geo, s.start_month, l.month,
    cast(date_diff('month', s.start_month, l.month) + 1 as integer) as month_number,
    l.level, l.level / f.factor as level_adjusted
from {{ ref('launch_start') }} s
join {{ ref('country_level') }} l on l.geo = s.geo and l.month >= s.start_month
join {{ ref('season') }} f on f.month_number = extract(month from l.month)
