import json
from quality import audit

MAPPING = {"A": 101, "B": 102}
ROWS = [(str(i), "000000001", "A", "2024-01-01", "2024-01-02") for i in range(4)]
ROWS += [("3", "X", "B", "2024-03-01", "2024-02-29"),
         ("4", "000000002", "C", "invalid", "2024-01-02"),
         ("5", "000000003", "", "2024-01-01", "2024-01-01")]

if __name__ == "__main__":
    print(json.dumps(audit(ROWS, MAPPING), indent=2))
