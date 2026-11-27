# AccuKnox Assignment

Submission for the AI Security Engineer Trainee role.

## Layout

```
problem1/
  books_api/        fetch books from a REST API -> SQLite -> print
  student_scores/   fetch scores from an API -> average -> bar chart
  csv_import/       read users.csv -> SQLite
docs/
  answers.md        written answers (Problem Statement 2 and 3) and assumptions
```

## Setup

Python 3.9 or newer.

```
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Problem Statement 1

### 1. API data retrieval and storage

```
cd problem1/books_api
python fetch_books.py
python fetch_books.py "network security"
```

Calls the Open Library search API, stores title, author and publication year in
`books.db` and prints the table.

### 2. Data processing and visualization

Two terminals:

```
cd problem1/student_scores
python mock_api.py          # terminal 1, serves http://localhost:8000/students
python scores_chart.py      # terminal 2
```

Prints each score and the average, and saves the chart as `scores.png`.

![Student scores](problem1/student_scores/scores.png)

### 3. CSV import to a database

```
cd problem1/csv_import
python import_users.py
```

Reads `users.csv`, validates each row and inserts into `users.db`. The sample
file has a bad email, an empty name and a duplicate on purpose, to show how they
are handled.

## Written answers

See [docs/answers.md](docs/answers.md).
