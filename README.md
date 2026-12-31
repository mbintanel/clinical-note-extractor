# Clinical Note Extractor

A small Python project that turns free-text clinical notes into structured data, stores it in a SQLite database, answers questions with SQL and shows the results in a chart.

I built it to practise Python on the kind of data I know from clinical research: short, unstructured notes where the useful information (age, sex, smoking status, allergies) is hidden in sentences.

> All data in this project is **synthetic**. The 21 notes were written for this exercise and describe no real patients.

## What it does

1. **Reads the notes** (`notes_patients_251203.txt`), one patient per line, for example:
   `51-year-old man, former smoker, hypertension. Penicillin allergy.`
2. **Extracts five fields** with plain Python string methods:
   - age
   - sex (checks "woman" before "man", because "woman" contains "man")
   - smoking status: `yes`, `former`, `no` or `unknown` (checks "non-smoker" and "former smoker" before "smoker")
   - allergy: `yes`, `no` (when the note says "Denies allergies") or `unknown`
   - allergen, when there is one
3. **Saves a clean table** to `patients_table.csv`.
4. **Builds a SQLite database** (`patients.db`) and runs 10 questions on it.
5. **Builds a dashboard** (chart.html) answering all 10 questions: 6 charts, 4 number cards and 2 tables.

## Quality check

I compared the extracted values with all 21 notes by hand. Every value matched, and so did the results of all 10 SQL queries.

## Example results
![Dashboard](dashboard.png)

| Question | Answer |
|---|---|
| Patients | 21 (12 women, 9 men) |
| Average age | 40.5 years (women 40.4, men 40.6) |
| Age range | 19 to 80 |
| Smoking status | 7 smokers, 5 former smokers, 9 non-smokers |
| Patients with a known allergy | 33.3% |
| Most common allergen | Penicillin (5 patients) |
| Smokers with an allergy | Patients 6 and 14 |

## How to run it

You need Python 3. No extra packages are required: the project only uses the standard library (`csv`, `sqlite3`, `json`). The chart loads Chart.js from the web, so you need an internet connection to see it.

```bash
python3 read_notes.py    # notes -> patients_table.csv
python3 make_db.py       # CSV -> patients.db, then prints the 10 queries
python3 make_chart.py    # database -> chart.html
```

Then open `chart.html` in your browser.

## Files

| File | Purpose |
|---|---|
| `read_notes.py` | Reads the notes, extracts the fields, writes the CSV |
| `make_db.py` | Creates the SQLite database and runs the SQL questions |
| `make_chart.py` | Queries the database and writes the chart |
| `notes_patients_251203.txt` | The 21 synthetic clinical notes |
| `patients_table.csv` | The extracted, structured table |
| `chart.html` | The resulting chart |

## What I learned

- Reading text files and splitting strings in Python
- Why the **order of checks** matters ("woman" before "man", "non-smoker" before "smoker")
- Counting with variables declared before a loop, and handling missing information as `unknown`
- Writing CSV files and loading them into SQLite
- Writing SQL with `GROUP BY`, `AVG`, `CASE WHEN` and percentages
- Checking automated results against the source data by hand

## Next steps

- More fields (diagnoses, medications)
- Automated tests for the extraction rules

---

Maria Bintanel · [LinkedIn](https://www.linkedin.com/in/maria-bintanel-b605315b)
