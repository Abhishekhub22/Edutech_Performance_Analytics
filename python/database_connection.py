import os
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
ROOT = Path(__file__).resolve().parents[1]
TABLES = ["courses","modules","students","attendance","assessments","student_progress"]

def get_engine():
    load_dotenv(ROOT/".env")
    return create_engine(URL.create("mysql+pymysql", os.environ["DB_USER"], os.environ["DB_PASSWORD"],
        os.getenv("DB_HOST","localhost"), int(os.getenv("DB_PORT","3306")), os.environ["DB_NAME"]))

def load_tables(source="mysql"):
    if source == "csv":
        return {t: pd.read_csv(ROOT/f"dataset/{t}.csv") for t in TABLES}
    with get_engine().connect() as con:
        return {t: pd.read_sql_table(t, con) for t in TABLES}
