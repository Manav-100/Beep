from datasets import Dataset
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer, TrainingArguments, Trainer

import pandas as pd
from datasets import Dataset
import json

with open(r"koode_3\app\models\datasets\associate_service_splitter\associate_service_splitter_1.7_mini.json", "r", encoding="utf-8") as f:
    data = json.load(f)
print(f"length of data retrevied: {len(data)}")

df = pd.DataFrame(data)
df = df.sample(frac=1, random_state=42).reset_index(drop=True)  # Shuffle the DataFrame
dataset = Dataset.from_pandas(df)
print(f"Total examples in dataset: {len(dataset)}")
dataset = dataset.train_test_split(test_size=0.1, seed=42)
train_data=dataset["train"]
test_data=dataset["test"]
print(f"lenght of train data: {len(train_data)}")



model_name = "google/flan-t5-small"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSeq2SeqLM.from_pretrained(model_name)






def preprocess_function(examples):
    # Prefix the instruction to each example in the batch
    model_inputs = tokenizer(
        examples["text"], padding="max_length", truncation=True, max_length=20
    )
    
    with tokenizer.as_target_tokenizer():
        labels = tokenizer(
            examples["label"], padding="max_length", truncation=True, max_length=10
        )

    # Replace pad token ids with -100 to ignore in loss
    labels["input_ids"] = [
        [(label if label != tokenizer.pad_token_id else -100) for label in label_seq]
        for label_seq in labels["input_ids"]
    ]
    
    model_inputs["labels"] = labels["input_ids"]
    return model_inputs


train_data = train_data.map(preprocess_function,batched=True)
train_data = train_data.remove_columns(["label","text"])
test_data=test_data.map(preprocess_function,batched=True)
test_data = test_data.remove_columns(["label","text"])
eval_dataset = test_data.select(range(100))  

print(train_data[0])






training_args = TrainingArguments(
    output_dir="./koode_3/app/models/fine_tuned/flan_5/associate_service_splitter_1.7_mini",
    per_device_train_batch_size=8,
    per_device_eval_batch_size=4,
    num_train_epochs=3,
    learning_rate=5e-6,
    logging_dir="./koode_3/app/models/fine_tuned/flan_5/associate_service_splitter_1.7_mini/logs",
    logging_strategy="steps",
    logging_steps=500,
    logging_first_step=True,
    eval_strategy="epoch",
    save_strategy="epoch",
    save_total_limit=3,
    warmup_steps=100,
    weight_decay=0.1,
    max_grad_norm=0.9,
    eval_accumulation_steps=2,

    )


trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_data,
    eval_dataset=test_data,
    tokenizer=tokenizer,
    
)

trainer.train()


