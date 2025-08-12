````markdown
# Log File Processor

Processes JSON logs and generates reports.

## Requirements
- Python 3.8+
- tabulate
- pytest, pytest-cov (for tests)

## Install
```bash
pip install tabulate pytest pytest-cov
````

## Usage

```bash
python main.py --file log1.log --file log2.log --report average --date 2025-06-22
```

Args:

* `--file` log file(s)
* `--report` report type (`average`)
* `--date` optional date filter (YYYY-MM-DD)

## Tests

```bash
pytest --cov=main test_main.py
```
