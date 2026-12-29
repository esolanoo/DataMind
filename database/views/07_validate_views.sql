/*
Vista	        Granularidad	    Filas esperadas
vw_sales	    Artículo de orden	112,650
vw_orders	    Orden	            99,441
vw_customers	Registro de cliente	99,441
vw_products	    Producto	        32,951
vw_sellers	    Vendedor	        3,095
vw_reviews	    Reseña	            99,224
*/
SELECT 'vw_sales' AS view_name, COUNT(*) AS total_rows
FROM analytics.vw_sales

UNION ALL

SELECT 'vw_orders', COUNT(*)
FROM analytics.vw_orders

UNION ALL

SELECT 'vw_customers', COUNT(*)
FROM analytics.vw_customers

UNION ALL

SELECT 'vw_products', COUNT(*)
FROM analytics.vw_products

UNION ALL

SELECT 'vw_sellers', COUNT(*)
FROM analytics.vw_sellers

UNION ALL

SELECT 'vw_reviews', COUNT(*)
FROM analytics.vw_reviews;

/*
Result Set Batch 1 - Query 1
========================================

view_name     total_rows
------------  ----------
vw_sales      112650    
vw_orders     99441     
vw_customers  99441     
vw_products   32951     
vw_sellers    3095      
vw_reviews    99224     
(6 rows affected)
*/