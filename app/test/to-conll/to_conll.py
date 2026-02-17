import json
import re


import json

def get_token_spans(text_line):
    tokens = text_line.split()
    spans = []
    idx = 0
    for token in tokens:
        start = text_line.find(token, idx)
        end = start + len(token)
        spans.append((token, start, end))
        idx = end
    return tokens, spans

def tag_line(tokens, spans, labels, offset):
    tags = ["O"] * len(tokens)
    for start_char, end_char, tag in labels:
        for i, (_, token_start, token_end) in enumerate(spans):
            # Adjust token positions with line offset
            abs_start = token_start + offset
            abs_end = token_end + offset
            if abs_start >= end_char or abs_end <= start_char:
                continue
            if abs_start == start_char:
                tags[i] = f"B-{tag}"
            elif tags[i] == "O":
                tags[i] = f"I-{tag}"
    return tags

input_file = r"D:\College\Vscode\koode_3\app\test\to-conll\admin.jsonl"
output_file = r"D:\College\Vscode\koode_3\app\test\to-conll\raw_data_3.txt"

with open(input_file, "r", encoding="utf-8") as infile, open(output_file, "w", encoding="utf-8") as outfile:
    for line in infile:
        entry = json.loads(line)
        full_text = entry["text"]
        labels = entry.get("label", [])

        lines = full_text.split("\n")
        offset = 0
        for text_line in lines:
            tokens, spans = get_token_spans(text_line)
            tags = tag_line(tokens, spans, labels, offset)
            outfile.write(" ".join(tags) + "\n")
            offset += len(text_line) + 1  # +1 for the '\n'

print("BIO tag output saved to:", output_file)

