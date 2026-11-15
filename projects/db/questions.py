"""Business questions for the BabsonAI Labs database."""

import marimo

__generated_with = "0.24.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import csv
    from datetime import date, timedelta
    from decimal import Decimal
    import altair as alt
    import duckdb
    import marimo as mo
    import polars as pl
    return alt, csv, date, Decimal, duckdb, mo, pl, timedelta


@app.cell
def _(date, duckdb, mo):
    database = mo.notebook_dir() / "database.duckdb"
    as_of = date(2026, 11, 8)

    def ask(sql):
        with duckdb.connect(database, read_only=True) as _con:
            return _con.sql(sql).pl()
    return as_of, ask, database


@app.cell
def _(as_of, mo, timedelta):
    mo.md(f"""
    # BabsonAI Labs — Part B

    Scenario A. Reporting date: **{as_of}**, matching Part A.
    The records are fictional and end on this date.

    The last 90 days are **{as_of - timedelta(days=89)} through {as_of}**, inclusive.
    The latest 30 days are **{as_of - timedelta(days=29)} through {as_of}**;
    the preceding 30 days are **{as_of - timedelta(days=59)} through {as_of - timedelta(days=30)}**.
    Overdue means due before the reporting date and unfinished on that date.
    Hours mean weekly commitments, not hours actually worked.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 1. Which projects have used the largest share of their budgets?
    """)
    return


@app.cell
def _(as_of, ask):
    q1 = ask(f"""
    SELECT project_id, project_name, budget, total_spent,
           remaining_budget, percent_spent
    FROM weekly_project_spending
    ORDER BY percent_spent DESC, project_id
    """)
    print("Question 1")
    print(q1)
    q1
    return (q1,)


@app.cell
def _(mo, q1):
    _top = q1.row(0, named=True)
    mo.md(f"{_top['project_name']} has used the largest budget share: "
          f"${_top['total_spent']:,.2f} of ${_top['budget']:,.2f}, or "
          f"{_top['percent_spent']:.2f}%; the table includes all {q1.height} projects using Part A's spending view.")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2. Which tasks are overdue and unfinished, and who is assigned to them?
    """)
    return


@app.cell
def _(as_of, ask):
    q2 = ask(f"""
    SELECT t.task_id, t.description, p.project_name,
           COALESCE(pe.first_name || ' ' || pe.last_name, 'Unassigned') AS assignee,
           t.due_date
    FROM tasks AS t
    JOIN projects AS p ON t.project_id = p.project_id
    LEFT JOIN people AS pe ON t.assignee_id = pe.person_id
    WHERE t.created_date <= DATE '{as_of}'
      AND t.due_date < DATE '{as_of}'
      AND (t.completed_date IS NULL OR t.completed_date > DATE '{as_of}')
    ORDER BY t.due_date, t.task_id
    """)
    print("Question 2")
    print(q2)
    q2
    return (q2,)


@app.cell
def _(mo, q2):
    _unassigned = q2.filter(q2["assignee"] == "Unassigned").height
    mo.md(f"There are {q2.height} overdue unfinished tasks as of the reporting date, "
          f"including {_unassigned} with no assignee; tasks due on the reporting date are not counted as overdue.")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3. How many hours does each person commit to active projects, and who is above 40?
    """)
    return


@app.cell
def _(as_of, ask):
    q3 = ask(f"""
    SELECT pe.person_id, pe.first_name || ' ' || pe.last_name AS person,
           COALESCE(SUM(CASE WHEN p.status = 'active' AND p.start_date <= DATE '{as_of}'
                             THEN a.weekly_hours ELSE 0 END), 0) AS weekly_hours,
           COALESCE(SUM(CASE WHEN p.status = 'active' AND p.start_date <= DATE '{as_of}'
                             THEN a.weekly_hours ELSE 0 END), 0) > 40 AS above_40
    FROM people AS pe
    LEFT JOIN project_assignments AS a
      ON pe.person_id = a.person_id AND a.joined_date <= DATE '{as_of}'
    LEFT JOIN projects AS p ON a.project_id = p.project_id
    WHERE pe.start_date <= DATE '{as_of}'
    GROUP BY pe.person_id, pe.first_name, pe.last_name
    ORDER BY weekly_hours DESC, pe.person_id
    """)
    print("Question 3")
    print(q3)
    q3
    return (q3,)


