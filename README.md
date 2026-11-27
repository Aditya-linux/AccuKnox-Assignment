# AccuKnox Assignment

**Candidate:** Aditya Nishad  
**Role:** AI Security Engineer Trainee

This repository has the code for Problem Statement 1 and the written answers for
Problem Statements 1, 2 and 3.

## Where to find each answer

| Problem | Question | Answer |
|---------|----------|--------|
| 1 | API data retrieval and storage | [`problem_statement_1/1_books_api`](problem_statement_1/1_books_api/fetch_books.py) |
| 1 | Data processing and visualization | [`problem_statement_1/2_student_scores`](problem_statement_1/2_student_scores/scores_chart.py) |
| 1 | CSV data import to a database | [`problem_statement_1/3_csv_import`](problem_statement_1/3_csv_import/import_users.py) |
| 1 | Most complex Python code | [Written answers](docs/written_answers.md#problem-statement-1-questions-4-and-5) |
| 1 | Most complex database code | [Written answers](docs/written_answers.md#problem-statement-1-questions-4-and-5) |
| 2 | Self rating (LLM, Deep Learning, AI, ML) | [Written answers](docs/written_answers.md#1-self-rating) |
| 2 | Architecture of an LLM based chatbot | [Written answers](docs/written_answers.md#2-key-architectural-components-of-an-llm-based-chatbot) |
| 2 | Vector databases and my choice | [Written answers](docs/written_answers.md#3-vector-databases) |
| 3 | Project I am proud of and why it is hard | [Written answers](docs/written_answers.md#problem-statement-3) |
| - | Assumptions I made | [Written answers](docs/written_answers.md#assumptions) |

## Folder structure

```
problem_statement_1/
  1_books_api/
    fetch_books.py        REST API -> SQLite -> print
  2_student_scores/
    mock_api.py           small local API that serves the scores
    students.json         sample data served by the API
    scores_chart.py       API -> average -> bar chart
    scores.png            chart produced by the script
  3_csv_import/
    users.csv             sample input
    import_users.py       CSV -> SQLite
docs/
  written_answers.md      Problem Statement 2, 3 and assumptions
requirements.txt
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
cd problem_statement_1/1_books_api
python fetch_books.py
python fetch_books.py "network security"     # optional, any search term
```

Calls the Open Library search API, stores title, author and publication year in
`books.db` and prints the stored rows.

```
Fetched 20 books for 'python'
Inserted 20 new rows into books.db

ID   Title                                         Author                         Year
--------------------------------------------------------------------------------------
1    Learning Python                               Mark Lutz, David Ascher        1999
2    Python For Data Analysis                      Wes McKinney                   2012
3    Fluent Python                                 Luciano Ramalho                2015
...
```

Running it again inserts 0 rows, because a book is unique on title and author.

### 2. Data processing and visualization

This one needs two terminals, because the script reads from a small local API.

```
cd problem_statement_1/2_student_scores
python mock_api.py          # terminal 1, serves http://localhost:8000/students
python scores_chart.py      # terminal 2
```

Prints each score and the average, and saves the chart as `scores.png`.

```
Aarav      78
Diya       92
...
Average score: 79.00
Chart saved to scores.png
```

![Student scores](problem_statement_1/2_student_scores/scores.png)

### 3. CSV data import to a database

```
cd problem_statement_1/3_csv_import
python import_users.py
```

Reads `users.csv`, validates each row and inserts the valid ones into `users.db`.
The sample file has a bad email, an empty name and a duplicate on purpose, to
show how they are handled.

```
Rows read: 8
Inserted:  5
Duplicate: 1
Skipped:   2
  line 7: invalid email 'not-an-email'
  line 8: name is empty
```

## Problem Statement 2 and 3

The written answers are in [docs/written_answers.md](docs/written_answers.md).
