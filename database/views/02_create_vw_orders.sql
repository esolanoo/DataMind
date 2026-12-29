IF DB_NAME() <> 'datamind_olist'
    THROW 50001, 'Selecciona la base de datos datamind_olist antes de ejecutar.', 1;
GO

IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'analytics')
    EXEC('CREATE SCHEMA analytics');
GO

/* 2. vw_orders - Órdenes, estados y tiempos del ciclo de entrega.
    Granularidad: una fila por orden
    order_id
    - Número de órdenes por estado.
    - Tiempo entre compra y entrega.
    - Órdenes retrasadas.
    - Valor promedio de las órdenes.
    - Diferencia entre valor comercial y pagos registrados.
 */

CREATE OR ALTER VIEW analytics.vw_orders AS

WITH item_summary AS (
    SELECT
        order_id,
        COUNT(*) AS total_items,
        SUM(price) AS total_price,
        SUM(freight_value) AS total_freight
    FROM core.order_items
    GROUP BY order_id
),
payment_summary AS (
    SELECT
        order_id,
        SUM(payment_value) AS total_payment,
        COUNT(*) AS payment_count
    FROM core.order_payments
    GROUP BY order_id
)

SELECT
    o.order_id,
    o.customer_id,
    o.order_status,
    o.order_purchase_timestamp,
    o.order_approved_at,
    o.order_delivered_carrier_date,
    o.order_delivered_customer_date,
    o.order_estimated_delivery_date,

    COALESCE(i.total_items, 0) AS total_items,
    COALESCE(i.total_price, 0) AS total_price,
    COALESCE(i.total_freight, 0) AS total_freight,

    COALESCE(i.total_price, 0)
        + COALESCE(i.total_freight, 0) AS order_total_value,

    COALESCE(p.total_payment, 0) AS total_payment,
    COALESCE(p.payment_count, 0) AS payment_count

FROM core.orders AS o

LEFT JOIN item_summary AS i
    ON o.order_id = i.order_id

LEFT JOIN payment_summary AS p
    ON o.order_id = p.order_id;