@app.cell
def _(mo, q3):
    _overloaded = []
    for _row in q3.iter_rows(named=True):
        if _row["above_40"]:
            _overloaded.append(f"{_row['person']} ({_row['weekly_hours']} hours)")
    _names = "; ".join(_overloaded) if _overloaded else "none"
    mo.md(f"Of {q3.height} people, {len(_overloaded)} have more than 40 weekly hours "
          f"committed to active projects: {_names}.")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4. Which expense categories exceed the average category total over the last 90 days?
    """)
    return


@app.cell
def _(as_of, ask):
    q4 = ask(f"""
    WITH category_totals AS (
        SELECT category, SUM(amount) AS total_spent
        FROM expenses
        WHERE expense_date BETWEEN DATE '{as_of}' - INTERVAL 89 DAY AND DATE '{as_of}'
        GROUP BY category
    )
    SELECT category, total_spent,
           (SELECT AVG(total_spent) FROM category_totals) AS average_category_total
    FROM category_totals
    WHERE total_spent > (SELECT AVG(total_spent) FROM category_totals)
    ORDER BY total_spent DESC, category
    """)
    print("Question 4")
    print(q4)
    q4
    return (q4,)


@app.cell
def _(mo, q4):
    _items = []
    for _row in q4.iter_rows(named=True):
        _items.append(f"{_row['category']} (${_row['total_spent']:,.2f})")
    if q4.height:
        _average = q4["average_category_total"][0]
        _sentence = (f"{q4.height} categories exceed the ${_average:,.2f} average of categories "
                     f"with spending in the last 90 days: {', '.join(_items)}.")
    else:
        _sentence = "0 categories exceed the average category total in the last 90 days."
    mo.md(_sentence)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5. Which projects have no expenses?
    """)
    return


@app.cell
def _(as_of, ask):
    q5 = ask(f"""
    SELECT p.project_id, p.project_name, p.status
    FROM projects AS p
    WHERE p.start_date <= DATE '{as_of}'
      AND NOT EXISTS (
          SELECT 1 FROM expenses AS e
          WHERE e.project_id = p.project_id AND e.expense_date <= DATE '{as_of}'
      )
    ORDER BY p.project_id
    """)
    print("Question 5")
    print(q5)
    q5
    return (q5,)


@app.cell
def _(mo, q5):
    _names = ", ".join(q5["project_name"].to_list()) if q5.height else "none"
    mo.md(f"{q5.height} projects have no recorded expenses through the reporting date: {_names}.")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 6. How many tasks and how much spending does each project have?
    """)
    return


@app.cell
def _(as_of, ask):
    q6 = ask(f"""
    WITH task_totals AS (
        SELECT project_id, COUNT(*) AS task_count
        FROM tasks
        WHERE created_date <= DATE '{as_of}'
        GROUP BY project_id
    ), expense_totals AS (
        SELECT project_id, SUM(amount) AS total_expenses
        FROM expenses
        WHERE expense_date <= DATE '{as_of}'
        GROUP BY project_id
    )
    SELECT p.project_id, p.project_name,
           COALESCE(t.task_count, 0) AS task_count,
           COALESCE(e.total_expenses, 0) AS total_expenses
    FROM projects AS p
    LEFT JOIN task_totals AS t ON p.project_id = t.project_id
    LEFT JOIN expense_totals AS e ON p.project_id = e.project_id
    WHERE p.start_date <= DATE '{as_of}'
    ORDER BY p.project_id
    """)
    print("Question 6")
    print(q6)
    q6
    return (q6,)


@app.cell
def _(mo, q6):
    mo.md(f"The {q6.height} project rows account for {q6['task_count'].sum()} tasks "
          f"and ${q6['total_expenses'].sum():,.2f} in expenses; tasks and expenses "
          "are totaled separately before joining so neither total is multiplied.")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 7. Which tasks are assigned to someone outside their project?
    """)
    return


