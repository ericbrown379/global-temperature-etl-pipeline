{{ config(materialized='table') }}

with src as (

    -- Raw source table in BigQuery (loaded by your Prefect ETL)
    select
        region,
        country,
        state,
        city,
        date,
        avgtemperature
    from {{ source('global_temperature', 'city_temperature') }}

),

clean as (

    select
        region,
        country,

        -- state can be missing for many countries; keep as NULL
        nullif(trim(cast(state as string)), '') as state,

        city,

        -- Ensure date is a proper DATE (your raw might already be DATE; this is safe)
        cast(date as date) as date,

        -- Keep temperature numeric
        cast(avgtemperature as float64) as avgtemperature

    from src
    where avgtemperature is not null
)

select
    region,
    country,
    state,
    city,
    date,

    extract(year from date)  as year,
    extract(month from date) as month,
    extract(day from date)   as day,

    avgtemperature,

    {{ temperature_band('avgtemperature') }} as temperature_band,
    {{ season_from_month('extract(month from date)') }} as season,

    case
        when extract(year from date) between 1990 and 1999 then '1990s'
        when extract(year from date) between 2000 and 2009 then '2000s'
        when extract(year from date) between 2010 and 2019 then '2010s'
        when extract(year from date) between 2020 and 2029 then '2020s'
        else cast(floor(extract(year from date) / 10) * 10 as string) || 's'
    end as decade

from clean