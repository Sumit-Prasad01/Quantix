from fastapi import APIRouter
from sqlalchemy import text

from src.database.postgres_sql import get_engine


router = APIRouter()

@router.get("/metrics")
def get_metrics():

    engine = get_engine()

    query = """
                SELECT * 
                FROM (
                    SELECT *,
                        ROW_NUMBER() OVER(
                                PARTITION BY company, year
                                ORDER BY created_at DESC
                        ) AS rn
                    FROM finalcial_metrics
                )t
                WHERE rn = 1
                ORDER BY COMPANY
            """


    with engine.connect() as connection:
        result = connection.execute(text(query))
        rows = [dict(row._mapping) for row in result]


    return rows