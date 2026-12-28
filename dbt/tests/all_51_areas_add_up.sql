select count(*) from {{ ref('state_summary') }} having count(*) <> 51 or abs(sum(share_of_us) - 1) > 0.000001
