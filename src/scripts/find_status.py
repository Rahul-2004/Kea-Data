import json
import glob
for path in glob.glob("C:/Users/Rahul/Desktop/Kea Data/src/output/tables/**/*.json", recursive=True):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
        for col in data.get("metadata", {}).get("columns", []):
            if col["column_name"] == "status":
                print(f"{data['schema']}.{data['table']}.status")
