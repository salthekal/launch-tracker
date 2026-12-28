select replace(geo, 'US-', '') as area, cast(date as date) as week, cast(value as double) as value from {{ source('raw', 'us_weeks') }}
