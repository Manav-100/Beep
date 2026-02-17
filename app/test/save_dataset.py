from datasets import load_dataset
import json

dataset = load_dataset("rag-datasets/rag-mini-wikipedia","text-corpus")
dataset=dataset["passages"].to_list()

with open("D:/College/Vscode/koode_3/Data/wikepedia.json", "w", encoding="utf-8") as f:
    json.dump(dataset, f, indent=4)