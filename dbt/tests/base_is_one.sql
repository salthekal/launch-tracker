select * from {{ ref('launch_quarters') }} where quarters_after_base = 0 and abs(growth - 1) > 0.000001
