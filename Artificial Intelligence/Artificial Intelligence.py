import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix, roc_curve, auc, accuracy_score, f1_score, recall_score, precision_score


# Simple Ruled Based Artificial Intelligence
class SimpleRuleBasedCreditRiskAI:
    def calculate_score(self, row):
        score = 0
        
        if float(row.get("duration", 0)) >= 36:
            score += 1
        
        if float(row.get("credit amount", 0)) >= 7500:
            score += 1
        
        if str(row.get("checking account", "")).lower() == "little":
            score += 1
        
        hist = str(row.get("credit history", "")).lower()
        if "critical" in hist or "delay" in hist:
            score += 1

        return score

    def predict_scores(self, X):
        raw = np.array([self.calculate_score(row) for _, row in X.iterrows()])
        return (raw - raw.min()) / (raw.max() - raw.min() + 1e-9)

    def predict(self, X, threshold=0.5):
        scores = self.predict_scores(X)
        return (scores >= threshold).astype(int)


# Advanced Rule Based Artificial Intelligence
class AdvancedRuleBasedCreditRiskAI:
    def calculate_score(self, row):
        score = 0
        
        # Rule for duration
        d = float(row.get("duration", 0))
        if d > 48:
            score += 2
        elif d > 36:
            score += 1

        # Rule for credit amount
        amt = float(row.get("credit amount", 0))
        if amt > 10000:
            score += 2
        elif amt > 5000:
            score += 1

        # Rule for checking account
        ca = str(row.get("checking account", "")).lower()
        if ca == "little":
            score += 1.5
        elif ca == "moderate":
            score += 0.5

        # Rule for purpose
        purpose = str(row.get("purpose", "")).lower()
        if purpose in ["vacation", "vacation/others"]:
            score += 1.8
        elif purpose in ["repairs", "business"]:
            score += 1

        # Rule for credit history
        hist = str(row.get("credit history", "")).lower()
        if "critical" in hist or "delayed" in hist:
            score += 2

        # Rule for savings account
        sav = str(row.get("saving accounts", "")).lower()
        if sav == "little":
            score += 1
        elif sav == "rich":
            score -= 0.5

        # Rule for employment
        emp = str(row.get("employment", "")).lower()
        if "unemployed" in emp:
            score += 2
        elif "< 1" in emp:
            score += 1
        elif "> 7" in emp:
            score -= 0.5

        return score

    def predict_scores(self, X):
        raw = np.array([self.calculate_score(row) for _, row in X.iterrows()])
        return (raw - raw.min()) / (raw.max() - raw.min() + 1e-9)

    def predict(self, X, threshold=0.5):
        scores = self.predict_scores(X)
        return (scores >= threshold).astype(int)


# For plotting the functions
def plot_confusion_matrices(y_true, pred1, pred2):
    cm1 = confusion_matrix(y_true, pred1)
    cm2 = confusion_matrix(y_true, pred2)

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # Simple Confusion Matrix
    axes[0].imshow(cm1, cmap="Blues")
    axes[0].set_title("Simple AI — Confusion Matrix")
    axes[0].set_xlabel("Predicted")
    axes[0].set_ylabel("True")
    for i in range(2):
        for j in range(2):
            axes[0].text(j, i, cm1[i, j], ha="center", va="center")

    # Advanced Confusion Matrix
    axes[1].imshow(cm2, cmap="Blues")
    axes[1].set_title("Advanced AI — Confusion Matrix")
    axes[1].set_xlabel("Predicted")
    axes[1].set_ylabel("True")
    for i in range(2):
        for j in range(2):
            axes[1].text(j, i, cm2[i, j], ha="center", va="center")

    plt.tight_layout()
    plt.show()
    


