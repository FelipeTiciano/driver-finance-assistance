# Driver Finance Assistance

**A desktop financial management application designed for ride-hailing drivers.**

Driver Finance Assistance is a Python desktop application designed to help ride-hailing drivers monitor their earnings, operational expenses, and actual net income.

The project focuses on providing a practical and organized way to understand the financial performance of each work session and track financial results over time.

## Features

- **Financial Dashboard:** Overview of gross revenue, expenses, and net income.
- **Work Session Management:** Register work sessions, working hours, distance driven, and earnings.
- **Operational Cost Calculation:** Automatic calculation of fuel, maintenance, vehicle wear, and additional expenses.
- **Financial History:** Review and manage previously registered work sessions.
- **Data Visualization:** Daily gross revenue and net income charts.
- **PDF Reports:** Generate financial reports for analysis and record keeping.
- **Custom Settings:** Configure fuel consumption, fuel prices, and operational cost parameters.
- **Local Database:** Store financial records using SQLite.

## Current Release

**Latest published version: [1.0.0](https://github.com/FelipeTiciano/driver-finance-assistance/releases/tag/v1.0.0)**

Version 1.0.0 is the first published release of the application. The project is functional and may receive future fixes, refinements, and new features.

[View all releases](https://github.com/FelipeTiciano/driver-finance-assistance/releases)

## Privacy, storage and backups

- The SQLite database is stored locally in `%LOCALAPPDATA%\\DriverFinanceAssistance\\data\\uber_finance.db` on Windows.
- The database is not encrypted by the application. Anyone who can access the same Windows account and its files may be able to read the financial records.
- Use a password or PIN for your Windows account, keep Windows updated, and do not share the database file publicly.
- Close the application before manually copying the database to a backup location. Keep backups in a private, access-controlled location.
- Do not commit database files, generated reports containing personal information, or executable builds to the repository.
- The application does not implement cloud synchronization or account-based access control.

## Technologies

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| CustomTkinter | Desktop graphical interface |
| SQLite | Local database |
| Matplotlib | Financial charts and visualization |
| ReportLab | PDF report generation |
| PyInstaller | Executable packaging |
| Pytest | Automated tests |

## Project Structure

```text
driver-finance-assistance/
│
├── core/
│   ├── branding.py
│   ├── calculations.py
│   └── database.py
│
├── screens/
│   ├── daily_entry.py
│   ├── dashboard.py
│   ├── history.py
│   ├── reports.py
│   ├── settings.py
│   └── work_session.py
│
├── main.py
├── requirements.txt
└── README.md
```

## Installation

### Requirements

- Python 3.10 or newer
- Git

### 1. Clone the repository

```bash
git clone https://github.com/FelipeTiciano/driver-finance-assistance.git
```

### 2. Navigate to the project directory

```bash
cd driver-finance-assistance
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.\\.venv\\Scripts\\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python main.py
```

## Automated Tests

The project includes automated tests written with Pytest, including tests for core financial calculations.

Run the test suite from the project root:

```bash
python -m pytest
```

## Development Status

The application has a published **1.0.0** release. Future work may include:

- Expanded automated test coverage;
- Enhanced financial analytics;
- Data backup and export improvements;
- Interface and usability refinements.

## Project Goals

This project was developed as a practical software development initiative, combining Python programming, desktop application architecture, database management, financial calculations, and data visualization.

It is also part of my ongoing learning journey in Software Analysis and Development.

## Author

**Felipe Ticiano Foltram**

- GitHub: [@FelipeTiciano](https://github.com/FelipeTiciano)

---

*Built with Python and a focus on practical financial control.*
