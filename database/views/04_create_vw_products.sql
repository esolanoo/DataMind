IF DB_NAME() <> 'datamind_olist'
    THROW 50001, 'Selecciona la base de datos datamind_olist antes de ejecutar.', 1;
GO

IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'analytics')
    EXEC('CREATE SCHEMA analytics');
GO

/* 4. vw_products - desempeño comercial de cada producto.
    Granularidad: una fila por product_id
    product_id
    - Productos más vendidos.
    - Categorías con mayor facturación.
    - Productos con mayor precio promedio.
    - Productos sin ventas.
    - Distribución de ventas por categoría.
 */

CREATE OR ALTER VIEW analytics.vw_products AS

WITH product_sales AS (
    SELECT
        product_id,
        COUNT(*) AS units_sold,
        COUNT(DISTINCT order_id) AS total_orders,
        COUNT(DISTINCT seller_id) AS total_sellers,

        SUM(price) AS total_sales,
        SUM(freight_value) AS total_freight,

        AVG(price) AS average_price,
        MIN(price) AS minimum_price,
        MAX(price) AS maximum_price

    FROM core.order_items
    GROUP BY product_id
)

SELECT
    p.product_id,
    p.product_category_name,
    pc.product_category_name_english,

    p.product_name_lenght,
    p.product_description_lenght,
    p.product_photos_qty,

    p.product_weight_g,
    p.product_length_cm,
    p.product_height_cm,
    p.product_width_cm,

    COALESCE(ps.units_sold, 0) AS units_sold,
    COALESCE(ps.total_orders, 0) AS total_orders,
    COALESCE(ps.total_sellers, 0) AS total_sellers,

    COALESCE(ps.total_sales, 0) AS total_sales,
    COALESCE(ps.total_freight, 0) AS total_freight,

    ps.average_price,
    ps.minimum_price,
    ps.maximum_price

FROM core.products AS p

LEFT JOIN core.product_categories AS pc
    ON p.product_category_name = pc.product_category_name

LEFT JOIN product_sales AS ps
    ON p.product_id = ps.product_id;