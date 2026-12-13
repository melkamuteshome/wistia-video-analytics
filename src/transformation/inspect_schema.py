
import json
from pathlib import Path

RAW_DIR = Path("data/raw")


def inspect_schema(value, indent=0):
    prefix = " " * indent

    if isinstance(value, dict):
        for key, item in value.items():
            print(f"{prefix}{key}: {type(item).__name__}")

            if isinstance(item, (dict, list)):
                inspect_schema(item, indent + 4)

    elif isinstance(value, list) and value:
        inspect_schema(value[0], indent + 4)


for file in sorted(RAW_DIR.glob("*.json")):

    print("\n" + "=" * 65)
    print(f"FILE: {file.name}")
    print("=" * 65)

    with file.open("r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"Root type: {type(data).__name__}")

    if isinstance(data, list):
        print(f"Total records: {len(data)}")
    elif isinstance(data, dict):
        print(f"Top-level fields: {len(data)}")

    print("\nSCHEMA:")
    inspect_schema(data)
