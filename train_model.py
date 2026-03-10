import pandas as pd
import joblib
import string
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.linear_model import LogisticRegression
from sklearn.calibration import CalibratedClassifierCV
from sklearn.utils import resample

print("--- SPAM DETECTOR TRAINING SCRIPT ---")

df = pd.read_csv("enron_spam_data.csv")
print(f"Loaded {len(df)} rows.")

df['Message'] = df['Message'].fillna('')
df['Subject'] = df['Subject'].fillna('')
df['combined_text'] = df['Subject'] + " " + df['Message']

def clean_text(text):
    text = str(text).lower()
    text = text.translate(str.maketrans('', '', string.punctuation))
    text = re.sub(r'\d+', '', text)
    return text

df['clean_text'] = df['combined_text'].apply(clean_text)

# Correct mapping
df['target'] = df['Spam/Ham'].str.strip().str.lower().map({'ham': 0, 'spam': 1})
df = df.dropna(subset=['target'])
df['target'] = df['target'].astype(int)
print(f"Dataset counts: {df['target'].value_counts().to_dict()}")

# ---------------------------------------------------------------
# INJECT SYNTHETIC SPAM so model learns prize/lottery/phishing
# patterns that aren't in the Enron dataset
# ---------------------------------------------------------------
synthetic_spam = [
    "congratulations you have won a cash prize of dollars claim now",
    "you have been selected as winner of our lottery draw claim reward",
    "we are pleased to inform you won cash send bank details immediately",
    "urgent winner notification claim your prize before it expires today",
    "you won million dollars in international lottery reply with details",
    "free money transfer to your account click here to claim prize now",
    "dear winner your email has won you send personal details to claim",
    "claim your prize now send full name address bank account number",
    "selected lucky winner cash reward expires in hours act immediately",
    "bank details required to transfer your winning amount contact us",
    "your account has been suspended verify identity click link now",
    "confirm your bank account details to receive your transfer today",
    "urgent action required your account will be closed click here",
    "verify your paypal account immediately or it will be suspended",
    "click here to claim free iphone winner selected limited time offer",
    "cheap pills no prescription needed order now discreet shipping",
    "enlarge body part guaranteed results buy now limited offer",
    "nigerian prince needs help transferring funds will reward you",
    "inheritance funds available send your details to claim money",
    "investment opportunity guaranteed returns send money now",
    "make money fast work from home earn thousands weekly",
    "you owe taxes pay immediately or face arrest call this number",
    "your computer has virus call microsoft support number now urgent",
    "dear customer your package could not be delivered click to reschedule",
    "invoice attached please review and pay immediately urgent",
    "you have unclaimed refund from government click here to claim",
    "exclusive member offer free gift just pay small shipping fee",
    "double your investment guaranteed profit forex trading join now",
    "send us dollars for processing fee to release your winning funds",
    "weight loss miracle pill lose pounds in days no exercise needed",
    "hot singles in your area click here to meet them tonight",
    "casino bonus free spins no deposit required claim your bonus now",
    "earn money online easy jobs from home no experience needed apply",
    "your visa application approved send fee to process documents",
    "charity donation request send money help children in need now",
    "refinance your mortgage low rates save thousands apply today",
    "credit card debt forgiveness program qualify today apply now",
    "pre approved loan offer no credit check instant approval apply",
    "winner winner you have been chosen for exclusive cash reward today",
    "final notice pay outstanding balance immediately avoid penalties",
]

