IF DB_NAME() <> 'datamind_olist'
    THROW 50001, 'Selecciona la base de datos datamind_olist antes de ejecutar.', 1;
GO

IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'analytics')
    EXEC('CREATE SCHEMA analytics');
GO

/* 5. vw_sellers - desempeño comercial de cada vendedor.
    Granularidad: una fila por seller_id
    seller_id
    - Vendedores con más ventas.
    - Vendedores con más órdenes.
    - Facturación por estado.
    - Catálogo de productos comercializados.
    - Comparación del desempeño de vendedores.
 */

CREATE OR ALTER VIEW analytics.vw_sellers AS

WITH seller_sales AS (
    SELECT
        seller_id,

        COUNT(*) AS units_sold,
        COUNT(DISTINCT order_id) AS total_orders,
        COUNT(DISTINCT product_id) AS distinct_products,

        SUM(price) AS total_sales,
        SUM(freight_value) AS total_freight,

        AVG(price) AS average_item_price

    FROM core.order_items
    GROUP BY seller_id
)

SELECT
    s.seller_id,
    s.seller_zip_code,
    s.seller_city,
    s.seller_state,

    COALESCE(ss.units_sold, 0) AS units_sold,
    COALESCE(ss.total_orders, 0) AS total_orders,
    COALESCE(ss.distinct_products, 0) AS distinct_products,

    COALESCE(ss.total_sales, 0) AS total_sales,
    COALESCE(ss.total_freight, 0) AS total_freight,

    ss.average_item_price

FROM core.sellers AS s

LEFT JOIN seller_sales AS ss
    ON s.seller_id = ss.seller_id;