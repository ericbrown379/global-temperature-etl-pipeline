{% macro temperature_band(temp_col) -%}
  case
    when {{ temp_col }} < 32 then 'Freezing'
    when {{ temp_col }} between 32 and 59 then 'Cold'
    when {{ temp_col }} between 60 and 79 then 'Warm'
    else 'Hot'
  end
{%- endmacro %}


{% macro season_from_month(month_expr) -%}
  case
    when {{ month_expr }} in (12, 1, 2) then 'Winter'
    when {{ month_expr }} in (3, 4, 5) then 'Spring'
    when {{ month_expr }} in (6, 7, 8) then 'Summer'
    else 'Fall'
  end
{%- endmacro %}