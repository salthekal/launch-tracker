select geo, cast(date as date) as month, cast(value as double) as value from {{ source('raw', 'country_months') }}
