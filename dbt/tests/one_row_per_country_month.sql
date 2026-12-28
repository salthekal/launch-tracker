select geo, month, count(*) from {{ ref('stg_country_months') }} group by 1, 2 having count(*) > 1
