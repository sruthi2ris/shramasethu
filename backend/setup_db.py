"""Run this script to create the MySQL database and run initial migrations."""

import subprocess
import pymysql
from epic1_core_data_models.config import settings


def create_database():
    try:
        conn = pymysql.connect(
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD,
        )
        with conn.cursor() as cursor:
            cursor.execute(
                "CREATE DATABASE IF NOT EXISTS %s "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci",
                (settings.DB_NAME,),
            )
        conn.commit()
        conn.close()
        print(f"Database '{settings.DB_NAME}' created successfully.")
    except Exception as e:
        print(f"Could not create database: {e}")


def run_migrations():
    result = subprocess.run(
        ["python", "-m", "alembic", "upgrade", "head"],
        capture_output=True, text=True,
    )
    if result.returncode == 0:
        print("Migrations applied successfully.")
    else:
        print(f"Migration error: {result.stderr}")


if __name__ == "__main__":
    create_database()
    run_migrations()
    print("Setup complete.")
