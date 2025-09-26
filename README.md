
# Databricks + Synapse Food Items Project

### Objective

This project demonstrates how to handle **nested arrays of structs** in real-world data engineering pipelines.
Use case: converting **food grain quantities from Kg → Tons** and flattening the nested data for reporting.

---

## Project Structure

```
databricks-food-items/
 ├── data/
 │    └── sample_data.json
 │
 ├── spark/
 │    └── transform_flatten_food_items.py
 │
 ├── synapse-sql/
 │    ├── create_table.sql
 │    ├── transform_to_tons.sql
 │    └── flatten_array.sql
 │
 └── README.md
```

---

## Dataset

File: `data/sample_data.json`

```json
[
  {
    "warehouse_id": 101,
    "food_grains": [
      { "food_grain_stock_id": 1, "food_grain_name": "Wheat",  "food_grain_qty": 1250.0, "food_grain_price": 32.5 },
      { "food_grain_stock_id": 2, "food_grain_name": "Rice",   "food_grain_qty": 850.0,  "food_grain_price": 40.0 },
      { "food_grain_stock_id": 3, "food_grain_name": "Barley", "food_grain_qty": 600.0,  "food_grain_price": 28.0 }
    ]
  },
  {
    "warehouse_id": 102,
    "food_grains": [
      { "food_grain_stock_id": 4, "food_grain_name": "Corn", "food_grain_qty": 3000.0, "food_grain_price": 25.0 }
    ]
  }
]
```

Schema:

* `warehouse_id` → INT
* `food_grains` → Array of Structs

  * `food_grain_stock_id` (int)
  * `food_grain_name` (string)
  * `food_grain_qty` (double, in Kg)
  * `food_grain_price` (double)

---

## Spark Implementation (Databricks)

Script: `spark/transform_flatten_food_items.py`

**Steps:**

1. Load JSON data into a DataFrame.
2. Use `TRANSFORM()` to convert **Kg → Ton** inside the array of structs.
3. Use `EXPLODE()` to flatten the array into rows.

**Example Output:**

| warehouse_id | food_grain_stock_id | food_grain_name | food_grain_qty_ton | food_grain_price |
| ------------ | ------------------- | --------------- | ------------------ | ---------------- |
| 101          | 1                   | Wheat           | 1.25               | 32.5             |
| 101          | 2                   | Rice            | 0.85               | 40.0             |
| 101          | 3                   | Barley          | 0.60               | 28.0             |
| 102          | 4                   | Corn            | 3.00               | 25.0             |

---

## 🏗️ Synapse SQL Implementation

Folder: `synapse-sql/`

*Below are SQL snippets — full code is in [`/synapse-sql`](synapse-sql)*  

Since Synapse does not support `array<struct>` directly, we store `food_grains` as **JSON** and then parse with `OPENJSON`.

1. **Create Table** (`create_table.sql`)

   ```sql
   CREATE TABLE food_items (
       warehouse_id INT,
       food_grains NVARCHAR(MAX)  -- store array of structs as JSON
   );
   ```

2. **Transform Kg → Ton** (`transform_to_tons.sql`)

   ```sql
   SELECT
       f.warehouse_id,
       JSON_VALUE(grain.value, '$.food_grain_stock_id') AS food_grain_stock_id,
       JSON_VALUE(grain.value, '$.food_grain_name') AS food_grain_name,
       CAST(JSON_VALUE(grain.value, '$.food_grain_qty') AS FLOAT) / 1000 AS food_grain_qty_ton,
       JSON_VALUE(grain.value, '$.food_grain_price') AS food_grain_price
   FROM food_items f
   CROSS APPLY OPENJSON(f.food_grains) AS grain;
   ```

3. **Flatten Array** (`flatten_array.sql`)
   Same query as above → converts nested JSON array into rows.

---

## Notes on Synapse Implementation
- These SQL examples use **Synapse-specific functions** such as `OPENJSON` and `CTAS`.  
- The logic was structured and validated offline using JSON parsing in standard SQL environments (Postgres/Databricks).  
- In a real Synapse workspace, these queries would be executed via **Synapse Studio** (browser editor) or **Azure Data Studio** against a dedicated SQL pool.  
- Persisting results would typically use **CTAS (CREATE TABLE AS SELECT)** with an appropriate distribution strategy (`ROUND_ROBIN`, `HASH`, or `REPLICATE`).  
- This ensures the repo demonstrates **awareness of Synapse patterns** even if no paid environment was used.  

---

## Skills Demonstrated

* **PySpark / Databricks**:

  * Working with arrays & structs
  * `TRANSFORM` for nested updates
  * `EXPLODE` for flattening

* **Azure Synapse SQL**:

  * Using JSON to store semi-structured data
  * Parsing arrays with `OPENJSON`
  * Transforming and flattening nested structures
   
* **Data Engineering Practices**:

  * Handling nested/semi-structured data
  * Unit conversions and data normalization
  * Preparing data for downstream analytics

---