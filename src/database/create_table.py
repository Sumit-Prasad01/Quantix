from sqlalchemy import text

from src.database.postgres_sql import create_database, get_engine
from src.utils.logger import logger


def create_tables() -> None:

    engine = get_engine()

    query = """
                CREATE TABLE IF NOT EXISTS financial_metrics (
                        id SERIAL PRIMARY KEY,
                        company VARCHAR(100),
                        year VARCHAR(10),
                        revenue TEXT,
                        net_income TEXT,
                        operating_income TEXT,
                        cash_flow TEXT,
                        total_assets TEXT,
                        total_liabilities TEXT,
                        risk_factors TEXT,
                        growth_drivers TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
            """

    with engine.begin() as connection:
        connection.execute(text(query))

    logger.info("financial_metrics table created.")


if __name__ == "__main__":
    create_database()
    create_tables()
