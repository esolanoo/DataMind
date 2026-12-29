
# DataMind — Semantic Dictionary

## 1. Purpose

This document defines the business meaning, analytical grain,
metrics, relationships and query conventions of the DataMind
database.

It acts as a semantic reference for the Text-to-SQL engine,
ensuring that generated queries use consistent business
definitions and avoid incorrect aggregations.

## 2. Database Overview

| Property | Value |
|---|---|
| Database | datamind_olist |
| Database engine | Azure SQL Database |
| SQL dialect | Microsoft SQL Server (T-SQL) |
| Source dataset | Brazilian E-Commerce Public Dataset by Olist |
| Data period | Primarily 2016–2018 |
| Architecture | RAW / CORE / ANALYTICS |

### Data Layers

- RAW: Original source CSV files preserved locally.
- CORE: Normalized relational model stored in Azure SQL.
- ANALYTICS: Business-oriented SQL views built on CORE.

## 3. Analytical Views

### 3.1 vw_sales

**Purpose:** Analyze individual sales items, prices, freight
and order-level payment information.

**Grain:** One row per order item.

**Unique key:** order_id + order_item_id.

| Column | Description |
|---|---|
| order_id | Order identifier |
| order_item_id | Item sequence within the order |
| order_purchase_timestamp | Order purchase timestamp |
| order_status | Order status |
| customer_id | Customer record identifier |
| customer_unique_id | Cross-order customer identifier |
| customer_city | Customer city |
| customer_state | Customer state |
| product_id | Product identifier |
| product_category_name | Original category name |
| product_category_name_english | English category name |
| seller_id | Seller identifier |
| seller_city | Seller city |
| seller_state | Seller state |
| price | Item price excluding freight |
| freight_value | Freight amount for the item |
| item_total_value | Item price plus freight |
| total_payment_value | Total registered payment for the order |
| payment_count | Number of payment records for the order |
| payment_types_count | Number of distinct payment methods |

**Important:** Payment metrics repeat for every item belonging
to the same order. They must not be summed directly from this
view without deduplicating or aggregating by order_id.

### 3.2 vw_orders

**Purpose:** Analyze orders, order statuses, delivery dates
and aggregated financial information.

**Grain:** One row per order.

**Unique key:** order_id.

| Column | Description |
|---|---|
| order_id | Order identifier |
| customer_id | Customer record identifier |
| order_status | Order status |
| order_purchase_timestamp | Purchase timestamp |
| order_approved_at | Approval timestamp |
| order_delivered_carrier_date | Carrier handoff date |
| order_delivered_customer_date | Customer delivery date |
| order_estimated_delivery_date | Estimated delivery date |
| total_items | Number of order items |
| total_price | Sum of item prices |
| total_freight | Sum of item freight |
| order_total_value | Total price plus freight |
| total_payment | Sum of registered payments |
| payment_count | Number of payment records |

### 3.3 vw_customers

**Purpose:** Analyze customer records, geographic information
and their associated purchase metrics.

**Grain:** One row per customer_id record.

**Unique key:** customer_id.

| Column | Description |
|---|---|
| customer_id | Customer record identifier |
| customer_unique_id | Cross-order unique customer identifier |
| customer_zip_code | Customer postal code |
| customer_city | Customer city |
| customer_state | Customer state |
| total_orders | Orders associated with this customer record |
| delivered_orders | Delivered orders associated with this record |
| canceled_orders | Canceled orders associated with this record |
| total_order_value | Associated order value including freight |
| total_payments | Registered payment amount |
| average_order_value | Average value of associated orders |
| first_purchase | First associated purchase timestamp |
| last_purchase | Most recent associated purchase timestamp |

**Important:** customer_id identifies a customer record,
while customer_unique_id identifies the same customer across
different records.

The current view is grouped by customer_id, not
customer_unique_id. Therefore, it should not be interpreted
as a complete customer lifetime purchase summary.

For cross-order customer analysis, group records using
customer_unique_id.

### 3.4 vw_products

**Purpose:** Analyze product catalog information and sales
performance.

**Grain:** One row per product.

**Unique key:** product_id.

| Column | Description |
|---|---|
| product_id | Product identifier |
| product_category_name | Original product category |
| product_category_name_english | English product category |
| product_name_lenght | Product name length |
| product_description_lenght | Product description length |
| product_photos_qty | Number of product photos |
| product_weight_g | Product weight in grams |
| product_length_cm | Product length in centimeters |
| product_height_cm | Product height in centimeters |
| product_width_cm | Product width in centimeters |
| units_sold | Number of order-item records |
| total_orders | Distinct orders containing the product |
| total_sellers | Distinct sellers offering the product |
| total_sales | Sum of item prices, excluding freight |
| total_freight | Sum of associated freight |
| average_price | Average item price |
| minimum_price | Minimum item price |
| maximum_price | Maximum item price |

### 3.5 vw_sellers

**Purpose:** Analyze seller information and commercial
performance.

**Grain:** One row per seller.

**Unique key:** seller_id.

