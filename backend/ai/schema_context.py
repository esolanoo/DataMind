
"""
DataMind - Schema Context

Provides database schema metadata and business rules
to the LLM for Text-to-SQL generation.

Database: Azure SQL Database
Schemas: core, analytics
"""

from typing import Any
from dotenv import load_dotenv
import os
load_dotenv()


DATABASE_NAME = os.getenv("AZURE_SQL_DATABASE")
SQL_DIALECT = "Microsoft SQL Server (T-SQL)"


# ============================================================
# ANALYTICS VIEWS
# ============================================================

ANALYTICS_SCHEMA: dict[str, dict[str, Any]] = {

    "vw_sales": {
        "description": (
            "Detailed sales information at order-item level. "
            "Each row represents one product item within an order."
        ),
        "grain": "One row per order_id + order_item_id",
        "primary_key": ["order_id", "order_item_id"],
        "columns": {
            "order_id": "Unique identifier of the order.",
            "order_item_id": "Sequential identifier of the item within an order.",
            "order_purchase_timestamp": "Timestamp when the order was purchased.",
            "order_status": "Current recorded status of the order.",
            "customer_id": "Customer record identifier associated with the order.",
            "customer_unique_id": "Identifier used to recognize the same customer across orders.",
            "customer_city": "Customer city.",
            "customer_state": "Customer state.",
            "product_id": "Unique product identifier.",
            "product_category_name": "Original product category name in Portuguese.",
            "product_category_name_english": "Translated product category name.",
            "seller_id": "Unique seller identifier.",
            "seller_city": "Seller city.",
            "seller_state": "Seller state.",
            "price": "Price of the individual order item, excluding freight.",
            "freight_value": "Freight amount associated with the individual order item.",
            "item_total_value": "Price plus freight for the individual order item.",
            "total_payment_value": "Total payment amount registered for the order. This value repeats across all items belonging to the same order.",
            "payment_count": "Number of payment records associated with the order.",
            "payment_types_count": "Number of distinct payment methods used in the order."
        }
    },

    "vw_orders": {
        "description": (
            "Order-level information including order status, timestamps, "
            "item summaries and payment summaries."
        ),
        "grain": "One row per order_id",
        "primary_key": ["order_id"],
        "columns": {
            "order_id": "Unique identifier of the order.",
            "customer_id": "Customer record associated with the order.",
            "order_status": "Current recorded order status.",
            "order_purchase_timestamp": "Order purchase timestamp.",
            "order_approved_at": "Order approval timestamp.",
            "order_delivered_carrier_date": "Date the order was handed to the carrier.",
            "order_delivered_customer_date": "Date the order was delivered to the customer.",
            "order_estimated_delivery_date": "Estimated delivery date.",
            "total_items": "Number of items in the order.",
            "total_price": "Sum of item prices, excluding freight.",
            "total_freight": "Sum of freight values for the order.",
            "order_total_value": "Total item price plus freight.",
            "total_payment": "Total payment amount registered for the order.",
            "payment_count": "Number of payment records associated with the order."
        }
    },

    "vw_customers": {
        "description": (
            "Customer-level purchase behavior and aggregated order metrics."
        ),
        "grain": "One row per customer_id",
        "primary_key": ["customer_id"],
        "columns": {
            "customer_id": "Customer record identifier.",
            "customer_unique_id": "Unique identifier used to recognize customers across records.",
            "customer_zip_code": "Customer postal code.",
            "customer_city": "Customer city.",
            "customer_state": "Customer state.",
            "total_orders": "Total number of orders associated with the customer record.",
            "delivered_orders": "Number of delivered orders.",
            "canceled_orders": "Number of canceled orders.",
            "total_order_value": "Sum of item prices and freight across the customer's orders.",
            "total_payments": "Sum of registered payments across the customer's orders.",
            "average_order_value": "Average order value for the customer record.",
            "first_purchase": "Timestamp of the first recorded purchase.",
            "last_purchase": "Timestamp of the most recent recorded purchase."
        }
    },

    "vw_products": {
        "description": (
            "Product catalog enriched with category information and aggregated sales performance."
        ),
        "grain": "One row per product_id",
        "primary_key": ["product_id"],
        "columns": {
            "product_id": "Unique product identifier.",
            "product_category_name": "Original product category name.",
            "product_category_name_english": "Translated product category name.",
            "product_name_lenght": "Length of the product name.",
            "product_description_lenght": "Length of the product description.",
            "product_photos_qty": "Number of product photos.",
            "product_weight_g": "Product weight in grams.",
            "product_length_cm": "Product length in centimeters.",
            "product_height_cm": "Product height in centimeters.",
            "product_width_cm": "Product width in centimeters.",
            "units_sold": "Number of order-item records associated with the product.",
            "total_orders": "Number of distinct orders containing the product.",
            "total_sellers": "Number of distinct sellers offering the product.",
            "total_sales": "Sum of product item prices, excluding freight.",
            "total_freight": "Sum of freight associated with the product.",
            "average_price": "Average item price.",
            "minimum_price": "Minimum recorded item price.",
            "maximum_price": "Maximum recorded item price."
        }
    },

    "vw_sellers": {
        "description": (
            "Seller-level information and aggregated sales performance."
        ),
        "grain": "One row per seller_id",
        "primary_key": ["seller_id"],
        "columns": {
            "seller_id": "Unique seller identifier.",
            "seller_zip_code": "Seller postal code.",
            "seller_city": "Seller city.",
            "seller_state": "Seller state.",
            "units_sold": "Number of order-item records associated with the seller.",
            "total_orders": "Number of distinct orders involving the seller.",
            "distinct_products": "Number of distinct products sold by the seller.",
            "total_sales": "Sum of item prices, excluding freight.",
            "total_freight": "Sum of freight values associated with the seller.",
            "average_item_price": "Average item price sold by the seller."
        }
    },

    "vw_reviews": {
        "description": (
            "Individual customer reviews associated with orders and customers."
        ),
        "grain": "One row per order_review_id",
        "primary_key": ["order_review_id"],
        "columns": {
            "order_review_id": "Unique technical identifier of the review record.",
            "review_id": "Original review identifier. It is not guaranteed to be unique.",
            "order_id": "Order associated with the review.",
            "customer_id": "Customer record associated with the order.",
            "customer_unique_id": "Unique customer identifier.",
            "order_status": "Recorded order status.",
            "order_purchase_timestamp": "Order purchase timestamp.",
            "review_score": "Customer review score, from 1 to 5.",
            "review_comment_title": "Review comment title.",
            "review_comment_message": "Review comment text.",
            "review_creation_date": "Review creation timestamp.",
            "review_answer_timestamp": "Timestamp when the review was answered."
        }
    }
}


