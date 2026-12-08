# SQL Fundamentals and Business Queries

Ocean Blue Sentries is a small retail database used to practise SQL filters, joins, aggregation, data changes and business calculations. The original SQL Server notebook remains available. The separate Python and SQLite workbook provides executable versions of its 25 questions, plus an order reconciliation exercise.

Run the workbook with Python 3.11:

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python workbook.py
```

Open `results/workbook.html`. The output JSON includes all query statements and executed results. Install `requirements-notebook.txt` to run the new Jupyter notebook.

Categories and shipping methods were absent from the original database; the illustrative extension supplies these explicitly for four exercises. Revenue is derived from order lines, not assumed equal to recorded order headers.
