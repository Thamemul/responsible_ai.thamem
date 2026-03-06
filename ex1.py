
#3
import pandas as pd
import shap
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.datasets import load_diabetes
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# 1. Load and Prep Data
data = load_diabetes()
X = pd.DataFrame(data.data, columns=data.feature_names)
y = data.target
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 2. Train a Black-Box Model
model = RandomForestRegressor(random_state=42)
model.fit(X_train, y_train)

# 3. Generate SHAP Values (Explainability Tool)
explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X_test)

print("SHAP values generated successfully!")
print(f"Shape of SHAP values: {shap_values.shape}")
print(f"Feature names: {list(data.feature_names)}")

plt.figure(figsize=(12,8))
shap.summary_plot(shap_values, X_test, feature_names=data.feature_names, show=False)
plt.tight_layout()
plt.savefig('shap_summary.png')
print("SHAP summary plot saved to shap_summary.png")