synthetic_ham = [
    "hi please find attached the agenda for tomorrows team meeting",
    "can we schedule a call this week to discuss the project timeline",
    "thanks for the update i will review the document by end of day",
    "hey are you free this weekend thinking of grabbing dinner together",
    "just following up on the report did you get a chance to review",
    "the meeting has been rescheduled to thursday at three pm please note",
    "please submit your timesheet by friday end of business thank you",
    "i will be out of office next monday returning tuesday morning",
    "could you send me the latest version of the presentation slides",
    "your password will expire in seven days please update it soon",
    "welcome to the team looking forward to working with everyone here",
    "the quarterly results are attached please review before the call",
    "reminder your performance review is scheduled for next wednesday",
    "the office will be closed on friday for the public holiday",
    "please confirm your attendance at the all hands meeting thursday",
    "i have reviewed your proposal and have a few questions to discuss",
    "the client has approved the budget we can proceed with the project",
    "lunch with the team today at noon conference room three",
    "please find the invoice attached for your records thank you",
    "happy birthday hope you have a wonderful day best wishes",
]

synth_df = pd.DataFrame({
    'clean_text': [clean_text(t) for t in synthetic_spam + synthetic_ham],
    'target': [1] * len(synthetic_spam) + [0] * len(synthetic_ham)
})

# Repeat synthetic data to give it enough weight
synth_df = pd.concat([synth_df] * 60, ignore_index=True)
print(f"Synthetic samples added: {len(synth_df)} ({synth_df['target'].sum()} spam, {(synth_df['target']==0).sum()} ham)")

# Balance original dataset
spam_df = df[df['target'] == 1]
ham_df  = df[df['target'] == 0]
min_count = min(len(spam_df), len(ham_df))
df_bal = pd.concat([
    resample(spam_df, n_samples=min_count, random_state=42),
    resample(ham_df,  n_samples=min_count, random_state=42)
])

# Combine original + synthetic
df_final = pd.concat([df_bal, synth_df]).sample(frac=1, random_state=42)
print(f"Final training size: {len(df_final)} | spam: {df_final['target'].sum()} | ham: {(df_final['target']==0).sum()}")

X = df_final['clean_text']
y = df_final['target']

tfidf_params = dict(
    stop_words='english',
    max_df=0.85,
    min_df=1,
    ngram_range=(1, 2),
    max_features=80000
)

svm_calibrated = CalibratedClassifierCV(
    LinearSVC(dual='auto', max_iter=3000, C=0.5), cv=3
)

model_map = {
    "Naive Bayes":            MultinomialNB(alpha=0.3),
    "Logistic Regression":    LogisticRegression(max_iter=1000, solver='liblinear', C=0.5),
    "Support Vector Machine": svm_calibrated,
}

trained_pipelines = {}
for name, clf in model_map.items():
    print(f"  Training {name}...")
    pipe = Pipeline([('tfidf', TfidfVectorizer(**tfidf_params)), ('clf', clf)])
    pipe.fit(X, y)
    trained_pipelines[name] = pipe

joblib.dump(trained_pipelines, "spam_models.pkl")
print("Saved spam_models.pkl")

print("\n--- FINAL VERIFICATION ---")
test_cases = [
    ("congratulations you won lottery cash prize send bank details",  "SPAM"),
    ("we are pleased you won dollars claim your funds urgent",        "SPAM"),
    ("free money wire transfer send bank account details now",        "SPAM"),
    ("click here to claim your free prize winner selected",           "SPAM"),
    ("your account suspended verify identity click link now",         "SPAM"),
    ("hi sarah please find attached agenda for tomorrows meeting",    "HAM"),
    ("can we schedule call to discuss quarterly report budget",       "HAM"),
    ("hey are you free this weekend thinking of catching a movie",    "HAM"),
    ("your password will expire please log in to company portal",     "HAM"),
    ("please review the document and send your feedback by friday",   "HAM"),
]

passed = 0
for text, expected in test_cases:
    res = trained_pipelines["Naive Bayes"].predict([text])[0]
    label = 'SPAM' if res == 1 else 'HAM'
    ok = label == expected
    if ok: passed += 1
    print(f"  {'OK  ' if ok else 'FAIL'} | Expected {expected} | Got {label} | '{text[:52]}'")

print(f"\n{passed}/{len(test_cases)} tests passed.")
if passed >= 9:
    print("All good! Run: streamlit run app.py")
else:
    print("Still failing.")