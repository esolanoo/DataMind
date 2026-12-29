/*
DataMind - CORE schema
Database: datamind_olist
*/

IF DB_NAME() <> 'datamind_olist'
    THROW 50001, 'Selecciona la base de datos datamind_olist antes de ejecutar.', 1;
GO

IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'core')
    EXEC('CREATE SCHEMA core');
GO

/* 1. Geolocation */
CREATE TABLE core.geolocation (
    geolocation_zip_code VARCHAR(5) NOT NULL,
    geolocation_city VARCHAR(32) NOT NULL,
    geolocation_state CHAR(2) NOT NULL,
    CONSTRAINT PK_geolocation PRIMARY KEY (geolocation_zip_code)
);
GO

/* 2. Customers */
CREATE TABLE core.customers (
    customer_id VARCHAR(32) NOT NULL,
    customer_unique_id VARCHAR(32) NOT NULL,
    customer_zip_code VARCHAR(5) NOT NULL,
    customer_city VARCHAR(32) NOT NULL,
    customer_state CHAR(2) NOT NULL,
    CONSTRAINT PK_customers PRIMARY KEY (customer_id),
    CONSTRAINT FK_customers_geolocation
        FOREIGN KEY (customer_zip_code)
        REFERENCES core.geolocation(geolocation_zip_code)
);
GO

/* 3. Product categories */
CREATE TABLE core.product_categories (
    product_category_name VARCHAR(46) NOT NULL,
    product_category_name_english VARCHAR(39) NOT NULL,
    CONSTRAINT PK_product_categories PRIMARY KEY (product_category_name)
);
GO

/* 4. Sellers */
CREATE TABLE core.sellers (
    seller_id VARCHAR(32) NOT NULL,
    seller_zip_code VARCHAR(5) NOT NULL,
    seller_city VARCHAR(40) NOT NULL,
    seller_state CHAR(2) NOT NULL,
    CONSTRAINT PK_sellers PRIMARY KEY (seller_id),
    CONSTRAINT FK_sellers_geolocation
        FOREIGN KEY (seller_zip_code)
        REFERENCES core.geolocation(geolocation_zip_code)
);
GO

/* 5. Orders */
CREATE TABLE core.orders (
    order_id VARCHAR(32) NOT NULL,
    customer_id VARCHAR(32) NOT NULL,
    order_status VARCHAR(11) NOT NULL,
    order_purchase_timestamp DATETIME2(0) NOT NULL,
    order_approved_at DATETIME2(0) NULL,
    order_delivered_carrier_date DATETIME2(0) NULL,
    order_delivered_customer_date DATETIME2(0) NULL,
    order_estimated_delivery_date DATETIME2(0) NOT NULL,
    CONSTRAINT PK_orders PRIMARY KEY (order_id),
    CONSTRAINT FK_orders_customers
        FOREIGN KEY (customer_id)
        REFERENCES core.customers(customer_id)
);
GO

/* 6. Products */
CREATE TABLE core.products (
    product_id VARCHAR(32) NOT NULL,
    product_category_name VARCHAR(46) NULL,
    product_name_lenght SMALLINT NULL,
    product_description_lenght SMALLINT NULL,
    product_photos_qty SMALLINT NULL,
    product_weight_g DECIMAL(10,2) NULL,
    product_length_cm DECIMAL(10,2) NULL,
    product_height_cm DECIMAL(10,2) NULL,
    product_width_cm DECIMAL(10,2) NULL,
    CONSTRAINT PK_products PRIMARY KEY (product_id),
    CONSTRAINT FK_products_categories
        FOREIGN KEY (product_category_name)
        REFERENCES core.product_categories(product_category_name)
);
GO

/* 7. Order payments */
CREATE TABLE core.order_payments (
    order_id VARCHAR(32) NOT NULL,
    payment_sequential SMALLINT NOT NULL,
    payment_type VARCHAR(11) NOT NULL,
    payment_installments SMALLINT NOT NULL,
    payment_value DECIMAL(18,2) NOT NULL,
    CONSTRAINT PK_order_payments
        PRIMARY KEY (order_id, payment_sequential),
    CONSTRAINT FK_order_payments_orders
        FOREIGN KEY (order_id)
        REFERENCES core.orders(order_id)
);
GO

/* 8. Order reviews */
CREATE TABLE core.order_reviews (
    order_review_id INT IDENTITY(1,1) NOT NULL,
    review_id VARCHAR(32) NOT NULL,
    order_id VARCHAR(32) NOT NULL,
    review_score TINYINT NOT NULL,
    review_comment_title VARCHAR(26) NULL,
    review_comment_message VARCHAR(208) NULL,
    review_creation_date DATETIME2(0) NOT NULL,
    review_answer_timestamp DATETIME2(0) NOT NULL,
    CONSTRAINT PK_order_reviews PRIMARY KEY (order_review_id),
    CONSTRAINT FK_order_reviews_orders
        FOREIGN KEY (order_id)
        REFERENCES core.orders(order_id),
    CONSTRAINT CK_order_reviews_score
        CHECK (review_score BETWEEN 1 AND 5)
);
GO

/* 9. Order items */
CREATE TABLE core.order_items (
    order_id VARCHAR(32) NOT NULL,
    order_item_id SMALLINT NOT NULL,
    product_id VARCHAR(32) NOT NULL,
    seller_id VARCHAR(32) NOT NULL,
    shipping_limit_date DATETIME2(0) NOT NULL,
    price DECIMAL(18,2) NOT NULL,
    freight_value DECIMAL(18,2) NOT NULL,
    CONSTRAINT PK_order_items
        PRIMARY KEY (order_id, order_item_id),
    CONSTRAINT FK_order_items_orders
        FOREIGN KEY (order_id)
        REFERENCES core.orders(order_id),
    CONSTRAINT FK_order_items_products
        FOREIGN KEY (product_id)
        REFERENCES core.products(product_id),
    CONSTRAINT FK_order_items_sellers
        FOREIGN KEY (seller_id)
        REFERENCES core.sellers(seller_id)
);
GO

/* Confirmar tablas */
SELECT
    TABLE_SCHEMA,
    TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_SCHEMA = 'core'
ORDER BY TABLE_NAME;
GO