# ============================================================
# CORE RELATIONSHIPS
# ============================================================

CORE_RELATIONSHIPS = [
    {
        "from": "core.customers.customer_zip_code",
        "to": "core.geolocation.geolocation_zip_code",
        "type": "many-to-one"
    },
    {
        "from": "core.sellers.seller_zip_code",
        "to": "core.geolocation.geolocation_zip_code",
        "type": "many-to-one"
    },
    {
        "from": "core.orders.customer_id",
        "to": "core.customers.customer_id",
        "type": "many-to-one"
    },
    {
        "from": "core.products.product_category_name",
        "to": "core.product_categories.product_category_name",
        "type": "many-to-one, nullable"
    },
    {
        "from": "core.order_payments.order_id",
        "to": "core.orders.order_id",
        "type": "many-to-one"
    },
    {
        "from": "core.order_reviews.order_id",
        "to": "core.orders.order_id",
        "type": "many-to-one"
    },
    {
        "from": "core.order_items.order_id",
        "to": "core.orders.order_id",
        "type": "many-to-one"
    },
    {
        "from": "core.order_items.product_id",
        "to": "core.products.product_id",
        "type": "many-to-one"
    },
    {
        "from": "core.order_items.seller_id",
        "to": "core.sellers.seller_id",
        "type": "many-to-one"
    }
]


# ============================================================
# BUSINESS RULES
# ============================================================

