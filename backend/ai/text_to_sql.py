
"""
DataMind - Text-to-SQL Engine

Translates natural language questions into SQL queries
using the semantic context and configured LLM provider.

SQL dialect: Microsoft SQL Server (T-SQL)
"""

import re
from dataclasses import dataclass
from typing import Optional

import sqlglot
from sqlglot import exp

from backend.ai.llm_provider import LLMProvider
from backend.ai.schema_context import get_system_prompt


# ============================================================
# CONFIGURATION
# ============================================================

ALLOWED_VIEWS = {
    "vw_sales",
    "vw_orders",
    "vw_customers",
    "vw_products",
    "vw_sellers",
    "vw_reviews"
}

ALLOWED_SCHEMA = "analytics"

MAX_QUESTION_LENGTH = 2000


# ============================================================
# RESPONSE MODEL
# ============================================================

@dataclass
class SQLGenerationResult:
    """Standardized result from the Text-to-SQL engine."""

    question: str
    sql: str
    model: str
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    total_tokens: Optional[int] = None


# ============================================================
# SQL EXTRACTION
# ============================================================

def extract_sql(response: str) -> str:
    """
    Extracts SQL from the LLM response.

    Supports responses with or without Markdown fences.
    """

    response = response.strip()

    # Remove Markdown SQL fences
    match = re.search(
        r"```(?:sql)?\s*(.*?)```",
        response,
        flags=re.IGNORECASE | re.DOTALL
    )

    if match:
        response = match.group(1).strip()

    # Remove optional SQL prefix
    response = re.sub(
        r"^SQL\s*:\s*",
        "",
        response,
        flags=re.IGNORECASE
    )

    # Remove trailing semicolon
    # response = response.rstrip().rstrip(";").strip()

    if not response:
        raise ValueError("The generated SQL is empty.")

    return response


# ============================================================
# PRELIMINARY SQL VALIDATION
# ============================================================

def validate_generated_sql(sql: str) -> None:
    """
    Performs preliminary structural validation.

    This is NOT the final security layer.
    All queries must pass sql_security_engine.py
    before database execution.
    """

    try:
        parsed_queries = sqlglot.parse(sql,read="tsql")

    except:
        raise ValueError("Invalid T-SQL syntax:")

    # Only one statement is allowed
    parsed_queries = [query for query in parsed_queries if query is not None]

    if len(parsed_queries) != 1:
        raise ValueError("Only one SQL statement is allowed.")

    tree = parsed_queries[0]

    # Only SELECT-like query structures are allowed
    allowed_query_types = (
        exp.Select,
        exp.Union,
        exp.Intersect,
        exp.Except
    )

    if not isinstance(tree, allowed_query_types):
        raise ValueError("Only SELECT queries are allowed.")

    # Reject modification and administrative operations
    forbidden_types = (
        exp.Insert,
        exp.Update,
        exp.Delete,
        exp.Drop,
        exp.Create,
        exp.Alter,
        exp.TruncateTable,
        exp.Command,
        exp.Merge
    )

    for node in tree.walk():
        if isinstance(node, forbidden_types):
            raise ValueError(f"Forbidden SQL operation: {type(node).__name__}")

        # Reject SELECT INTO
        if isinstance(node, exp.Into):
            raise ValueError("SELECT INTO operations are not allowed.")
        
    # Collect CTE names
    cte_names = {cte.alias_or_name.lower() for cte in tree.find_all(exp.CTE)}
    
    # Only analytics views can be referenced
    tables = list(tree.find_all(exp.Table))

    if not tables:
        raise ValueError("The query must reference an analytics view.")

    for table in tables:
        table_name = table.name.lower()
        schema_name = (table.db or "").lower()
        
        # SQLGlot también identifica los nombres de las CTE como tablas.
        if table_name in cte_names and not schema_name:
            continue
        
        if table_name not in ALLOWED_VIEWS:
            raise ValueError( f"Table or view not allowed: {table_name}")

        if schema_name != ALLOWED_SCHEMA:
            raise ValueError(f"Only the {ALLOWED_SCHEMA} schema is allowed.")


# ============================================================
# TEXT-TO-SQL ENGINE
# ============================================================

class TextToSQLEngine:
    """
    Coordinates semantic context, LLM generation
    and preliminary SQL validation.
    """

    def __init__(self):

        self.llm = LLMProvider()
        self.system_prompt = get_system_prompt()

    def generate_sql(self, question: str) -> SQLGenerationResult:
        """
        Converts a natural language question into SQL.

        Args:
            question: User's analytical question.

        Returns:
            SQLGenerationResult containing generated SQL
            and token usage.
        """

        question = question.strip()

        if not question:
            raise ValueError("The question cannot be empty.")

        if len(question) > MAX_QUESTION_LENGTH:
            raise ValueError(f"Question exceeds {MAX_QUESTION_LENGTH} characters.")

        messages = [
            {
                "role": "system",
                "content": self.system_prompt
            },
            {
                "role": "user",
                "content": (f"Generate a T-SQL query for the following business question:\n\n {question}"
                )
            }
        ]

        # Generate SQL
        llm_response = self.llm.generate(messages)

        # Extract SQL
        sql = extract_sql(llm_response.content)

        # Preliminary validation
        validate_generated_sql(sql)

        return SQLGenerationResult(
            question=question,
            sql=sql,
            model=llm_response.model,
            prompt_tokens=llm_response.prompt_tokens,
            completion_tokens=llm_response.completion_tokens,
            total_tokens=llm_response.total_tokens
        )