@app.cell
def _(as_of, ask):
    q7 = ask(f"""
    SELECT t.task_id, p.project_name, pe.person_id,
           pe.first_name || ' ' || pe.last_name AS assignee
    FROM tasks AS t
    JOIN projects AS p ON t.project_id = p.project_id
    JOIN people AS pe ON t.assignee_id = pe.person_id
    LEFT JOIN project_assignments AS a
      ON a.person_id = t.assignee_id AND a.project_id = t.project_id
    WHERE t.created_date <= DATE '{as_of}' AND a.person_id IS NULL
    ORDER BY t.task_id
    """)
    print("Question 7")
    print(q7)
    q7
    return (q7,)


@app.cell
def _(mo, q7):
    _ids = q7["task_id"].to_list()
    assert _ids == [299, 300], f"Expected tasks 299 and 300, found {_ids}"
    mo.md(f"{q7.height} tasks break the project-membership rule: tasks 299 and 300 "
          "assign person 25 to projects 1 and 2 even though that person is on neither project, "
          "matching the two intentional errors documented in Part A.")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 8. How many direct reports does each manager have, and how many hours do they commit?
    """)
    return


@app.cell
def _(as_of, ask):
    q8 = ask(f"""
    WITH report_hours AS (
        SELECT pe.person_id, pe.manager_id,
               COALESCE(SUM(a.weekly_hours), 0) AS weekly_hours
        FROM people AS pe
        LEFT JOIN project_assignments AS a
          ON pe.person_id = a.person_id AND a.joined_date <= DATE '{as_of}'
        WHERE pe.start_date <= DATE '{as_of}'
        GROUP BY pe.person_id, pe.manager_id
    )
    SELECT m.person_id AS manager_id, m.first_name || ' ' || m.last_name AS manager,
           COUNT(r.person_id) AS direct_reports,
           SUM(r.weekly_hours) AS reports_weekly_hours
    FROM people AS m
    JOIN report_hours AS r ON m.person_id = r.manager_id
    GROUP BY m.person_id, m.first_name, m.last_name
    ORDER BY direct_reports DESC, m.person_id
    """)
    print("Question 8")
    print(q8)
    q8
    return (q8,)


@app.cell
def _(mo, q8):
    _top = q8.row(0, named=True)
    mo.md(f"There are {q8.height} managers with {q8['direct_reports'].sum()} direct-report "
          f"relationships in total; {_top['manager']} has {_top['direct_reports']} direct reports "
          f"committing {_top['reports_weekly_hours']} weekly hours across all project statuses, "
          "excluding the manager's own hours.")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 9. What share of completed tasks finished on time in each project?
    """)
    return


@app.cell
def _(as_of, ask):
    q9 = ask(f"""
    SELECT p.project_id, p.project_name, COUNT(t.task_id) AS completed_tasks,
           SUM(CASE WHEN t.completed_date <= t.due_date THEN 1 ELSE 0 END) AS on_time_tasks,
           ROUND(100.0 * SUM(CASE WHEN t.completed_date <= t.due_date THEN 1 ELSE 0 END)
                 / NULLIF(COUNT(t.task_id), 0), 2) AS on_time_percent
    FROM projects AS p
    LEFT JOIN tasks AS t ON p.project_id = t.project_id
      AND t.completed_date <= DATE '{as_of}'
    WHERE p.start_date <= DATE '{as_of}'
    GROUP BY p.project_id, p.project_name
    ORDER BY on_time_percent DESC NULLS LAST, completed_tasks DESC, p.project_id
    """)
    print("Question 9")
    print(q9)
    q9
    return (q9,)


