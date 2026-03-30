with src as (
    select *
    from {{ ref('water_levels_clean') }}
    where observed_at >= cast(current_timestamp as timestamp) - interval '60 days'
)

select
    site_no,
    site_name,
    observed_at,
    gage_height_ft,
    qualifier,
    usgs_timezone
from src
order by observed_at