def plot_roc_curves(y_true, scores1, scores2):
    fpr1, tpr1, _ = roc_curve(y_true, scores1)
    fpr2, tpr2, _ = roc_curve(y_true, scores2)

    auc1 = auc(fpr1, tpr1)
    auc2 = auc(fpr2, tpr2)

    plt.figure(figsize=(7, 6))
    plt.plot(fpr1, tpr1, label=f"Simple AI (AUC = {auc1:.3f})")
    plt.plot(fpr2, tpr2, label=f"Advanced AI (AUC = {auc2:.3f})")
    plt.plot([0, 1], [0, 1], linestyle="--", label="Random Guess")
    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.title("ROC Curves — Simple vs. Advanced Rule-Based AI")
    plt.legend()
    plt.grid(True)
    plt.show()


# Function to print loan eligibility based on the predictions
def print_loan_eligibility(preds, model_name, num_samples=50):
    print(f"\nLoan Eligibility based on {model_name}:")
    for i in range(min(num_samples, len(preds))):
        if preds[i] == 0:
            eligibility = "Is eligible for loan (Good credit risk)"
        else:
            eligibility = "Is not eligible for loan (Bad credit risk)"
        print(f"Customer {i+1}: {eligibility}")


# Function in order to plot the metrics comparison as a bar chart
def plot_metrics_comparison(y_true, preds1, preds2, model_name1="Simple AI", model_name2="Advanced AI"):
    # Calculates metrics for the simple model
    accuracy1 = accuracy_score(y_true, preds1)
    precision1 = precision_score(y_true, preds1)
    recall1 = recall_score(y_true, preds1)
    f1_1 = f1_score(y_true, preds1)
    
    # Calculates metrics for advanced rule based model
    accuracy2 = accuracy_score(y_true, preds2)
    precision2 = precision_score(y_true, preds2)
    recall2 = recall_score(y_true, preds2)
    f1_2 = f1_score(y_true, preds2)
    
    # Metrics and values 
    metrics = ['Accuracy', 'Precision', 'Recall', 'F1']
    simple_scores = [accuracy1, precision1, recall1, f1_1]
    advanced_scores = [accuracy2, precision2, recall2, f1_2]
    
    x = np.arange(len(metrics))  # the location for the labels
    width = 0.35  # bar width size
    
    fig, ax = plt.subplots(figsize=(8,6))
    bars1 = ax.bar(x - width/2, simple_scores, width, label=model_name1, color='skyblue')
    bars2 = ax.bar(x + width/2, advanced_scores, width, label=model_name2, color='salmon')
    
    # This adds text labels on the bars
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax.annotate(f'{height:.2f}',
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 3),  # offset text by 3 points above the bar
                        textcoords="offset points",
                        ha='center', va='bottom')
    
    ax.set_ylabel('Score')
    ax.set_title('Model Performance Comparison')
    ax.set_xticks(x)
    ax.set_xticklabels(metrics)
    ax.set_ylim(0, 1)
    ax.legend()
    ax.grid(axis='y', linestyle='--', alpha=0.7)
    
    plt.tight_layout()
    plt.show()


# Loading and running the data
df = pd.read_csv("german_credit_data.csv")
df.columns = df.columns.str.lower().str.strip()

df["risk_binary"] = df["risk"].apply(lambda x: 0 if x.lower() == "good" else 1)

X = df.drop(columns=["risk", "risk_binary"])
y = df["risk_binary"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)

# Instantiate both models
simple = SimpleRuleBasedCreditRiskAI()
advanced = AdvancedRuleBasedCreditRiskAI()

# Predictions
simple_scores = simple.predict_scores(X_test)
simple_preds = simple.predict(X_test)

advanced_scores = advanced.predict_scores(X_test)
advanced_preds = advanced.predict(X_test)

# Plots the confusion matrix
plot_confusion_matrices(y_test, simple_preds, advanced_preds)

# Plots the roc auc
plot_roc_curves(y_test, simple_scores, advanced_scores)

# Displays the metrics bar chart 
plot_metrics_comparison(y_test, simple_preds, advanced_preds)

# Print loan eligibility for the first 50 test samples
print_loan_eligibility(simple_preds, "Simple AI")
print_loan_eligibility(advanced_preds, "Advanced AI")
