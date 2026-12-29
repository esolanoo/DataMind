IF DB_NAME() <> 'datamind_olist'
    THROW 50001, 'Selecciona la base de datos datamind_olist antes de ejecutar.', 1;
GO

IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'analytics')
    EXEC('CREATE SCHEMA analytics');
GO

/* 3. vw_customers - comportamiento de compra de cada cliente.
    Granularidad: una fila por costumer_id
    costumer_id
    - Clientes con más órdenes.
    - Clientes con mayor volumen de compra.
    - Distribución geográfica.
    - Frecuencia de compra.
    - Clientes con órdenes canceladas.
 */

CREATE OR ALTER VIEW analytics.vw_customers AS

WITH item_summary AS (
    SELECT
        order_id,
        SUM(price + freight_value) AS order_value
    FROM core.order_items
    GROUP BY order_id
),
payment_summary AS (
    SELECT
        order_id,
        SUM(payment_value) AS order_payment
    FROM core.order_payments
    GROUP BY order_id
),
customer_orders AS (
    SELECT
        o.order_id,
        o.customer_id,
        o.order_status,
        o.order_purchase_timestamp,
        COALESCE(i.order_value, 0) AS order_value,
        COALESCE(p.order_payment, 0) AS order_payment
    FROM core.orders AS o
    LEFT JOIN item_summary AS i
        ON o.order_id = i.order_id
    LEFT JOIN payment_summary AS p
        ON o.order_id = p.order_id
),
customer_summary AS (
    SELECT
        customer_id,
        COUNT(*) AS total_orders,

        SUM(CASE WHEN order_status = 'delivered'
            THEN 1 ELSE 0 END) AS delivered_orders,

        SUM(CASE WHEN order_status = 'canceled'
            THEN 1 ELSE 0 END) AS canceled_orders,

        SUM(order_value) AS total_order_value,
        SUM(order_payment) AS total_payments,

        AVG(order_value) AS average_order_value,

        MIN(order_purchase_timestamp) AS first_purchase,
        MAX(order_purchase_timestamp) AS last_purchase

    FROM customer_orders
    GROUP BY customer_id
)

SELECT
    c.customer_id,
    c.customer_unique_id,
    c.customer_zip_code,
    c.customer_city,
    c.customer_state,

    COALESCE(cs.total_orders, 0) AS total_orders,
    COALESCE(cs.delivered_orders, 0) AS delivered_orders,
    COALESCE(cs.canceled_orders, 0) AS canceled_orders,

    COALESCE(cs.total_order_value, 0) AS total_order_value,
    COALESCE(cs.total_payments, 0) AS total_payments,
    COALESCE(cs.average_order_value, 0) AS average_order_value,

    cs.first_purchase,
    cs.last_purchase

FROM core.customers AS c

LEFT JOIN customer_summary AS cs
    ON c.customer_id = cs.customer_id;