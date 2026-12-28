
import pytest

from core import database


@pytest.fixture
def temporary_database(tmp_path, monkeypatch):
    """
    Cria um banco temporário para cada teste.
    Não utiliza o banco financeiro real.
    """

    db_file = tmp_path / "test_database.db"

    monkeypatch.setattr(database, "DB_PATH", db_file)

    database.initialize_database()

    return db_file


def test_database_initialization(temporary_database):

    with database.get_connection() as connection:

        tables = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
        """).fetchall()

    table_names = [table[0] for table in tables]

    assert "settings" in table_names
    assert "daily_records" in table_names
    assert "work_sessions" in table_names


def test_default_settings(temporary_database):

    settings = database.get_settings()

    assert settings is not None
    assert settings[0] == pytest.approx(10.3)
    assert settings[1] == "Etanol"
    assert settings[2] == pytest.approx(4.40)


def test_save_and_retrieve_settings(temporary_database):

    database.save_settings(
        consumption=12.0,
        fuel_type="Gasolina",
        fuel_price=6.20,
        maintenance_per_km=0.15,
        wear_per_km=0.10
    )

    settings = database.get_settings()

    assert settings[0] == pytest.approx(12.0)
    assert settings[1] == "Gasolina"
    assert settings[2] == pytest.approx(6.20)
    assert settings[3] == pytest.approx(0.15)
    assert settings[4] == pytest.approx(0.10)


def test_save_and_retrieve_work_session(temporary_database):

    database.save_work_session(
        date="2026-12-28",
        start_time="08:00",
        end_time="12:00",
        gross_income=200,
        km_driven=100,
        consumption=10,
        fuel_type="Etanol",
        fuel_price=6,
        other_expenses=20,
        maintenance_per_km=0.10,
        wear_per_km=0.05
    )

    sessions = database.get_work_sessions()

    assert len(sessions) == 1

    session = sessions[0]

    assert session[1] == "2026-12-28"
    assert session[4] == pytest.approx(4)
    assert session[5] == pytest.approx(200)
    assert session[10] == pytest.approx(10)
    assert session[11] == pytest.approx(60)
    assert session[12] == pytest.approx(10)
    assert session[13] == pytest.approx(5)
    assert session[14] == pytest.approx(20)
    assert session[15] == pytest.approx(105)


def test_overnight_work_session(temporary_database):

    database.save_work_session(
        date="2026-12-28",
        start_time="22:00",
        end_time="02:00",
        gross_income=200,
        km_driven=100,
        consumption=10,
        fuel_type="Etanol",
        fuel_price=6,
        other_expenses=0,
        maintenance_per_km=0,
        wear_per_km=0
    )

    session = database.get_work_sessions()[0]

    assert session[4] == pytest.approx(4)


def test_filter_work_sessions_by_period(temporary_database):

    records = [
        ("2026-12-01", "08:00"),
        ("2026-12-15", "09:00"),
        ("2026-12-28", "10:00"),
    ]

    for date, start_time in records:

        database.save_work_session(
            date=date,
            start_time=start_time,
            end_time="12:00",
            gross_income=100,
            km_driven=50,
            consumption=10,
            fuel_type="Etanol",
            fuel_price=6,
            other_expenses=0,
            maintenance_per_km=0,
            wear_per_km=0
        )

    result = database.get_work_sessions_by_period(
        start_date="2026-12-10",
        end_date="2026-12-20"
    )

    assert len(result) == 1
    assert result[0][1] == "2026-12-15"


def test_delete_work_session(temporary_database):

    database.save_work_session(
        date="2026-12-28",
        start_time="08:00",
        end_time="12:00",
        gross_income=100,
        km_driven=50,
        consumption=10,
        fuel_type="Etanol",
        fuel_price=6,
        other_expenses=0,
        maintenance_per_km=0,
        wear_per_km=0
    )

    session = database.get_work_sessions()[0]

    database.delete_work_session(session[0])

    assert database.get_work_sessions() == []


def test_daily_record_net_income_includes_all_operational_costs(
    temporary_database
):

    database.save_daily_record(
        date="2026-12-28",
        hours=8,
        gross_income=200,
        km_driven=100,
        consumption=10,
        fuel_type="Etanol",
        fuel_price=6,
        other_expenses=20,
        maintenance_per_km=0.10,
        wear_per_km=0.05
    )

    record = database.get_daily_records()[0]

    # 200 - 60 - 10 - 5 - 20 = 105

    assert record[15] == pytest.approx(105)
