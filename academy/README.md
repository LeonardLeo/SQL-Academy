# SQL Academy

The browser academy runs on SQLite and includes 28 lessons, 200 query exercises, 40 writable labs, 20 projects and 20 Chart Studio assessments.

Run the following commands from the repository root.

```bash
python -m pip install -r academy/requirements.txt
python -m academy.app
```

Open http://127.0.0.1:8000. Your drafts and marks remain in the current browser.

## Study resources

- [Lessons and exercises](CURRICULUM.md)
- [Business projects](PROJECTS.md)
- [Chart Studio](CHART-STUDIO.md)
- [Database engineering](ENGINEERING.md)
- [PostgreSQL and SQL Server](ENGINES.md)

The synthetic retail data uses integer cents for monetary amounts. Revenue is after discounts and before returns unless the question says otherwise. Completed orders are the default population for sales measures. Payments, returns and sales are separate records.

For larger database exercises run `python -m academy.export training-large.sqlite --seed 117 --scale 20`. For a measured index experiment run `python -m academy.performance --scale 5 --seed 42`.

This is a local learning tool. Do not expose the development server to the network.
