import joblib
import numpy as np
import pandas as pd
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences
from sklearn.metrics import classification_report, multilabel_confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns

# -----------------------------
# Load model & tools
# -----------------------------
model = load_model("cnn_model.h5")
tokenizer = joblib.load("cnn_tokenizer.joblib")
vuln_types = joblib.load("cnn_vuln_types.joblib")

# -----------------------------
# Load dataset
# -----------------------------
df = pd.read_csv("dataset_manifest_augmented.csv")

print("Total contracts:", len(df))

# -----------------------------
# Read all codes (FAST batch)
# -----------------------------
codes = []
y_true = []

for _, row in df.iterrows():
    try:
        with open(row["file_path"], "r", encoding="utf-8", errors="ignore") as f:
            code = f.read()
    except:
        code = ""

    codes.append(code)

    true_vec = [1 if v in row["label"].lower() else 0 for v in vuln_types]
    y_true.append(true_vec)

print("Loaded all contracts.")

# -----------------------------
# Tokenize + pad (batch)
# -----------------------------
seqs = tokenizer.texts_to_sequences(codes)
pads = pad_sequences(seqs, maxlen=400)

# -----------------------------
# Predict (BATCH = FAST)
# -----------------------------
print("Running batch prediction...")

preds = model.predict(pads, batch_size=64)

y_pred = (preds > 0.3).astype(int)

# -----------------------------
# Classification report
# -----------------------------
print("\n--- CNN FULL DATASET REPORT ---\n")

print(classification_report(
    np.array(y_true),
    y_pred,
    target_names=vuln_types,
    zero_division=0
))

# -----------------------------
# Confusion matrices
# -----------------------------
print("\n--- CNN CONFUSION MATRICES ---\n")

mcm = multilabel_confusion_matrix(np.array(y_true), y_pred)

# Print matrices
for i, label in enumerate(vuln_types):
    print(f"\nClass: {label}")
    print(mcm[i])

# -----------------------------
# Plot (PPT ready 🔥)
# -----------------------------
fig, axes = plt.subplots(3, 4, figsize=(15, 10))
axes = axes.flatten()

for i, label in enumerate(vuln_types):
    sns.heatmap(mcm[i], annot=True, fmt='d', ax=axes[i])
    axes[i].set_title(label)
    axes[i].set_xlabel("Predicted")
    axes[i].set_ylabel("Actual")

plt.tight_layout()
plt.show()