# Importing the required libraries
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, ConfusionMatrixDisplay,
    roc_auc_score, roc_curve
    )

# Loading the Dataset
data = pd.read_csv("breast-cancer.csv")

if "id" in data.columns:
    data = data.drop("id", axis=1)

data["diagnosis"] = data["diagnosis"].map({"M": 1, "B": 0})

X = data.drop("diagnosis", axis=1)
y = data["diagnosis"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42, stratify=y
)

# Supervised Machine Learning Models
LogisticRegression = Pipeline([
    ("imputer", SimpleImputer(strategy="mean")),
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(max_iter=1000))
])

RandomForest = Pipeline([
    ("imputer", SimpleImputer(strategy="mean")),
    ("classifier", RandomForestClassifier(
        n_estimators=200,
        random_state=42
    ))
])

LogisticRegression.fit(X_train, y_train)
RandomForest.fit(X_train, y_train)

# Predictions
y_pred_1 = LogisticRegression.predict(X_test)
y_pred_2 = RandomForest.predict(X_test)

y_score_1 = LogisticRegression.predict_proba(X_test)[:, 1]
y_score_2 = RandomForest.predict_proba(X_test)[:, 1]

# Evaluation
def evaluate_model(y_true, y_pred, name):
    return {
        "Model": name,
        "Accuracy (%)": accuracy_score(y_true, y_pred) * 100,
        "Precision (%)": precision_score(y_true, y_pred) * 100,
        "Recall (%)": recall_score(y_true, y_pred) * 100,
        "F1 Score (%)": f1_score(y_true, y_pred) * 100
    }

results_df = pd.DataFrame([
    evaluate_model(y_test, y_pred_1, "Logistic Regression"),
    evaluate_model(y_test, y_pred_2, "Random Forest")
])

print("\nPerformance Comparison:\n")
print(results_df.round(2))

# Confusion Matrices
cm1 = confusion_matrix(y_test, y_pred_1)
cm2 = confusion_matrix(y_test, y_pred_2)

# ROC-AUC Curve
fpr1, tpr1, _ = roc_curve(y_test, y_score_1)
fpr2, tpr2, _ = roc_curve(y_test, y_score_2)

auc1 = roc_auc_score(y_test, y_score_1)
auc2 = roc_auc_score(y_test, y_score_2)

print(f"\nROC-AUC Logistic Regression: {auc1:.3f}")
print(f"ROC-AUC Random Forest: {auc2:.3f}")

#Visualizations

# Performance Comparison Bar Chart
plt.figure(figsize=(10, 6))

metrics = ["Accuracy (%)", "Precision (%)", "Recall (%)", "F1 Score (%)"]
x = np.arange(len(metrics))
width = 0.35

bars1 = plt.bar(x - width/2, results_df.loc[0, metrics], width,
                label="Logistic Regression")
bars2 = plt.bar(x + width/2, results_df.loc[1, metrics], width,
                label="Random Forest")

plt.xticks(x, metrics)
plt.ylabel("Score (%)")
plt.title("Model Performance Comparison Bar Chart")
plt.legend()
plt.grid(axis="y", linestyle="--", alpha=0.6)

# Values for Metrics in the Bar Chart
for bars in [bars1, bars2]:
    for bar in bars:
        height = bar.get_height()
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            height - 5,
            f"{height:.1f}%",
            ha="center",
            va="top",
            fontsize=9,
            color="black"
        )

plt.tight_layout()
plt.show()

# Confusion Matrices
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

ConfusionMatrixDisplay(
    cm1,
    display_labels=["Benign", "Malignant"]
).plot(ax=axes[0], cmap="Blues", colorbar=False)

axes[0].set_title("Logistic Regression")

ConfusionMatrixDisplay(
    cm2,
    display_labels=["Benign", "Malignant"]
).plot(ax=axes[1], cmap="Greens", colorbar=False)

axes[1].set_title("Random Forest")

fig.suptitle("Confusion Matrix", fontsize=14)
plt.tight_layout()
plt.show()

# ROC-AUC Curve
plt.figure(figsize=(7, 6))

plt.plot(fpr1, tpr1, linewidth=2,
         label=f"Logistic Regression (AUC = {auc1:.3f})")
plt.plot(fpr2, tpr2, linewidth=2,
         label=f"Random Forest (AUC = {auc2:.3f})")

plt.plot([0, 1], [0, 1], linestyle="--", linewidth=1)

plt.xlim([0.0, 1.0])
plt.ylim([0.0, 1.05])

plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")
plt.title("ROC Curve Comparison")
plt.legend(loc="lower right")
plt.grid(True)

plt.tight_layout()
plt.show()