from sqlalchemy import text

from src.database.postgres_sql import get_engine
from src.utils.logger import logger


def get_metrics():

    query = """
                SELECT *
                FROM (
                    SELECT *,
                        ROW_NUMBER() OVER (
                            PARTITION BY company, year
                            ORDER BY created_at DESC
                        ) AS rn
                    FROM financial_metrics
                ) t
                WHERE rn = 1
                ORDER BY company
            """

    try:
        engine = get_engine()

        with engine.connect() as connection:
            result = connection.execute(text(query))
            rows = [dict(row._mapping) for row in result]

        return rows

    except Exception as exc:
        logger.warning(f"Could not load metrics from PostgreSQL: {exc}")
        return []
