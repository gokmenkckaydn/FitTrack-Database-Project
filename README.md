# FitTrack

A calorie and body-progress tracking desktop app, built with Python, [Flet](https://flet.dev/), and
MySQL — created for the **BLM2058 Database Systems** course project.

Log meals, track daily calories/macros against your goals, and record body measurements (weight, body
fat, etc.) over time to see your progress.

## Features

- **User accounts** — register/login with a hashed password (bcrypt).
- **Food search & meal logging** — log what you eat per meal (breakfast, lunch, dinner, snacks).
- **Daily nutrition summary** — calories, protein, carbs, and fat vs. your daily goals.
- **Body progress tracking** — weight, body fat %, and measurements recorded over time.
- **TDEE calculation** — estimates your daily energy expenditure using the Mifflin-St Jeor or
  Katch-McArdle formula (whichever fits the data you've entered).
- **Goal tracking & reports** — set a target weight/body fat and see projections and variance reports.

## Requirements

- Python 3.10+
- [MySQL](https://dev.mysql.com/downloads/) (MySQL Workbench is the easiest way to set up the database)

## Getting Started

1. **Set up the database.** Open `fitTrackDB.sql` in MySQL Workbench (or run it via the `mysql` CLI)
   to create the schema.

2. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure your database connection.** The app reads connection details from environment
   variables (falling back to sensible local defaults if unset):

   | Variable | Default | Description |
   |---|---|---|
   | `FITTRACK_DB_HOST` | `localhost` | MySQL host |
   | `FITTRACK_DB_USER` | `root` | MySQL user |
   | `FITTRACK_DB_PASSWORD` | *(empty)* | MySQL password — set this to your own |
   | `FITTRACK_DB_NAME` | `fitTrackDB` | Database name |

   ```powershell
   $env:FITTRACK_DB_PASSWORD = "your-mysql-password"
   ```

4. **Run it:**

   ```bash
   python main.py
   ```

5. **Sign up** for a new account from the app's register screen — there's no shared demo login,
   your data stays in your own local database.

## Project Structure

```
database.py       all MySQL access — connections, queries, and reports
main.py           app entry point and the daily/home view
login.py          login screen
register.py       registration screen
search_view.py    food search + meal logging
profile_view.py   body measurements and goals
progress_view.py  progress charts and reports
fitTrackDB.sql     database schema
```

## Built With

[Flet](https://flet.dev/) (Python UI framework) · [mysql-connector-python](https://dev.mysql.com/doc/connector-python/en/) · [bcrypt](https://pypi.org/project/bcrypt/)
