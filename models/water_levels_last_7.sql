with src as (
    select *
    from {{ source('usgs', 'water_levels') }}
    where observed_at >= cast(current_timestamp as timestamp) - interval '7 days'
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
