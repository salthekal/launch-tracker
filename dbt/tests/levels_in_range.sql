select * from {{ ref('country_level') }} where level < 0 or level > 200
