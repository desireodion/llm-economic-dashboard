import json
from pathlib import Path
import pandas as pd

json_files = list(Path("data").glob("**/*.json"))

all_dataframes = []
for file_path in json_files:
    df = pd.read_json(file_path)
    all_dataframes.append(df)

master_dataset = pd.concat(all_dataframes, ignore_index=True)

master_dataset.to_json("llm_pricing_history.json", orient="records", indent=4)

master_dataset.to_csv("llm_pricing_history.csv", index=False)

print(f"Success! Combined {len(json_files)} files into one single dataset.")
print("Check your folder for 'llm_pricing_history.json' and 'llm_pricing_history.csv'!")