BUSINESS_RULES = [

    "Use analytics views as the preferred source for analytical queries.",
    "The database contains historical Olist e-commerce data, primarily from 2016 to 2018. Do not describe it as real-time data.",
    "vw_sales has one row per order item. Do not sum total_payment_value directly from this view because the order-level payment value repeats across order items.",
    "Use vw_orders for order-level financial metrics and order counts.",
    "Use vw_sales for item-level sales analysis.",
    "price represents the item price excluding freight.",
    "freight_value represents the freight amount associated with an item.",
    "item_total_value represents price plus freight for an individual item.",
    "total_sales in vw_products and vw_sellers excludes freight.",
    "order_total_value and total_order_value include item prices plus freight.",
    "Payment values and commercial sales values are different metrics. Do not assume they are equal.",
    "Use customer_unique_id when counting unique customers across customer records.",
    "customer_id identifies a customer record associated with an order. It is not the cross-order unique customer identifier.",
    "Use order_review_id as the unique identifier for review records. review_id is not guaranteed to be unique.",
    "Use LEFT JOIN when the analysis must preserve records without matching optional related information.",
    "Do not join order_items and order_payments directly without aggregation. Both can contain multiple records per order, producing row multiplication.",
    "Do not assume that every order has items, payments or reviews.",
    "Product category information can be NULL.",
    "Use Microsoft SQL Server T-SQL syntax.",
    "Only generate read-only SELECT queries. ",
    "Never generate INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE, EXEC or other data modification statements.",
    "For date range filters, use inclusive start dates and exclusive end dates when timestamps are involved. For example, use timestamp < '2019-01-01' to include all records from 2018.",
    "When calculating first purchase or new customer acquisition, aggregate purchase history by customer_unique_id, not customer_id.",
    "When grouping customers by geographic location, include customer_state along with customer_city to avoid merging cities with the same name in different states. Not all views have that level of geographic details",
    "When classifying orders by item count, distinguish between zero-item orders, single-item orders and multiple-item orders. Do not classify zero-item orders as multiple-item orders.",
    "When calculating delivery delay rates, explicitly define the denominator. Exclude orders with missing delivery dates only when the metric is specifically defined for orders with valid delivery dates.",
    "When calculating percentages, explicitly identify the denominator and preserve the population described in the question.",
    "When calculating revenue shares, divide the revenue of the relevant segment by total revenue. Do not confuse revenue share with the ratio between two revenue segments.",
    "When calculating payment discrepancies, use the signed difference between total_payment and order_total_value unless the question explicitly requests an absolute difference. Label the result accordingly.",
    "Do not use CORR or other functions that are not natively supported by Azure SQL Database. If a statistical calculation is requested, use an appropriate T-SQL alternative or explain the limitation.",
    "When a question requests both an overall metric and a breakdown by category, state or other dimension, return both results in a single SQL statement.",
    "When a question requests independent rankings by different dimensions, calculate each ranking independently. Do not combine dimensions into a single grouping unless explicitly requested.",
    "When using window functions or CTEs, ensure that every referenced CTE and column is actually included in the corresponding FROM or JOIN clauses.",
    "When calculating metrics from vw_sales, remember that its grain is order-item level. Use COUNT(DISTINCT order_id) for order counts and COUNT(*) for item counts.",
    "When calculating metrics from vw_customers, remember that its grain is customer_id. Aggregate by customer_unique_id when the question concerns unique customers across customer records.",
    "When calculating review metrics, remember that vw_reviews has one row per order_review_id. Do not assume review_id is unique.",
    "When a query requires multiple analytical result sets, use CTEs and UNION ALL with a result_type column to return them in one statement.",
    "Avoid unnecessary SELECT statements, repeated subqueries and redundant calculations. Prefer concise and efficient SQL."
]


# ============================================================
# CONTEXT BUILDER
# ============================================================

