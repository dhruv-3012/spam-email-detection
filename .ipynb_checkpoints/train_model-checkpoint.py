import pandas as pd
import numpy as np
import string
import re
import joblib  # Used to save the model
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.linear_model import LogisticRegression

# 1. Load Data
df = pd.read_csv("enron_spam_data.csv")

# Identify columns (dynamic handling)
text_col = 'Message' if 'Message' in df.columns else df.columns[1]
label_col = 'Spam/Ham' if 'Spam/Ham' in df.columns else df.columns[-1]

df = df.dropna(subset=[text_col])

# Convert labels to binary
if df[label_col].dtype == object:
    df[label_col] = df[label_col].str.lower().map({'spam': 1, 'ham': 0})
df = df.dropna(subset=[label_col])

# 2. Preprocessing Function
def clean_text(text):
    text = str(text).lower()
    text = text.translate(str.maketrans('', '', string.punctuation))
    text = re.sub(r'\d+', '', text)
    return text

df['clean_text'] = df[text_col].apply(clean_text)

X = df['clean_text']
y = df[label_col]

# 3. Train Models
# We will train all 3 and save them in a dictionary
models = {
    "Naïve Bayes": MultinomialNB(),
    "Logistic Regression": LogisticRegression(max_iter=1000, solver='liblinear'),
    "Support Vector Machine": LinearSVC(dual='auto', max_iter=1000)
}

trained_pipelines = {}

print("Training models...")

for name, model in models.items():
    # Create a pipeline: TF-IDF -> Classifier
    pipe = Pipeline([
        ('tfidf', TfidfVectorizer(stop_words='english', max_df=0.7)),
        ('clf', model)
    ])
    
    # Train on ALL data for the deployed model (to maximize performance)
    # In a rigorous academic study, you'd use train/test split, but for deployment
    # we usually retrain on the full dataset.
    pipe.fit(X, y)
    trained_pipelines[name] = pipe
    print(f"{name} trained and saved.")

# 4. Save the dictionary of models to a file
joblib.dump(trained_pipelines, "spam_models.pkl")
print("All models saved to 'spam_models.pkl'")