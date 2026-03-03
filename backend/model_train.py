import pandas as pd
import numpy as np
import pickle
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from feature_extractor import extract_features

# Load Dataset
df = pd.read_csv('phishing_site_urls1.csv')
print("Dataset shape:", df.shape)
print(df['labels'].value_counts())

# Extract Features
print("Extracting features... please wait 2-3 minutes...")
feature_list = []
for i, url in enumerate(df['url']):
    try:
        feature_list.append(extract_features(str(url)))
    except:
        feature_list.append({})
    if i % 10000 == 0:
        print(f"Processed {i} URLs...")

X = pd.DataFrame(feature_list).fillna(0)
y = df['labels'].astype(int)  # 1=phishing, 0=legitimate

# Train
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print("Training model...")
model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
print("✅ Accuracy:", accuracy_score(y_test, y_pred))
print(classification_report(y_test, y_pred))

# Save
with open('model.pkl', 'wb') as f:
    pickle.dump({'model': model, 'features': list(X.columns)}, f)

print("✅ Model saved to model.pkl successfully!")
