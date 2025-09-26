-- Convert food_grain_qty from Kg → Ton inside JSON array
-- Using OPENJSON to shred array

SELECT
    f.warehouse_id,
    JSON_VALUE(grain.value, '$.food_grain_stock_id') AS food_grain_stock_id,
    JSON_VALUE(grain.value, '$.food_grain_name') AS food_grain_name,
    CAST(JSON_VALUE(grain.value, '$.food_grain_qty') AS FLOAT) / 1000 AS food_grain_qty_ton,
    JSON_VALUE(grain.value, '$.food_grain_price') AS food_grain_price
FROM food_items f
CROSS APPLY OPENJSON(f.food_grains) AS grain;
