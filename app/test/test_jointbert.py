import torch
from transformers import BertTokenizer, BertConfig
from koode_3.app.models.JointBERT.model.modeling_jointbert import JointBERT
from torchcrf import CRF

def get_labels(path):
    with open(path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f.readlines()]

intent_labels = get_labels(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\intent_label.txt")
slot_labels = get_labels(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\slot_label.txt")

# Load model and tokenizer


tokenizer = BertTokenizer.from_pretrained("bert-base-uncased")


config = BertConfig.from_pretrained(r"D:\College\Vscode\koode_3\app\models\fine_tuned\jointbert\2001\config.json", num_intent_labels=len(intent_labels), num_slot_labels=len(slot_labels))
model = JointBERT( config=config,intent_label_lst=intent_labels,slot_label_lst=slot_labels)
state_dict = torch.load(r"D:\College\Vscode\koode_3\app\models\fine_tuned\jointbert\2001\pytorch_model.bin", map_location='cpu')
model.load_state_dict(state_dict)
model.eval()

def predict(sentence):
    inputs = tokenizer.encode_plus(
        sentence,
        return_tensors="pt",
        max_length=50,
        truncation=True,
        padding='max_length',
        return_token_type_ids=True,
        return_attention_mask=True
    )

    with torch.no_grad():
        outputs = model(**inputs)
        intent_logits, slot_logits = outputs[1]

    intent_pred = torch.argmax(intent_logits, dim=1).item()
    if model.args.use_crf: # Check if the loaded model actually used CRF
        # crf.decode returns a list of lists (batch_size, list_of_tag_ids)
        slot_preds = model.crf.decode(slot_logits, mask=inputs['attention_mask'].byte())[0]
    else:
        slot_preds = torch.argmax(slot_logits, dim=2)[0].tolist()
        slot_preds = torch.argmax(slot_logits, dim=2)[0].tolist()

    tokens = tokenizer.convert_ids_to_tokens(inputs['input_ids'][0])

    # Post-process slot labels: set 'O' for subword tokens (tokens starting with ##)
    processed_slots = []
    for token, slot_id in zip(tokens, slot_preds):
        if token.startswith("##"):
            processed_slots.append("O")  # ignore slot labels for subwords
        else:
            processed_slots.append(slot_labels[slot_id])

    # Remove special tokens and padding
    filtered_tokens = []
    filtered_slots = []
    for token, slot_label in zip(tokens, processed_slots):
        if token not in tokenizer.all_special_tokens and token != tokenizer.pad_token:
            filtered_tokens.append(token)
            filtered_slots.append(slot_label)

    return intent_labels[intent_pred], filtered_slots, filtered_tokens



# Example
if __name__ == "__main__":
    sentence = "get any information about the cuban misssle crisis"

    intent, slots, tokens = predict(sentence)
    print(f"\nIntent: {intent}")
    print(f"Tokens: {tokens}")
    print(f"Slots : {slots}\n")
    print(f"Number of tokens: {len(tokens)}")
    print(f"Number of slots : {len(slots)}")
