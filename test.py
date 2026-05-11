import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
import matplotlib.pyplot as plt
import seaborn as sns


# 1. Load CSV
df = pd.read_csv("diabetes.csv")

# 2. Features (X) and Target (y)
X = df.drop("Outcome", axis=1)
y = df["Outcome"]

# 3. Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# 4. Create model
model = LogisticRegression()

# 5. Train
model.fit(X_train, y_train)

# 6. Predict
y_pred = model.predict(X_test)

# 7. Accuracy
accuracy = accuracy_score(y_test, y_pred)

print("Accuracy:", accuracy)

#show some visualizations
# Histograms for each feature
df.hist(figsize=(8, 6))
plt.tight_layout()

plt.show()

# Bar plot for Outcome distribution
df["Outcome"].value_counts().plot(kind="bar")
plt.title("Diabetes Count")
plt.xlabel("Outcome (0 = No, 1 = Yes)")
plt.ylabel("Count")
plt.show()

# Scatter plot for Glucose vs Outcome
plt.scatter(df["Glucose"], df["Outcome"])
plt.xlabel("Glucose")
plt.ylabel("Outcome")
plt.title("Glucose vs Diabetes")
plt.show()



# Correlation heatmap
sns.heatmap(df.corr(), annot=True, cmap="coolwarm")
plt.title("Feature Correlation")
plt.show()