# College Admission API

A Flask API to search and manage information about US colleges.

## How to run it (Windows)

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

Then open http://127.0.0.1:5000/random

## Routes

| Method | Route | What it does |
|---|---|---|
| GET | `/random` | Shows a random college |
| GET | `/all` | Shows all colleges |
| GET | `/search?name=babson` | Searches by full or partial name |
| POST | `/add?api-key=KEY` | Adds a college (form data, `name` required) |
| PATCH | `/update-tuition/<id>?in_state=60000&api-key=KEY` | Updates tuition |
| DELETE | `/delete/<id>?api-key=KEY` | Deletes a college |

## API key

Set an `API_KEY` environment variable to use your own key.

## Data

Data comes from the US Department of Education College Scorecard.
Admission rates and SAT averages come from an earlier year than the other data.
Some values are `null` where no data is available.

## Try it

- https://college-admission-api.onrender.com/random
- https://college-admission-api.onrender.com/search?name=babson

The first request can take about a minute while the server wakes up.
