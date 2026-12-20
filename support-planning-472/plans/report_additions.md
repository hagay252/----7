# Plan: "Top 5 customers by ticket volume" panel

## Context
`support-planning-472/tickets_report.py` reads `raw/tickets.csv` and prints one text table to the terminal, with Tickets, Resolved, Open and Avg resolution time per **priority**. We want a second panel that shows which **customers** open the most tickets.

What the user decided:
- **Volume** = every ticket in the CSV, resolved or not. This matches how the priority table counts.
- **Ties**: always exactly 5 rows. Sort by ticket count (highest first), then by `customer_id` (A→Z). In today's data every customer has 1 ticket, so the panel will show C-201 to C-205.
- **Columns**: Customer, Tickets, Resolved, Open, Avg resolution (hours). These are the same columns as the priority table.
- **Placement**: always printed below the priority table, after a blank line and the heading `Top 5 customers by ticket volume`.
- **Churned customers**: one summary line under the top-5 panel. The CSV has no churn field, so **a customer counts as churned if they have at least one unresolved ticket** (empty `resolved_at`). The count covers **all customers**, not only the top 5. The line names the rule so readers don't mistake it for real churn data.

## Changes (single file: `support-planning-472/tickets_report.py`)

1. **Aggregate by customer in the same pass.**
   - Add a second `defaultdict` called `customer_summaries`, with the same shape as `summaries`: `{"tickets", "resolved", "resolution_hours"}`.
   - Move the per-row work into a small helper, `_add_ticket(summary, row)`, and call it for both `summaries[priority]` and `customer_summaries[row["customer_id"]]`.
   - Both totals then come from the same logic, and the dates are parsed once per row.

2. **Share row formatting.**
   - Add `_print_summary_table(label, keys, summaries)`. It prints the header and one row per key using the existing widths (`<12`, `>8`, `>10`, `>8`, `>25`), the "N/A" average, and the open = tickets − resolved math.
   - The priority table calls it with `"Priority"` and `sorted(summaries)`. Its output must stay byte-for-byte the same as today.

3. **Top-5 selection.**
   ```python
   TOP_CUSTOMERS = 5
   top = sorted(customer_summaries, key=lambda c: (-customer_summaries[c]["tickets"], c))[:TOP_CUSTOMERS]
   ```
   - Print a blank line, the heading `Top 5 customers by ticket volume`, then `_print_summary_table("Customer", top, customer_summaries)`.
   - If there are fewer than 5 customers, show all of them.
   - If the CSV has no data rows, print the heading and the column header with no rows. The priority table already behaves this way.

4. **Churned-customer line.** Reuse `customer_summaries`, so no second pass over the data is needed:
   ```python
   churned = sum(1 for s in customer_summaries.values() if s["tickets"] > s["resolved"])
   print(f"Churned customers (has an open ticket): {churned} of {len(customer_summaries)}")
   ```
   Print it right after the top-5 rows, with no blank line between them.

Nothing new to install: this uses only `csv`, `collections` and `datetime`, which the script already imports.

## Expected output with today's data (new section)
```
Top 5 customers by ticket volume
Customer     Tickets  Resolved    Open   Avg resolution (hours)
C-201              1         1       0                      2.5
C-202              1         1       0                     26.5
C-203              1         1       0                     52.0
C-204              1         1       0                      0.8
C-205              1         1       0                      4.5
Churned customers (has an open ticket): 4 of 18
```
(Customers with open tickets: C-207, C-209, C-214 and C-215.)

## Verification
1. Before editing, save the current output with `python tickets_report.py > before.txt` (in the scratchpad). After editing, check that the first lines of the new output are identical to it, which proves the priority table did not change.
2. Run `python tickets_report.py` and check that the new panel matches the expected block above.
3. Check the ranking and tie-break with uneven counts. Write a temporary CSV in the scratchpad with these customers:
   - C-300: 3 tickets, 1 of them open
   - C-100: 2 tickets, both open
   - C-050: 2 tickets
   - 4 more customers with 1 ticket each

   Then run it by pointing the module at that file:
   `python -c "import tickets_report as t, pathlib; t.DATA_FILE = pathlib.Path(r'<scratch csv>'); t.main()"`

   Expected order: C-300, C-050, C-100, then the 2 lowest IDs among the single-ticket customers. C-300 should show Open = 1. Also check that the churn line reads `2 of 7`: C-300 and C-100 are churned, and C-100 counts once even though it has 2 open tickets.
4. Do not commit test CSVs: `*.csv` and `raw/` are already gitignored.
