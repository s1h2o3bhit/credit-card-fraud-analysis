

import pandas as pd
import mysql.connector
import numpy as np
import matplotlib.pyplot as plt


from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    roc_auc_score,
    precision_recall_curve,
    auc
)


#  LOAD DATA FROM MYSQl

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Passward@1234",
    database="credit_card_data"
)

df = pd.read_sql("SELECT * FROM transactions", conn)

print("Dataset Shape:", df.shape)
print("\nClass Distribution:\n", df['Class'].value_counts())

# SPLIT FEATURES & TARGET


X = df.drop("Class", axis=1)
y = df["Class"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.3,
    random_state=42,
    stratify=y
)

#  BASELINE LOGISTIC REGRESSION


print("\n===== BASELINE LOGISTIC =====")

log_model = LogisticRegression(max_iter=1000)
log_model.fit(X_train, y_train)

y_pred_log = log_model.predict(X_test)
y_prob_log = log_model.predict_proba(X_test)[:,1]

print(confusion_matrix(y_test, y_pred_log))
print(classification_report(y_test, y_pred_log))
print("ROC AUC:", roc_auc_score(y_test, y_prob_log))

# BALANCED LOGISTIC


print("\n===== BALANCED LOGISTIC =====")

log_bal = LogisticRegression(
    class_weight='balanced',
    max_iter=1000
)

log_bal.fit(X_train, y_train)

y_pred_bal = log_bal.predict(X_test)
y_prob_bal = log_bal.predict_proba(X_test)[:,1]

print(confusion_matrix(y_test, y_pred_bal))
print(classification_report(y_test, y_pred_bal))
print("ROC AUC:", roc_auc_score(y_test, y_prob_bal))

# THRESHOLD TUNING (0.3)

print("\n BALANCED LOGISTIC (Threshold 0.3)")

threshold = 0.3
y_pred_custom = (y_prob_bal > threshold).astype(int)

print(confusion_matrix(y_test, y_pred_custom))
print(classification_report(y_test, y_pred_custom))

#  RANDOM FOREST

print("\n===== RANDOM FOREST =====")

rf = RandomForestClassifier(
    n_estimators=100,
    class_weight='balanced',
    random_state=42,
    n_jobs=-1
)

rf.fit(X_train, y_train)

y_pred_rf = rf.predict(X_test)
y_prob_rf = rf.predict_proba(X_test)[:,1]

print(confusion_matrix(y_test, y_pred_rf))
print(classification_report(y_test, y_pred_rf))
print("ROC AUC:", roc_auc_score(y_test, y_prob_rf))

# PRECISION-RECALL AUC

print("\n===== PRECISION-RECALL AUC =====")

precision, recall, _ = precision_recall_curve(y_test, y_prob_rf)
pr_auc = auc(recall, precision)

print("PR AUC:", pr_auc)
#Load data
df = pd.read_sql("SELECT * FROM transactions", conn)

#1 Class distribution
class_counts = df['Class'].value_counts()

plt.figure()
class_counts.plot(kind='bar')
plt.title("Class Distribution")
plt.xticks([0,1], ["Non-Fraud", "Fraud"], rotation=0)
plt.xlabel("Class")
plt.ylabel("Number of Transactions")
plt.show()
# Amount Distribution (Fraud vs Non-Fraud

plt.figure()

# Non-Fraud
df[df['Class'] == 0]['Amount'].hist(
    bins=100,
    alpha=0.5
)

# Fraud
df[df['Class'] == 1]['Amount'].hist(
    bins=100,
    alpha=0.5
)

plt.legend(["Non-Fraud", "Fraud"])
plt.title("Transaction Amount Distribution")
plt.xlabel("Amount")
plt.ylabel("Frequency")

plt.yscale("log")  # Important for visibility
plt.show()
# 1 fraud rate by amount bucket

# Create buckets
df['amount_bucket'] = pd.cut(
    df['Amount'],
    bins=[0, 5, 20, 100, 500, 10000],
    labels=['0-5', '5-20', '20-100', '100-500', '500+']
)

# Calculate fraud rate
bucket_fraud = df.groupby('amount_bucket')['Class'].mean()

plt.figure()
bucket_fraud.plot(kind='bar')

plt.title("Fraud Rate by Amount Bucket")
plt.xlabel("Amount Bucket")
plt.ylabel("Fraud Rate")

plt.show()
# Fraud Rate by Hour

df['Hour'] = (df['Time'] // 3600).astype(int)

#3 Calculate fraud rate per hour
hour_fraud = df.groupby('Hour')['Class'].mean()

plt.figure()
hour_fraud.plot()

plt.title("Fraud Rate by Hour")
plt.xlabel("Hour Bucket")
plt.ylabel("Fraud Rate")

plt.show()
import matplotlib.pyplot as plt
from sklearn.metrics import precision_recall_curve

# 4 Use Random Forest probabilities
precision, recall, thresholds = precision_recall_curve(y_test, y_prob_rf)

plt.figure()
plt.plot(recall, precision)
plt.title("Precision-Recall Curve")
plt.xlabel("Recall")
plt.ylabel("Precision")

plt.show()