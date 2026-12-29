IF DB_NAME() <> 'datamind_olist'
    THROW 50001, 'Selecciona la base de datos datamind_olist antes de ejecutar.', 1;
GO

IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'analytics')
    EXEC('CREATE SCHEMA analytics');
GO

/* 6. vw_reviews - detalle individual de cada reseña.
    Granularidad: una fila por order_review_id
    order_review_id
    - Distribución de puntuaciones.
    - Promedio de calificaciones.
    - Reseñas por estado de orden.
    - Comentarios de clientes.
    - Tiempo entre creación y respuesta de una reseña.
 */

CREATE OR ALTER VIEW analytics.vw_reviews AS

SELECT
    r.order_review_id,
    r.review_id,
    r.order_id,

    o.customer_id,
    c.customer_unique_id,

    o.order_status,
    o.order_purchase_timestamp,

    r.review_score,
    r.review_comment_title,
    r.review_comment_message,

    r.review_creation_date,
    r.review_answer_timestamp

FROM core.order_reviews AS r

INNER JOIN core.orders AS o
    ON r.order_id = o.order_id

INNER JOIN core.customers AS c
    ON o.customer_id = c.customer_id;