@app.cell
def _(mo, q9):
    _completed = q9["completed_tasks"].sum()
    _on_time = q9["on_time_tasks"].sum()
    _rate = 100 * _on_time / _completed if _completed else 0
    _no_completed = q9.filter(q9["completed_tasks"] == 0).height
    mo.md(f"Across all projects, {_on_time} of {_completed} completed tasks finished on or "
          f"before their due dates ({_rate:.2f}%); {_no_completed} projects have no completed "
          "tasks and therefore have no on-time percentage. "
          "The generator places completion dates on or before due dates, so the 100% result "
          "reflects that data assumption rather than proof of real-world performance.")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 10. How did spending change between the latest 30 days and the preceding 30 days?
    """)
    return


@app.cell
def _(as_of, ask):
    q10 = ask(f"""
    WITH periods AS (
        SELECT COALESCE(SUM(CASE
                   WHEN expense_date BETWEEN DATE '{as_of}' - INTERVAL 29 DAY AND DATE '{as_of}'
                   THEN amount ELSE 0 END), 0) AS latest_30_days,
               COALESCE(SUM(CASE
                   WHEN expense_date BETWEEN DATE '{as_of}' - INTERVAL 59 DAY
                                         AND DATE '{as_of}' - INTERVAL 30 DAY
                   THEN amount ELSE 0 END), 0) AS preceding_30_days
        FROM expenses
        WHERE expense_date BETWEEN DATE '{as_of}' - INTERVAL 59 DAY AND DATE '{as_of}'
    )
    SELECT latest_30_days, preceding_30_days,
           latest_30_days - preceding_30_days AS dollar_change,
           ROUND(100.0 * (latest_30_days - preceding_30_days)
                 / NULLIF(preceding_30_days, 0), 2) AS percent_change
    FROM periods
    """)
    print("Question 10")
    print(q10)
    q10
    return (q10,)


@app.cell
def _(mo, q10):
    _period = q10.row(0, named=True)
    _percentage = "undefined because prior spending was zero"
    if _period["percent_change"] is not None:
        _percentage = f"{_period['percent_change']:+.2f}%"
    mo.md(f"Spending was ${_period['latest_30_days']:,.2f} in the latest 30 days versus "
          f"${_period['preceding_30_days']:,.2f} in the preceding 30 days, a change of "
          f"${_period['dollar_change']:+,.2f} ({_percentage}); the two inclusive windows do not overlap.")
    return


@app.cell
def _(mo):
    mo.md(r"""
    # How I Know These Numbers Are Right

    Question 6 is checked a second way by reading the original CSV files and adding
    each project's tasks and expenses with Python loops. This is independent of the
    SQL joins. Every project's count and money total must agree, not only the overall
    total. A deliberate $1 error is also tried to confirm that this check catches a
    wrong answer.
    """)
    return


@app.cell
def _(as_of, csv, database, Decimal, pl, q6):
    csv_project_totals = {}
    with (database.parent / "data/projects.csv").open(newline="", encoding="utf-8") as _file:
        for _row in csv.DictReader(_file):
            if _row["start_date"] <= str(as_of):
                csv_project_totals[int(_row["project_id"])] = {"tasks": 0, "expenses": Decimal("0.00")}
    with (database.parent / "data/tasks.csv").open(newline="", encoding="utf-8") as _file:
        for _row in csv.DictReader(_file):
            if _row["created_date"] <= str(as_of):
                csv_project_totals[int(_row["project_id"])]["tasks"] += 1
    with (database.parent / "data/expenses.csv").open(newline="", encoding="utf-8") as _file:
        for _row in csv.DictReader(_file):
            if _row["expense_date"] <= str(as_of):
                csv_project_totals[int(_row["project_id"])]["expenses"] += Decimal(_row["amount"])

    def check_project_totals(answer, expected):
        assert answer.height == len(expected), "Wrong number of project rows"
        assert set(answer["project_id"].to_list()) == set(expected), "Wrong project IDs"
        for row in answer.iter_rows(named=True):
            source = expected[row["project_id"]]
            assert row["task_count"] == source["tasks"], f"Wrong task count for project {row['project_id']}"
            assert row["total_expenses"] == source["expenses"], f"Wrong expenses for project {row['project_id']}"

    check_project_totals(q6, csv_project_totals)
    _comparisons = []
    for _row in q6.iter_rows(named=True):
        _source = csv_project_totals[_row["project_id"]]
        _comparisons.append({"project_id": _row["project_id"],
                             "sql_tasks": _row["task_count"], "csv_tasks": _source["tasks"],
                             "sql_expenses": _row["total_expenses"], "csv_expenses": _source["expenses"]})
    project_check = pl.DataFrame(_comparisons)
    print("PASS: Question 6 agrees with the CSV counts and totals for every project.")
    print(project_check)
    project_check
    return check_project_totals, csv_project_totals, project_check


@app.cell
def _(check_project_totals, csv_project_totals, mo, pl, q6):
    _wrong_answer = q6.with_columns((pl.col("total_expenses") + 1).alias("total_expenses"))
    mutation_detected = False
    try:
        check_project_totals(_wrong_answer, csv_project_totals)
    except AssertionError:
        mutation_detected = True
    assert mutation_detected, "The check failed to catch a wrong answer"
    print("PASS: the same check rejects an answer with $1 added to each project's expenses.")
    mo.md("**Check sensitivity:** adding $1 to each project's expenses fails the same comparison, as expected.")
    return (mutation_detected,)


@app.cell
def _(mo):
    mo.md(r"""
    Question 2 is checked independently from `tasks.csv`: select overdue unfinished
    tasks with Python date comparisons, then compare both the count and the exact
    task IDs with the SQL answer. Both methods use the same reporting date.
    """)
    return


@app.cell
def _(as_of, csv, database, pl, q2):
    _csv_overdue = []
    with (database.parent / "data/tasks.csv").open(newline="", encoding="utf-8") as _file:
        for _row in csv.DictReader(_file):
            if (_row["created_date"] <= str(as_of) and _row["due_date"] < str(as_of)
                    and (not _row["completed_date"] or _row["completed_date"] > str(as_of))):
                _csv_overdue.append(int(_row["task_id"]))
    assert q2.height == len(_csv_overdue), "Overdue counts disagree"
    assert set(q2["task_id"].to_list()) == set(_csv_overdue), "Overdue task IDs disagree"
    overdue_check = pl.DataFrame({"method": ["SQL joins", "Python CSV loop"],
                                 "overdue_tasks": [q2.height, len(_csv_overdue)]})
    print("PASS: Question 2 agrees with the independent CSV count and task IDs.")
    print(overdue_check)
    overdue_check
    return (overdue_check,)


@app.cell
def _(mo):
    mo.md(r"""
    The other date rule from Part A is checked too: no task may be assigned before its assignee started.
    """)
    return


@app.cell
def _(as_of, ask, mo):
    assignment_date_errors = ask(f"""
        SELECT t.task_id, t.assigned_date, pe.start_date
        FROM tasks AS t
        JOIN people AS pe ON t.assignee_id = pe.person_id
        WHERE t.created_date <= DATE '{as_of}' AND t.assigned_date < pe.start_date
    """)
    assert assignment_date_errors.height == 0, "A task was assigned before the employee started"
    print("PASS: 0 tasks were assigned before their assignee's start date.")
    mo.md(f"There are **{assignment_date_errors.height}** assignment-date violations; the only intentional task-rule errors remain the two membership errors in question 7.")
    return (assignment_date_errors,)


@app.cell
def _(mo):
    mo.md(r"""
    # Working With the Agent

    The agent wrote the query for question 6 using separate task and expense totals.
    That avoids counting each expense once for every task when both tables are joined
    directly to projects. The `project_check` cell verifies every result against loops
    over the original CSVs, and the `mutation_detected` cell confirms that an incorrect
    expense total fails the check. The `overdue_check` cell separately checks question 2.

    No changes to the Part A schema or data were needed for these answers.
    The prediction was saved before these queries in commit `5701b8e`.

    The first workload chart did not render because DuckDB returned the hour totals
    as Decimal values. In the `workload_chart` cell, the 25 whole-number hour totals
    are converted to integers for plotting, and the chart is checked with `to_json()`.
    No rows are removed and the SQL results stay unchanged.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    # Reading It Back

    **Question:** Question 2, overdue tasks and their assignees.

    **Prediction before running the joins:**

    I expect 300 rows before filtering for overdue tasks. Each of the 300 tasks belongs to one project, so the project join should keep one row per task. Each task can match at most one person, and the left join keeps tasks with no assignee, so that join should not add or remove rows.

    The prediction above is preserved from commit `5701b8e`. The following query runs
    only the joins, with no overdue filter and no grouping.
    """)
    return


@app.cell
def _(ask):
    reading_join = ask("""
        SELECT t.task_id, p.project_id, pe.person_id AS assignee_id
        FROM tasks AS t
        JOIN projects AS p ON t.project_id = p.project_id
        LEFT JOIN people AS pe ON t.assignee_id = pe.person_id
    """)
    predicted_rows = 300
    actual_joined_rows = reading_join.height
    print(f"Predicted joined rows: {predicted_rows}; actual joined rows: {actual_joined_rows}")
    reading_join.head(10)
    return actual_joined_rows, predicted_rows, reading_join


@app.cell
def _(actual_joined_rows, mo, predicted_rows, q2):
    _comparison = "matched" if actual_joined_rows == predicted_rows else "did not match"
    mo.md(f"**Actual joined row count:** {actual_joined_rows}.\n\n"
          f"The prediction of {predicted_rows} rows {_comparison}: valid project IDs and unique person IDs "
          "keep one joined row per task, including tasks with no assignee.\n\n"
          f"**What one final row means:** one of the {q2.height} tasks that was overdue and unfinished "
          "on the reporting date, with its project's name and the assigned person's name, or Unassigned.")
    return


@app.cell
def _(mo):
    mo.md(r"""
    # Going Further

    The active-project workload answer is also shown as a chart so a manager can spot
    staffing problems without reading the whole table. Both axes are titled, and the
    dashed line marks 40 weekly hours. The chart uses the same result as question 3;
    it does not change the data or create another definition of workload.
    """)
    return


@app.cell
def _(alt, pl, q3):
    workload_data = q3.with_columns(pl.col("weekly_hours").cast(pl.Int64))
    workload_bars = alt.Chart(workload_data).mark_bar().encode(
        x=alt.X("weekly_hours:Q", title="Committed hours per week"),
        y=alt.Y("person:N", sort="-x", title="Employee"),
        color=alt.Color("above_40:N", title="Above 40 hours",
                        scale=alt.Scale(domain=[False, True], range=["#2563eb", "#dc2626"])),
        tooltip=[alt.Tooltip("person:N", title="Employee"),
                 alt.Tooltip("weekly_hours:Q", title="Weekly hours")],
    )
    capacity_line = alt.Chart(pl.DataFrame({"capacity": [40]})).mark_rule(
        color="#111827", strokeDash=[5, 4]
    ).encode(x="capacity:Q")
    workload_chart = (workload_bars + capacity_line).properties(
        title="Weekly hours committed to active projects", width=650, height=650
    )
    _chart_json = workload_chart.to_json()
    workload_chart
    return (workload_chart,)


@app.cell
def _(mo, q3):
    _over_count = q3.filter(q3["above_40"]).height
    _maximum = q3["weekly_hours"].max()
    mo.md(f"The chart shows {_over_count} people above the 40-hour line and a highest commitment "
          f"of {_maximum} hours per week, which gives managers a short list to review before assigning more work.")
    return


@app.cell
def _(mo):
    mo.md(r"""
    # Time Spent

    6
    """)
    return


if __name__ == "__main__":
    app.run()
