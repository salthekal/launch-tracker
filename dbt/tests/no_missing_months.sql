select geo, count(*) from {{ ref('stg_country_months') }} group by 1 having count(*) <> 108
