"""Business questions for the BabsonAI Labs database."""

import marimo

__generated_with = "0.24.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import duckdb
    import marimo as mo

    return duckdb, mo


@app.cell
def _(duckdb, mo):
    database = mo.notebook_dir() / "database.duckdb"
    as_of = "2026-11-08"

    def ask(sql):
        with duckdb.connect(database, read_only=True) as _con:
            return _con.sql(sql).pl()

    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # BabsonAI Labs — Part B

    Scenario A. Reporting date: 2026-11-08, matching Part A.

    The answers below are not run until the prediction is committed.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 1. Which projects have used the largest share of their budgets?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 2. Which tasks are overdue and unfinished, and who is assigned to them?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 3. How many hours does each person commit to active projects, and who is above 40?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 4. Which expense categories exceed the average category total over the last 90 days?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 5. Which projects have no expenses?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 6. How many tasks and how much spending does each project have?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 7. Which tasks are assigned to someone outside their project?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 8. How many direct reports does each manager have, and how many hours do they commit?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 9. What share of completed tasks finished on time in each project?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 10. How did spending change between the latest 30 days and the preceding 30 days?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # How I Know These Numbers Are Right
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Working With the Agent
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Reading It Back

    **Question:** Question 2, overdue tasks and their assignees.

    **Prediction before running the joins:**

    I expect 300 rows before filtering for overdue tasks. Each of the 300 tasks belongs to one project, so the project join should keep one row per task. Each task can match at most one person, and the left join keeps tasks with no assignee, so that join should not add or remove rows.

    **Actual joined row count:**

    **Comparison with the prediction:**

    **What one row of the final result means:**
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Going Further
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Time Spent
    """)
    return


if __name__ == "__main__":
    app.run()
