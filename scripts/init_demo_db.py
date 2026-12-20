from pathlib import Path
from schemamind.db import create_demo_database
ROOT=Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    path=create_demo_database(ROOT/"data"/"demo"/"retail_demo.sqlite")
    print(f"Created demo database: {path}")
