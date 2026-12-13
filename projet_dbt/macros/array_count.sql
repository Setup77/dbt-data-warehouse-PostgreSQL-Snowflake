{% macro array_count(col) %}
{% if target.type == 'snowflake' %}
    case when {{ col }} is null or trim({{ col }}) in ('', '{}') then 0
         else array_size(split(trim({{ col }}, '{}'), ',')) end
{% else %}
    coalesce(cardinality({{ col }}), 0)
{% endif %}
{% endmacro %}