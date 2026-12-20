import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path


DATA_FILE = Path(__file__).parent / "raw" / "tickets.csv"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
TOP_CUSTOMERS = 5


def _new_summary():
    return {"tickets": 0, "resolved": 0, "resolution_hours": []}


def _add_ticket(summary, resolution_hours):
    summary["tickets"] += 1
    if resolution_hours is not None:
        summary["resolved"] += 1
        summary["resolution_hours"].append(resolution_hours)


def _print_summary_table(label, keys, summaries):
    print(f"{label:<12}{'Tickets':>8}{'Resolved':>10}{'Open':>8}{'Avg resolution (hours)':>25}")
    for key in keys:
        summary = summaries[key]
        durations = summary["resolution_hours"]
        average = f"{sum(durations) / len(durations):.1f}" if durations else "N/A"
        open_tickets = summary["tickets"] - summary["resolved"]
        print(
            f"{key:<12}{summary['tickets']:>8}{summary['resolved']:>10}"
            f"{open_tickets:>8}{average:>25}"
        )


def main():
    summaries = defaultdict(_new_summary)
    customer_summaries = defaultdict(_new_summary)

    with DATA_FILE.open(newline="", encoding="utf-8") as tickets_file:
        reader = csv.DictReader(tickets_file)
        expected_columns = {"ticket_id", "customer_id", "priority", "created_at", "resolved_at"}
        if not reader.fieldnames or not expected_columns.issubset(reader.fieldnames):
            raise ValueError(f"{DATA_FILE} must include columns: {', '.join(sorted(expected_columns))}")

        for row in reader:
            resolution_hours = None
            if row["resolved_at"]:
                created_at = datetime.strptime(row["created_at"], DATE_FORMAT)
                resolved_at = datetime.strptime(row["resolved_at"], DATE_FORMAT)
                resolution_hours = (resolved_at - created_at).total_seconds() / 3600

            _add_ticket(summaries[row["priority"]], resolution_hours)
            _add_ticket(customer_summaries[row["customer_id"]], resolution_hours)

    _print_summary_table("Priority", sorted(summaries), summaries)

    top_customers = sorted(
        customer_summaries, key=lambda customer: (-customer_summaries[customer]["tickets"], customer)
    )[:TOP_CUSTOMERS]
    print()
    print(f"Top {TOP_CUSTOMERS} customers by ticket volume")
    _print_summary_table("Customer", top_customers, customer_summaries)

    churned = sum(1 for summary in customer_summaries.values() if summary["tickets"] > summary["resolved"])
    print(f"Churned customers (has an open ticket): {churned} of {len(customer_summaries)}")


if __name__ == "__main__":
    main()
