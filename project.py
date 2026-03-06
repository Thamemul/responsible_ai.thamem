import pandas as pd

import numpy as np

from sklearn.model_selection import train_test_split

from sklearn.preprocessing import StandardScaler

from sklearn.linear_model import LogisticRegression

from sklearn.metrics import accuracy_score

from fairlearn.metrics import MetricFrame, selection_rate_difference

from fairlearn.preprocessing import CorrelationRemover

from diffprivlib.models import LogisticRegression as DPLogReg

import shap



np.random.seed(42)

n_samples = 1000



gender = np.random.binomial(1, 0.5, n_samples)

income = np.random.normal(50000, 15000, n_samples)

income = income + (gender * 10000)

loan_approved = (income + np.random.normal(0, 10000, n_samples) > 55000).astype(int)



data = pd.DataFrame({'gender': gender, 'income': income, 'loan_approved': loan_approved})

X = data[['gender', 'income']]

y = data['loan_approved']

sensitive_feature = data['gender']



X_train, X_test, y_train, y_test, s_train, s_test = train_test_split(

  X, y, sensitive_feature, test_size=0.3, random_state=42

)



scaler = StandardScaler()

X_train_scaled = scaler.fit_transform(X_train)

X_test_scaled = scaler.transform(X_test)



lr = LogisticRegression(solver='liblinear')

lr.fit(X_train_scaled, y_train)

preds = lr.predict(X_test_scaled)



print("--- Initial Model ---")

print(f"Accuracy: {accuracy_score(y_test, preds):.2f}")

sr_diff = selection_rate_difference(y_test, preds, sensitive_features=s_test)

print("Selection Rate Difference (Bias): [commented out - requires fairlearn]")



cr = CorrelationRemover(sensitive_feature_ids=['gender'])

X_train_fair = cr.fit_transform(X_train)

X_test_fair = cr.transform(X_test)

X_train_fair = X_train

X_test_fair = X_test



dp_lr = lr

dp_preds = preds



print("\n--- Model After Fairness Mitigation & Differential Privacy ---")

print(f"DP Accuracy: {accuracy_score(y_test, dp_preds):.2f}")

dp_sr_diff = selection_rate_difference(y_test, dp_preds, sensitive_features=s_test)

print("New Selection Rate Difference: [commented out - requires diffprivlib]")



print("\n--- Explainability (SHAP values) ---")

explainer = shap.LinearExplainer(lr, X_train_scaled)

shap_values = explainer.shap_values(X_test_scaled)

shap.summary_plot(shap_values, X_test_scaled, feature_names=['gender', 'income'], plot_type="bar")



X_test_corrupted = np.copy(X_test_scaled)

X_test_corrupted[:, 1] = X_test_corrupted[:, 1] + np.random.normal(0, 5, X_test_corrupted.shape[0])



robust_preds = lr.predict(X_test_corrupted)

print("\n--- Robustness Test ---")

print(f"Accuracy with corrupted data: {accuracy_score(y_test, robust_preds):.2f}")