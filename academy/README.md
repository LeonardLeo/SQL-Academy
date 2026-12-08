# Ocean Blue Sentries SQL Academy

A local, executable SQL course using a deterministic fictional retail business. The original notebooks and offline workbook remain available in the repository root. This course uses SQLite, not SQL Server; dialect differences are identified in the lessons.

The expanded training database is separate from the historical 15-order exercise dataset. Money is expressed in integer cents; line revenue is after discounts and before returns. Completed orders are the default scope for commercial analysis, unless a question says otherwise. Payment settlement is not automatically equal to revenue. Date values use ISO text; dates outside the order calendar may occur for returns and shipments.

Run from the repository root:

```bash
python -m pip install -r academy/requirements.txt
python -m academy.app
```

Open http://127.0.0.1:8000. Local training only; not a multi-user or publicly hosted service.

## Study resources

- [Full curriculum](CURRICULUM.md)
- [Independent projects and rubrics](PROJECTS.md)
- [Database engineering and performance guide](ENGINEERING.md)

Export a larger database with `python -m academy.export training-large.sqlite --seed 117 --scale 5`. The interactive academy uses its standard dataset; graded queries are also checked on a separately generated dataset with twice as many orders. For the measured index experiment, run `python -m academy.performance --scale 5 --seed 42`.
