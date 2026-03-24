with src as (
    select *
    from {{ source('usgs', 'water_levels') }}
    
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
