# ===== 1. IMPORT LIBRARY =====
import pandas as pd
import pickle

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from imblearn.over_sampling import SMOTE

with open('utils/tfidf_vectorizer.pkl', 'rb') as f:
    vectorizer2 = pickle.load(f)

def tfidf(texts):
    # ===== 2. LOAD DATA HASIL PREPROCESSING =====
    df = pd.DataFrame(texts, columns=['stemming'])

    # ===== 3. BERSIHKAN DATA =====
    df['stemming'] = df['stemming'].astype(str)

    df = df.dropna(subset=['stemming'])
    df = df[df['stemming'].str.strip() != '']

    df.reset_index(drop=True, inplace=True)

    # ===== 4. PISAHKAN FITUR DAN LABEL =====
    X_text = df['stemming']
    # y = df['label']

    # ===== 5. VEKTORISASI TF-IDF =====
    # vectorizer = TfidfVectorizer(
    #     max_features=5000,
    #     ngram_range=(1, 2),
    #     sublinear_tf=True
    # )

    X = vectorizer2.transform(X_text)

    # TEST_SIZE = 0.1
    # X_train, X_test, y_train, y_test = train_test_split(X, test_size=TEST_SIZE, random_state=42, stratify=None)

    return X