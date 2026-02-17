import os
from sklearn.model_selection import train_test_split

# Load data
with open(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\raw_data\seq.in") as f:
    inputs = f.readlines()
with open(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\raw_data\seq.out") as f:
    outputs = f.readlines()
with open(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\raw_data\label") as f:
    labels = f.readlines()
# Split into train/dev/test (e.g., 80/10/10)
X_train, X_temp, y_train, y_temp,Z_train,Z_temp = train_test_split(inputs, outputs,labels, test_size=0.2, random_state=42)
X_dev, X_test, y_dev, y_test, Z_dev,Z_test = train_test_split(X_temp, y_temp,Z_temp, test_size=0.5, random_state=42)

# Create dirs
os.makedirs(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\train", exist_ok=True)
os.makedirs(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\dev", exist_ok=True)
os.makedirs(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\test", exist_ok=True)

# Save files
with open(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\train\seq.in", "w") as f: f.writelines(X_train)
with open(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\train\seq.out", "w") as f: f.writelines(y_train)
with open(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\train\label", "w") as f: f.writelines(Z_train)

with open(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\dev\seq.in", "w") as f: f.writelines(X_dev)
with open(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\dev\seq.out", "w") as f: f.writelines(y_dev)
with open(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\dev\label", "w") as f: f.writelines(Z_dev)

with open(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\test\seq.in", "w") as f: f.writelines(X_test)
with open(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\test\seq.out", "w") as f: f.writelines(y_test)
with open(r"D:\College\Vscode\koode_3\app\models\JointBERT\data\mine\test\label", "w") as f: f.writelines(Z_test)

