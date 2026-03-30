with src as (
    select *
    from {{ source('usgs', 'water_levels') }}
)

select
    site_no,
    site_name,
    cast(observed_at as timestamp) as observed_at,
    cast(gage_height_ft as double) as gage_height_ft,
    qualifier,
    usgs_timezone
from src
where gage_height_ft > -1000
  and gage_height_ft < 1000
