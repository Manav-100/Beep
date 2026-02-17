# Generate intent_label.txt
with open(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\raw_data\label") as f:
    labels = f.readlines()

unique_intents = sorted(set(label.strip() for label in labels))

with open(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\intent_label.txt", "w") as f:
    f.write("\n".join(unique_intents))



with open(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\raw_data\seq.out") as f:
    slots = f.readlines()

all_tags = set()
for line in slots:
    all_tags.update(line.strip().split())

unique_slots = sorted(all_tags)

with open(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\slot_label.txt", "w") as f:
    f.write("\n".join(unique_slots))