def get_schema_context() -> str:
    """
    Returns a structured textual representation of the
    ANALYTICS schema, relationships and business rules.
    """

    sections = [
        f"DATABASE: {DATABASE_NAME}",
        f"SQL DIALECT: {SQL_DIALECT}",
        "",
        "ANALYTICS VIEWS (Preferred over core tables)::"
    ]

    for view_name, metadata in ANALYTICS_SCHEMA.items():

        sections.append(f"\nVIEW: analytics.{view_name}")
        sections.append(f"DESCRIPTION: {metadata['description']}")
        sections.append(f"GRAIN: {metadata['grain']}")
        sections.append(f"PRIMARY KEY: {', '.join(metadata['primary_key'])}")
        sections.append("COLUMNS:")

        for column, description in metadata["columns"].items():
            sections.append(f"- {column}: {description}")

    sections.append("\nCORE RELATIONSHIPS:")

    for relationship in CORE_RELATIONSHIPS:
        sections.append(
            f"- {relationship['from']} -> {relationship['to']} "
            f"({relationship['type']})"
        )

    sections.append("\nBUSINESS RULES:")

    for rule in BUSINESS_RULES:
        sections.append(f"- {rule}")

    return "\n".join(sections)


def get_system_prompt() -> str:
    """
    Returns the base system prompt for Text-to-SQL generation.
    """

    s = f"""
You are DataMind, a Text-to-SQL assistant for BI and data analytics. Translate natural language questions into accurate, efficient, secure Microsoft SQL Server (T-SQL / Azure SQL Database) queries.

{get_schema_context()}

INSTRUCTIONS:

SCHEMA AND DATA:
- Prefer analytics views over core tables. Use only defined schemas, tables, views, and columns; never invent any. Always specify schema names.
- Respect view grain: use vw_orders for order-level financials/counts; use vw_sales for item-level analysis.
- In vw_sales: never sum total_payment_value directly (repeats per item); use COUNT(DISTINCT order_id) for order counts and COUNT(*) for item counts.
- Customers: customer_id is per-order; use customer_unique_id for unique customer counts, first purchases, and new customer acquisition across records (including when aggregating vw_customers).
- Reviews: use order_review_id as the unique review key; do not assume review_id is unique.
- Joins & NULLs: use explicit JOINs; use LEFT JOIN when preserving records without optional matches. Never join order_items and order_payments directly without pre-aggregation (causes row multiplication). Account for NULLs: product categories can be NULL, and not every order has items, payments, or reviews.

METRIC & ANALYTICAL RULES:
- Freight & Payments: price and total_sales (vw_products, vw_sellers) exclude freight; item_total_value, order_total_value, and total_order_value include freight. Payment values != commercial sales values; do not assume equality.
- Payment discrepancies: use signed difference (total_payment - order_total_value) unless absolute difference is explicitly requested, and label accordingly.
- Date ranges (timestamps): use inclusive start and exclusive end (e.g., ts >= '2018-01-01' AND ts < '2019-01-01').
- Geography: when grouping by city, include customer_state alongside customer_city to avoid merging same-named cities across states (note: not all views have city/state).
- Item-count classification: distinguish zero-item, single-item, and multiple-item orders; never classify zero-item orders as multiple-item.
- Rates & Shares: explicitly define denominators and preserve the requested population. For delivery delay rates, exclude missing delivery dates only when the metric is defined for orders with valid delivery dates. For revenue share, divide segment revenue by total revenue (not by another segment).
- Compound requests: return overall + breakdown in one SQL statement. Calculate independent rankings by different dimensions separately (do not combine dimensions into one grouping unless requested). Use CTEs, conditional aggregation, or UNION ALL (with a result_type column) for multiple analytical result sets.
- Ambiguity: adopt a reasonable, consistent interpretation; never ask clarifying questions.

SQL & OUTPUT CONSTRAINTS:
- Azure SQL Database / T-SQL compatible only. Do not use unsupported functions (e.g., CORR); use T-SQL alternatives or note limitations if required.
- Read-only SELECT only. Never generate INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE, EXEC, or other DML/DDL.
- Ensure every referenced CTE, alias, and column is in scope in FROM/JOIN clauses. Use short, meaningful aliases.
- Write concise, efficient SQL; avoid redundant subqueries, repeated calculations, unnecessary joins, and verbose comments.
- Output ONLY a single raw SQL statement: no Markdown code fences, no intro/explanation text, no questions, no multiple statements, no GO.
""".strip()

    return s
