import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path


DATA_FILE = Path(__file__).parent / "raw" / "tickets.csv"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def main():
    summaries = defaultdict(lambda: {"tickets": 0, "resolved": 0, "resolution_hours": []})

    with DATA_FILE.open(newline="", encoding="utf-8") as tickets_file:
        reader = csv.DictReader(tickets_file)
        expected_columns = {"ticket_id", "customer_id", "priority", "created_at", "resolved_at"}
        if not reader.fieldnames or not expected_columns.issubset(reader.fieldnames):
            raise ValueError(f"{DATA_FILE} must include columns: {', '.join(sorted(expected_columns))}")

        for row in reader:
            priority = row["priority"]
            summary = summaries[priority]
            summary["tickets"] += 1

            if row["resolved_at"]:
                created_at = datetime.strptime(row["created_at"], DATE_FORMAT)
                resolved_at = datetime.strptime(row["resolved_at"], DATE_FORMAT)
                summary["resolved"] += 1
                summary["resolution_hours"].append(
                    (resolved_at - created_at).total_seconds() / 3600
                )

    print(f"{'Priority':<12}{'Tickets':>8}{'Resolved':>10}{'Open':>8}{'Avg resolution (hours)':>25}")
    for priority in sorted(summaries):
        summary = summaries[priority]
        durations = summary["resolution_hours"]
        average = f"{sum(durations) / len(durations):.1f}" if durations else "N/A"
        open_tickets = summary["tickets"] - summary["resolved"]
        print(
            f"{priority:<12}{summary['tickets']:>8}{summary['resolved']:>10}"
            f"{open_tickets:>8}{average:>25}"
        )


if __name__ == "__main__":
    main()
