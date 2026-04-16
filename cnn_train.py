import pandas as pd
import numpy as np
import joblib
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Embedding, Conv1D, GlobalMaxPooling1D, Dense
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from sklearn.model_selection import train_test_split

MAX_LEN = 400
VOCAB_SIZE = 20000
EPOCHS = 5
BATCH_SIZE = 32

df = pd.read_csv("dataset_manifest_augmented.csv")

codes = []
labels = []

vuln_types = sorted(
    list(set(v for row in df["label"] for v in row.lower().split(",")))
)

for _, row in df.iterrows():
    with open(row["file_path"], "r", encoding="utf-8", errors="ignore") as f:
        codes.append(f.read())

    labels.append([1 if v in row["label"].lower() else 0 for v in vuln_types])

y = np.array(labels)

tokenizer = Tokenizer(num_words=VOCAB_SIZE, oov_token="<OOV>")
tokenizer.fit_on_texts(codes)

X = tokenizer.texts_to_sequences(codes)
X = pad_sequences(X, maxlen=MAX_LEN)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = Sequential([
    Embedding(VOCAB_SIZE, 128, input_length=MAX_LEN),
    Conv1D(128, 5, activation="relu"),
    GlobalMaxPooling1D(),
    Dense(len(vuln_types), activation="sigmoid")
])

model.compile(
    optimizer="adam",
    loss="binary_crossentropy",
    metrics=["accuracy"]
)

model.fit(
    X_train, y_train,
    epochs=EPOCHS,
    batch_size=BATCH_SIZE,
    validation_split=0.1
)

model.save("cnn_model.h5")
joblib.dump(tokenizer, "cnn_tokenizer.joblib")
joblib.dump(vuln_types, "cnn_vuln_types.joblib")

print("✅ CNN TRAINING COMPLETE")#

