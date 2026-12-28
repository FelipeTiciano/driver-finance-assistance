
import sqlite3
import sys
import shutil
import os

from pathlib import Path
from datetime import datetime, timedelta


# CONFIGURAÇÃO DO BANCO

APP_NAME = "DriverFinanceAssistance"

LOCAL_APP_DATA = Path(
    os.environ.get(
        "LOCALAPPDATA",
        str(Path.home() / "AppData" / "Local")
    )
)

DATA_DIR = LOCAL_APP_DATA / APP_NAME / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "uber_finance.db"


# MIGRAÇÃO DO BANCO ANTIGO

def migrate_legacy_database():

    if DB_PATH.exists():
        return

    candidates = []

    if getattr(sys, "frozen", False):

        executable_dir = Path(sys.executable).resolve().parent
        bundle_dir = Path(__file__).resolve().parent.parent

        candidates.append(
            executable_dir / "data" / "uber_finance.db"
        )

        candidates.append(
            bundle_dir / "data" / "uber_finance.db"
        )

    else:

        project_dir = Path(__file__).resolve().parent.parent

        candidates.append(
            project_dir / "data" / "uber_finance.db"
        )

    for legacy_path in candidates:

        if legacy_path.exists():

            shutil.copy2(
                legacy_path,
                DB_PATH
            )

            break


migrate_legacy_database()


def get_connection():
    return sqlite3.connect(DB_PATH)


# INICIALIZAÇÃO DO BANCO

