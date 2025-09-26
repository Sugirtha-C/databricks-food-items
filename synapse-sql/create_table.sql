-- Create table with array-like struct using NVARCHAR(MAX) JSON in Synapse
-- Synapse does not support array<struct> directly, so we use JSON storage

CREATE TABLE food_items (
    warehouse_id INT,
    food_grains NVARCHAR(MAX)  -- store array of structs as JSON
);
