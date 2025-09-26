from pyspark.sql import SparkSession
from pyspark.sql import functions as F

# Spark Session
spark = SparkSession.builder.appName("FoodItemsTransform").getOrCreate()

# Load JSON data
df = spark.read.json("sample_data.json")

print("=== Original Schema ===")
df.printSchema()

print("=== Original Data ===")
df.show(truncate=False)

# Step 1: Convert food_grain_qty from Kg → Ton (inside array of structs)
df_transformed = df.withColumn(
    "food_grains",
    F.expr("""
        TRANSFORM(
            food_grains,
            grain -> named_struct(
                'food_grain_stock_id', grain.food_grain_stock_id,
                'food_grain_name', grain.food_grain_name,
                'food_grain_qty', grain.food_grain_qty / 1000,   -- Kg to Ton
                'food_grain_price', grain.food_grain_price
            )
        )
    """)
)

print("=== After Conversion to Tons (Nested Array) ===")
df_transformed.show(truncate=False)

# Step 2: Flatten array into rows
df_flattened = df_transformed.withColumn("food_grain", F.explode("food_grains")) \
    .select(
        "warehouse_id",
        F.col("food_grain.food_grain_stock_id").alias("food_grain_stock_id"),
        F.col("food_grain.food_grain_name").alias("food_grain_name"),
        F.col("food_grain.food_grain_qty").alias("food_grain_qty_ton"),
        F.col("food_grain.food_grain_price").alias("food_grain_price")
    )

print("=== Flattened Data ===")
df_flattened.show(truncate=False)
