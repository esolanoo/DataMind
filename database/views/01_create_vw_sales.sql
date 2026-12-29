IF DB_NAME() <> 'datamind_olist'
    THROW 50001, 'Selecciona la base de datos datamind_olist antes de ejecutar.', 1;
GO

IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'analytics')
    EXEC('CREATE SCHEMA analytics');
GO


/* 1. vw_sales - Ventas, ingresos, precios, fletes y pagos.
    Granularidad: una fila por articulo vendido
    order_id + order_item_id
 */

CREATE OR ALTER VIEW analytics.vw_sales AS

WITH payment_summary AS (
    SELECT
        order_id,
        SUM(payment_value) AS total_payment_value,
        COUNT(*) AS payment_count,
        COUNT(DISTINCT payment_type) AS payment_types_count
    FROM core.order_payments
    GROUP BY order_id
)

SELECT
    -- Order information
    oi.order_id,
    oi.order_item_id,
    o.order_purchase_timestamp,
    o.order_status,

    -- Customer information
    c.customer_id,
    c.customer_unique_id,
    c.customer_city,
    c.customer_state,

    -- Product information
    p.product_id,
    p.product_category_name,
    pc.product_category_name_english,

    -- Seller information
    s.seller_id,
    s.seller_city,
    s.seller_state,

    -- Sales information
    oi.price,
    oi.freight_value,
    oi.price + oi.freight_value AS item_total_value,

    -- Payment information
    ps.total_payment_value,
    ps.payment_count,
    ps.payment_types_count

FROM core.order_items AS oi

INNER JOIN core.orders AS o
    ON oi.order_id = o.order_id

INNER JOIN core.customers AS c
    ON o.customer_id = c.customer_id

INNER JOIN core.products AS p
    ON oi.product_id = p.product_id

INNER JOIN core.sellers AS s
    ON oi.seller_id = s.seller_id

LEFT JOIN core.product_categories AS pc
    ON p.product_category_name = pc.product_category_name

LEFT JOIN payment_summary AS ps
    ON oi.order_id = ps.order_id;
