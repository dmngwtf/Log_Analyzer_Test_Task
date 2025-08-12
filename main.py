import argparse
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
from tabulate import tabulate

class ReportGenerator:
    def generate(self, logs: List[Dict[str, Any]], report_type: str) -> List[Any]:
        if report_type == "average":
            return self._generate_average_report(logs)
        raise ValueError(f"Unknown report type: {report_type}")

    def _generate_average_report(self, logs: List[Dict[str, Any]]) -> List[Any]:
        endpoint_stats = defaultdict(lambda: {"count": 0, "total_time": 0.0})
        
        for log in logs:
            endpoint = f"{log['request_method']} {log['url'].split('?')[0]}"
            endpoint_stats[endpoint]["count"] += 1
            endpoint_stats[endpoint]["total_time"] += log["response_time"]
        
        return [
            [endpoint, stats["count"], round(stats["total_time"] / stats["count"], 3)]
            for endpoint, stats in sorted(endpoint_stats.items())
        ]

def parse_logs(file_paths: List[str], date_filter: str = None) -> List[Dict[str, Any]]:
    logs = []
    for file_path in file_paths:
        try:
            with open(file_path, 'r') as f:
                for line in f:
                    try:
                        log = json.loads(line.strip())
                        if date_filter:
                            log_date = datetime.fromisoformat(log['@timestamp'].replace('Z', '+00:00')).date()
                            filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
                            if log_date != filter_date:
                                continue
                        logs.append(log)
                    except json.JSONDecodeError:
                        print(f"Warning: Skipping invalid JSON in {file_path}")
        except FileNotFoundError:
            print(f"Error: File {file_path} not found")
        except Exception as e:
            print(f"Error reading {file_path}: {str(e)}")
    return logs

def main():
    parser = argparse.ArgumentParser(description="Process log files and generate reports")
    parser.add_argument("--file", action="append", required=True, help="Path to log file(s)")
    parser.add_argument("--report", required=True, choices=["average"], help="Report type")
    parser.add_argument("--date", help="Filter logs by date (YYYY-MM-DD)")
    args = parser.parse_args()

    if args.date:
        try:
            datetime.strptime(args.date, '%Y-%m-%d')
        except ValueError:
            parser.error("Invalid date format. Use YYYY-MM-DD")

    logs = parse_logs(args.file, args.date)
    if not logs:
        print("No valid logs found")
        return

    generator = ReportGenerator()
    try:
        report_data = generator.generate(logs, args.report)
        headers = ["Endpoint", "Request Count", "Avg Response Time (s)"]
        print(tabulate(report_data, headers=headers, tablefmt="grid"))
    except ValueError as e:
        print(f"Error generating report: {str(e)}")

if __name__ == "__main__":
    main()