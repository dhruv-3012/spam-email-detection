import streamlit as st
import joblib
import string
import re
import pandas as pd

# 1. Page Configuration
st.set_page_config(page_title="Spam Email Classifier", page_icon="📧")

# 2. Load the trained models
# We use caching so the model loads only once
@st.cache_resource
def load_models():
    try:
        models = joblib.load("spam_models.pkl")
        return models
    except FileNotFoundError:
        st.error("Model file 'spam_models.pkl' not found. Please run train_model.py first.")
        return None

models = load_models()

# 3. Define the same preprocessing function used during training
def clean_text(text):
    text = str(text).lower()
    text = text.translate(str.maketrans('', '', string.punctuation))
    text = re.sub(r'\d+', '', text)
    return text

# 4. Build the UI
st.title("📧 Spam Email Classification System")
st.write("""
This application uses Machine Learning techniques (Naïve Bayes, SVM, Logistic Regression) 
to classify emails as **Spam** or **Ham (Not Spam)**.
""")

# Sidebar for model selection
st.sidebar.header("Model Configuration")
if models:
    model_choice = st.sidebar.selectbox(
        "Choose a Classification Algorithm",
        ("Naïve Bayes", "Logistic Regression", "Support Vector Machine")
    )
else:
    st.stop() # Stop execution if models aren't loaded

# Text Input Area
user_input = st.text_area(
    "Enter the email content below to classify:", 
    height=200,
    placeholder="Type or paste your email text here..."
)

# Prediction Button
if st.button("Classify Email"):
    if user_input.strip() == "":
        st.warning("Please enter some text to classify.")
    else:
        # 1. Preprocess the input
        cleaned_input = clean_text(user_input)
        
        # 2. Select the model
        selected_pipeline = models[model_choice]
        
        # 3. Predict
        # The pipeline handles the TF-IDF transformation automatically
        prediction = selected_pipeline.predict([cleaned_input])[0]
        
        # 4. Display Result
        st.subheader("Result:")
        if prediction == 1:
            st.error("🚨 This email is classified as: **SPAM**")
        else:
            st.success("✅ This email is classified as: **HAM (Not Spam)**")

        # Optional: Show probability (if available)
        # Note: LinearSVC does not have predict_proba, so we handle exceptions
        try:
            proba = selected_pipeline.predict_proba([cleaned_input])[0]
            st.metric(label="Confidence", value=f"{max(proba)*100:.2f}%")
        except:
            pass # Some models like SVM don't output probabilities by default

# Footer
st.markdown("---")
st.caption("Project based on Enron Spam Dataset using Scikit-Learn.")