| Column | Description |
|---|---|
| seller_id | Seller identifier |
| seller_zip_code | Seller postal code |
| seller_city | Seller city |
| seller_state | Seller state |
| units_sold | Number of order-item records |
| total_orders | Distinct orders involving the seller |
| distinct_products | Distinct products sold |
| total_sales | Sum of item prices, excluding freight |
| total_freight | Sum of freight values |
| average_item_price | Average item price |

### 3.6 vw_reviews

**Purpose:** Analyze individual customer reviews and ratings.

**Grain:** One row per review record.

**Unique key:** order_review_id.

| Column | Description |
|---|---|
| order_review_id | Technical unique review record identifier |
| review_id | Original review identifier; not unique |
| order_id | Associated order |
| customer_id | Customer record identifier |
| customer_unique_id | Cross-order customer identifier |
| order_status | Associated order status |
| order_purchase_timestamp | Order purchase timestamp |
| review_score | Rating from 1 to 5 |
| review_comment_title | Review title |
| review_comment_message | Review text |
| review_creation_date | Review creation timestamp |
| review_answer_timestamp | Review answer timestamp |

## 4. Business Metrics

### 4.1 Sales Metrics

| Metric | Definition |
|---|---|
| Total Sales | SUM(price) |
| Total Freight | SUM(freight_value) |
| Sales Including Freight | SUM(price + freight_value) |
| Average Item Price | AVG(price) |
| Units Sold | COUNT(order_item_id) at item grain |
| Average Order Value | Average order-level commercial value |

Sales and freight are recorded at item level in order_items.

### 4.2 Payment Metrics

| Metric | Definition |
|---|---|
| Total Payments | SUM(payment_value) |
| Payment Records | COUNT(payment_sequential) |
| Payment Methods | COUNT(DISTINCT payment_type) |

Payment amounts are recorded at payment-record level.

Payment totals must be aggregated by order before joining
to item-level sales data.

### 4.3 Customer Metrics

| Metric | Definition |
|---|---|
| Unique Customers | COUNT(DISTINCT customer_unique_id) |
| Customer Records | COUNT(DISTINCT customer_id) |
| Orders per Customer | Number of orders grouped by customer_unique_id |
| Customer Purchase Value | Sum of order-level commercial values |

### 4.4 Review Metrics

| Metric | Definition |
|---|---|
| Average Review Score | AVG(review_score) |
| Total Reviews | COUNT(order_review_id) |
| Positive Reviews | Reviews with score 4 or 5 |
| Negative Reviews | Reviews with score 1 or 2 |

## 5. Business Rules and Query Guidelines

### 5.1 Grain and Aggregation

1. Always identify the grain of a view before aggregating.
2. Do not sum order-level metrics from item-level views
   without removing repeated values.
3. Aggregate payment records by order_id before joining
   them to order_items.
4. Use DISTINCT when counting entities that can appear
   multiple times in the source data.

### 5.2 Sales and Payments

1. price excludes freight.
2. freight_value represents shipping costs.
3. item_total_value equals price plus freight.
4. total_sales excludes freight.
5. total_payment represents registered payment transactions.
6. Sales and payments are different business metrics.
7. Do not assume that total payments must equal sales
   including freight for every order.

### 5.3 Customers

1. customer_id identifies a customer record.
2. customer_unique_id identifies the same customer
   across different records.
3. Use customer_unique_id for unique customer counts.
4. Do not assume one customer_id represents all
   historical purchases of a person.

### 5.4 Reviews

1. Use order_review_id as the unique review record key.
2. review_id is not guaranteed to be unique.
3. Review scores range from 1 to 5.

### 5.5 Missing Data

1. Not every order has items, payments or reviews.
2. Product categories may be NULL.
3. Use LEFT JOIN when optional information must be preserved.
4. Do not interpret missing information as zero unless
   the metric definition explicitly supports that treatment.

### 5.6 SQL Generation

1. Use Microsoft SQL Server T-SQL syntax.
2. Prefer ANALYTICS views for business questions.
3. Use explicit JOIN conditions.
4. Use meaningful aliases.
5. Generate read-only SELECT statements.
6. Never invent columns, tables or relationships.
7. Ask for clarification when ambiguity changes the
   meaning of a metric or query.

## 6. Dataset Limitations

- The dataset represents historical e-commerce activity,
  primarily from 2016 to 2018.
- It does not provide real-time business information.
- It does not necessarily represent the current state
  of the Brazilian e-commerce market.
- Customer records and unique customer identities
  have different granularities.
- Payment records and order items have different granularities.
- The available data does not establish a complete
  customer lifetime value metric without additional
  analytical assumptions.

## 7. Database Objects

### CORE Tables

- geolocation
- customers
- product_categories
- sellers
- orders
- products
- order_payments
- order_reviews
- order_items

### ANALYTICS Views

- vw_sales
- vw_orders
- vw_customers
- vw_products
- vw_sellers
- vw_reviews

## 8. Document Maintenance

This dictionary should be updated whenever:

- A new table or view is created.
- A column is added, removed or renamed.
- A metric definition changes.
- A business rule is modified.
- A new analytical relationship is introduced.

The semantic dictionary is part of the context
used by the DataMind Text-to-SQL engine.
