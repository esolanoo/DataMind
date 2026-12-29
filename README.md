# DataMind

**Conversational Business Intelligence powered by AI and Text-to-SQL.**

DataMind is an AI-powered Business Intelligence platform designed to make data analytics more accessible through natural language. Users will be able to ask questions about business data, automatically generate SQL queries using Large Language Models (LLMs), execute validated queries against a database, and receive results through interactive tables, visualizations, and natural language explanations.

The project uses the Brazilian E-Commerce Public Dataset by Olist as its initial analytical use case.

## Project Overview

Traditional Business Intelligence tools often require users to understand SQL, database structures, or complex reporting interfaces. DataMind aims to reduce this barrier by allowing users to interact with structured data using natural language.

The application follows a Text-to-SQL architecture in which an LLM translates user questions into SQL, while an independent security and validation layer ensures that generated queries comply with predefined policies before execution.

### Main Objectives

- Enable natural language interaction with relational databases.
- Translate business questions into SQL queries using LLMs.
- Implement an independent SQL validation and security engine.
- Provide structured query results and interactive visualizations.
- Build a modular architecture that supports different LLM providers.
- Make analytical insights more accessible to non-technical users.

## Architecture

The planned architecture separates the frontend, backend, AI orchestration, security engine, and database layers.

```text
                  USER
                    |
                    v
             REACT FRONTEND
                    |
                    v
              FASTAPI BACKEND
                    |
                    v
             LLM ORCHESTRATION
                    |
                    v
               TEXT-TO-SQL
                    |
                    v
           SQL SECURITY ENGINE
                    |
             Validated SQL
                    |
                    v
              AZURE SQL DB
                    |
                    v
             QUERY EXECUTION
                    |
                    v
          RESULTS & VISUALIZATIONS
                    |
                    v
              REACT FRONTEND
```

The LLM is responsible for interpreting natural language and generating SQL. Query validation and database execution are handled independently by the backend.

## Technology Stack

| Component | Technology |
|---|---|
| Database | Azure SQL Database |
| Backend | Python, FastAPI |
| Frontend | React, TypeScript |
| Database Connectivity | SQLAlchemy, pyodbc |
| SQL Validation | SQLGlot |
| Data Processing | Pandas |
| Visualizations | Plotly |
| AI Integration | LLM provider abstraction |
| Version Control | Git, GitHub |

## Data Architecture

DataMind uses a layered data architecture to separate source data, relational modeling, and analytical consumption.

### RAW Layer

Original Olist CSV files are preserved locally as the source dataset.

### CORE Layer

A normalized relational model hosted in Azure SQL Database. It contains the nine main entities:

- `geolocation`
- `customers`
- `product_categories`
- `sellers`
- `orders`
- `products`
- `order_payments`
- `order_reviews`
- `order_items`

Primary keys, foreign keys, and data types are defined to preserve referential integrity and establish consistent relationships between entities.

### ANALYTICS Layer

A semantic and analytical layer built on top of CORE using SQL views.

Planned analytical views:

| View | Description | Grain |
|---|---|---|
| `vw_sales` | Sales, prices, freight, and payment information | Order item |
| `vw_orders` | Order status, dates, delivery, and financial summaries | Order |
| `vw_customers` | Customer purchase behavior and aggregated metrics | Customer record |
| `vw_products` | Product performance and category analysis | Product |
| `vw_sellers` | Seller performance and sales metrics | Seller |
| `vw_reviews` | Customer reviews and ratings | Review |

These views will provide a consistent analytical interface for the Text-to-SQL engine.

## Dataset

**Brazilian E-Commerce Public Dataset by Olist**

The project uses the publicly available Olist dataset, which contains information about Brazilian e-commerce orders, customers, sellers, products, payments, and reviews.

The dataset includes approximately 100,000 orders from the 2016–2018 period.

Source: [Olist Brazilian E-Commerce Dataset – Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

### Current Database Statistics

| Table | Records |
|---|---:|
| geolocation | 19,177 |
| customers | 99,441 |
| product_categories | 73 |
| sellers | 3,095 |
| products | 32,951 |
| orders | 99,441 |
| order_payments | 103,886 |
| order_reviews | 99,224 |
| order_items | 112,650 |

All nine CORE tables have been successfully loaded into Azure SQL Database, with row counts verified against the source DataFrames.

## Repository Structure

```text
datamind/
│
├── data/
│   └── raw/                  # Original CSV files (local)
│
├── frontend/                 # React + TypeScript application
│
├── backend/
│   ├── api/                  # API endpoints
│   ├── core/                 # Configuration and database connection
│   ├── security/             # SQL validation and security policies
│   ├── ai/                   # LLM and Text-to-SQL components
│   ├── services/             # Query execution and visualization services
│   └── models/               # Application models
│
├── database/
│   ├── ddl/                  # Database schema definitions
│   ├── views/                # Analytics views
│   └── seeds/                # Initial database data
│
├── etl/                      # Data loading and transformation scripts
│
├── evaluation/               # Text-to-SQL and security evaluation
│
├── docs/                     # Technical documentation
│
├── .gitignore
└── README.md
```

## Development Roadmap

- [x] Dataset exploration and exploratory data analysis.
- [x] RAW and CORE data modeling.
- [x] CORE database schema implementation.
- [x] Azure SQL Database provisioning and connectivity.
- [x] CORE data loading and row-count validation.
- [ ] ANALYTICS views implementation and validation.
- [ ] Analytical data dictionary and semantic context.
- [ ] FastAPI backend implementation.
- [ ] LLM provider integration.
- [ ] Text-to-SQL generation pipeline.
- [ ] SQL security and validation engine.
- [ ] Query execution and result interpretation.
- [ ] React frontend implementation.
- [ ] Interactive data visualizations.
- [ ] Text-to-SQL accuracy and security evaluation.
- [ ] End-to-end application testing.

## Security Approach

DataMind is designed with a separation between AI-generated SQL and database execution.

The planned security layer will include:

- SQL parsing and validation using SQLGlot.
- Read-only query policies.
- Restrictions on unauthorized SQL operations.
- Schema and table access controls.
- Query execution safeguards.
- Error handling and audit logging.

The LLM will not have direct access to execute SQL against the database.

## Project Status

**Current phase: Data Modeling and Analytics Layer**

The relational CORE model has been implemented in Azure SQL Database. Development is currently focused on building and validating the ANALYTICS views before proceeding with the Text-to-SQL application.

## Author

Developed as an academic integrative project for a Master's degree in Data Science.

**DataMind — Making Business Intelligence accessible through natural language.**