def initialize_database():

    with get_connection() as connection:

        # Configurações gerais

        connection.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                consumption REAL NOT NULL DEFAULT 10.3,
                fuel_type TEXT NOT NULL DEFAULT 'Etanol',
                fuel_price REAL NOT NULL DEFAULT 4.40,
                maintenance_per_km REAL NOT NULL DEFAULT 0,
                wear_per_km REAL NOT NULL DEFAULT 0
            )
        """)

        connection.execute("""
            INSERT OR IGNORE INTO settings (id)
            VALUES (1)
        """)

        # Diárias antigas

        connection.execute("""
            CREATE TABLE IF NOT EXISTS daily_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                hours REAL NOT NULL,
                gross_income REAL NOT NULL,
                km_driven REAL NOT NULL,
                consumption REAL NOT NULL,
                fuel_type TEXT NOT NULL,
                fuel_price REAL NOT NULL,
                liters_used REAL NOT NULL DEFAULT 0,
                fuel_cost REAL NOT NULL,
                maintenance_per_km REAL NOT NULL DEFAULT 0,
                wear_per_km REAL NOT NULL DEFAULT 0,
                maintenance_cost REAL NOT NULL DEFAULT 0,
                wear_cost REAL NOT NULL DEFAULT 0,
                other_expenses REAL NOT NULL DEFAULT 0,
                net_income REAL NOT NULL
            )
        """)

        # Migração de bancos antigos

        columns = {
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(daily_records)"
            ).fetchall()
        }

        new_columns = {
            "liters_used": "REAL NOT NULL DEFAULT 0",
            "maintenance_per_km": "REAL NOT NULL DEFAULT 0",
            "wear_per_km": "REAL NOT NULL DEFAULT 0",
            "maintenance_cost": "REAL NOT NULL DEFAULT 0",
            "wear_cost": "REAL NOT NULL DEFAULT 0"
        }

        for name, data_type in new_columns.items():

            if name not in columns:
                connection.execute(
                    f"ALTER TABLE daily_records ADD COLUMN {name} {data_type}"
                )

        # Tabela de turnos individuais

        connection.execute("""
            CREATE TABLE IF NOT EXISTS work_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                hours REAL NOT NULL,
                gross_income REAL NOT NULL,
                km_driven REAL NOT NULL,
                consumption REAL NOT NULL,
                fuel_type TEXT NOT NULL,
                fuel_price REAL NOT NULL,
                liters_used REAL NOT NULL,
                fuel_cost REAL NOT NULL,
                maintenance_cost REAL NOT NULL,
                wear_cost REAL NOT NULL,
                other_expenses REAL NOT NULL,
                net_income REAL NOT NULL
            )
        """)


# CONFIGURAÇÕES

def get_settings():

    with get_connection() as connection:
        return connection.execute("""
            SELECT
                consumption,
                fuel_type,
                fuel_price,
                maintenance_per_km,
                wear_per_km
            FROM settings
            WHERE id = 1
        """).fetchone()


def save_settings(
    consumption,
    fuel_type,
    fuel_price,
    maintenance_per_km,
    wear_per_km
):

    with get_connection() as connection:
        connection.execute("""
            UPDATE settings
            SET
                consumption = ?,
                fuel_type = ?,
                fuel_price = ?,
                maintenance_per_km = ?,
                wear_per_km = ?
            WHERE id = 1
        """, (
            consumption,
            fuel_type,
            fuel_price,
            maintenance_per_km,
            wear_per_km
        ))


# DIÁRIAS

def save_daily_record(
    date,
    hours,
    gross_income,
    km_driven,
    consumption,
    fuel_type,
    fuel_price,
    other_expenses,
    maintenance_per_km,
    wear_per_km
):

    liters_used = km_driven / consumption
    fuel_cost = liters_used * fuel_price

    maintenance_cost = km_driven * maintenance_per_km
    wear_cost = km_driven * wear_per_km

    net_income = (
        gross_income
        - fuel_cost
        - maintenance_cost
        - wear_cost
        - other_expenses
    )

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO daily_records (
                date,
                hours,
                gross_income,
                km_driven,
                consumption,
                fuel_type,
                fuel_price,
                liters_used,
                fuel_cost,
                maintenance_per_km,
                wear_per_km,
                maintenance_cost,
                wear_cost,
                other_expenses,
                net_income
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            date,
            hours,
            gross_income,
            km_driven,
            consumption,
            fuel_type,
            fuel_price,
            liters_used,
            fuel_cost,
            maintenance_per_km,
            wear_per_km,
            maintenance_cost,
            wear_cost,
            other_expenses,
            net_income
        ))


def get_daily_records():

    with get_connection() as connection:
        return connection.execute("""
            SELECT *
            FROM daily_records
            ORDER BY date DESC, id DESC
        """).fetchall()


def delete_daily_record(record_id):

    with get_connection() as connection:
        connection.execute(
            "DELETE FROM daily_records WHERE id = ?",
            (record_id,)
        )


# TURNOS DE TRABALHO

def save_work_session(
    date,
    start_time,
    end_time,
    gross_income,
    km_driven,
    consumption,
    fuel_type,
    fuel_price,
    other_expenses,
    maintenance_per_km,
    wear_per_km
):

    start = datetime.strptime(start_time, "%H:%M")
    end = datetime.strptime(end_time, "%H:%M")

    # Permite turnos que terminam depois da meia-noite

    if end <= start:
        end += timedelta(days=1)

    hours = (end - start).total_seconds() / 3600

    if consumption <= 0:
        raise ValueError("O consumo precisa ser maior que zero.")

    liters_used = km_driven / consumption
    fuel_cost = liters_used * fuel_price

    maintenance_cost = km_driven * maintenance_per_km
    wear_cost = km_driven * wear_per_km

    net_income = (
        gross_income
        - fuel_cost
        - maintenance_cost
        - wear_cost
        - other_expenses
    )

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO work_sessions (
                date,
                start_time,
                end_time,
                hours,
                gross_income,
                km_driven,
                consumption,
                fuel_type,
                fuel_price,
                liters_used,
                fuel_cost,
                maintenance_cost,
                wear_cost,
                other_expenses,
                net_income
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            date,
            start_time,
            end_time,
            hours,
            gross_income,
            km_driven,
            consumption,
            fuel_type,
            fuel_price,
            liters_used,
            fuel_cost,
            maintenance_cost,
            wear_cost,
            other_expenses,
            net_income
        ))


def get_work_sessions():

    with get_connection() as connection:
        return connection.execute("""
            SELECT *
            FROM work_sessions
            ORDER BY date DESC, start_time DESC, id DESC
        """).fetchall()


def get_work_sessions_by_period(
    start_date=None,
    end_date=None
):

    query = """
        SELECT *
        FROM work_sessions
        WHERE 1=1
    """

    parameters = []

    if start_date:
        query += " AND date >= ?"
        parameters.append(start_date)

    if end_date:
        query += " AND date <= ?"
        parameters.append(end_date)

    query += " ORDER BY date DESC, start_time DESC, id DESC"

    with get_connection() as connection:
        return connection.execute(
            query,
            parameters
        ).fetchall()


def delete_work_session(session_id):

    with get_connection() as connection:
        connection.execute(
            "DELETE FROM work_sessions WHERE id = ?",
            (session_id,)
        )
