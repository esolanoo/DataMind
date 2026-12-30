
"""
DataMind - Text-to-SQL Engine

Translates natural language questions into SQL queries
using the semantic context and configured LLM provider.

SQL dialect: Microsoft SQL Server (T-SQL)
"""

import re
import time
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
    """Result and diagnostic information from SQL generation."""

    question: str
    sql: Optional[str]
    model: Optional[str]

    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    total_tokens: Optional[int] = None

    finish_reason: Optional[str] = None
    response_id: Optional[str] = None
    duration_seconds: Optional[float] = None

    status: str = "success"
    error: Optional[str] = None

    # Original unprocessed LLM response.
    raw_response: Optional[str] = None


class SQLGenerationError(Exception):
    """
    Exception raised when SQL extraction or validation fails.

    The result attribute preserves the generation metadata,
    including the original response and generated SQL.
    """

    def __init__(self, message: str, result: SQLGenerationResult):

        super().__init__(message)
        self.result = result


# ============================================================
# SQL EXTRACTION
# ============================================================

def extract_sql(response: str) -> str:
    """Extracts SQL from an LLM response."""

    response = response.strip()

    if not response:
        raise ValueError("The LLM returned an empty response.")

    # Extract SQL from Markdown fences.
    match = re.search(
        r"```(?:sql)?\s*(.*?)```",
        response,
        flags=re.IGNORECASE | re.DOTALL
    )

    if match:
        response = match.group(1).strip()

    # Remove optional SQL prefix.
    response = re.sub(
        r"^SQL\s*:\s*",
        "",
        response,
        flags=re.IGNORECASE
    )

    if not response:
        raise ValueError("The extracted SQL is empty.")

    return response.strip()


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
        parsed_queries = sqlglot.parse(sql, read="tsql")

    except sqlglot.errors.ParseError as error: # type: ignore
        raise ValueError(
            f"Invalid T-SQL syntax: {error}"
        ) from error

    except Exception as error:
        raise ValueError(
            f"SQL parsing failed: {error}"
        ) from error

    # Remove empty statements.
    parsed_queries = [
        query for query in parsed_queries
        if query is not None
    ]

    if len(parsed_queries) != 1:
        raise ValueError("Only one SQL statement is allowed.")

    tree = parsed_queries[0]

    # Only SELECT-like query structures are allowed.
    allowed_query_types = (
        exp.Select,
        exp.Union,
        exp.Intersect,
        exp.Except
    )

    if not isinstance(tree, allowed_query_types):
        raise ValueError("Only SELECT queries are allowed.")

    # Reject modification and administrative operations.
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
            raise ValueError(
                f"Forbidden SQL operation: {type(node).__name__}"
            )

        # Reject SELECT INTO.
        if isinstance(node, exp.Into):
            raise ValueError(
                "SELECT INTO operations are not allowed."
            )

    # Collect CTE names.
    cte_names = {
        cte.alias_or_name.lower()
        for cte in tree.find_all(exp.CTE)
    }

    # Only analytics views and local CTE references are allowed.
    tables = list(tree.find_all(exp.Table))

    if not tables:
        raise ValueError(
            "The query must reference an analytics view."
        )

    for table in tables:

        table_name = table.name.lower()
        schema_name = (table.db or "").lower()

        # Allow references to CTEs.
        if table_name in cte_names and not schema_name:
            continue

        if table_name not in ALLOWED_VIEWS:
            raise ValueError(
                f"Table or view not allowed: {table_name}"
            )

        if schema_name != ALLOWED_SCHEMA:
            raise ValueError(
                f"Only the {ALLOWED_SCHEMA} schema is allowed."
            )


# ============================================================
# TEXT-TO-SQL ENGINE
# ============================================================

class TextToSQLEngine:
    """Coordinates semantic context, generation and validation."""

    def __init__(self):

        self.llm = LLMProvider()
        self.system_prompt = get_system_prompt()

    def generate_sql(self, question: str) -> SQLGenerationResult:
        """Converts a natural language question into SQL."""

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
                "content": (
                    "Generate a T-SQL query for the following "
                    f"business question:\n\n{question}"
                )
            }
        ]

        start_time = time.perf_counter()

        # Generate SQL.
        llm_response = self.llm.generate(messages)

        duration = time.perf_counter() - start_time

        # Base diagnostic result. It is retained even if
        # extraction or validation subsequently fails.
        result = SQLGenerationResult(
            question=question,
            sql=None,
            model=llm_response.model,
            prompt_tokens=llm_response.prompt_tokens,
            completion_tokens=llm_response.completion_tokens,
            total_tokens=llm_response.total_tokens,
            finish_reason=llm_response.finish_reason,
            response_id=llm_response.response_id,
            duration_seconds=round(duration, 3),
            raw_response=llm_response.content
        )

        try:

            # Extract SQL.
            sql = extract_sql(llm_response.content)
            result.sql = sql

            # Preliminary validation.
            validate_generated_sql(sql)

            return result

        except Exception as error:

            result.status = "failed"
            result.error = str(error)

            raise SQLGenerationError(
                message=str(error),
                result=result
            ) from error
