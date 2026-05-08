import pandas as pd
import re
import nltk
import pickle

from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer

print("START PREPROCESSING")

nltk.download('stopwords')
nltk.download('wordnet')

df = pd.read_csv("data/spam.csv", encoding='latin-1')

df = df[['v1', 'v2']]
df.columns = ['label', 'message']

df.dropna(inplace=True)
df.drop_duplicates(inplace=True)

lemmatizer = WordNetLemmatizer()
stop_words = set(stopwords.words('english'))

def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-z]', ' ', text)
    words = text.split()

    words = [
        lemmatizer.lemmatize(w)
        for w in words
        if w not in stop_words
    ]

    return " ".join(words)

df['clean_message'] = df['message'].apply(clean_text)

tfidf = TfidfVectorizer(max_features=3000, ngram_range=(1,2))

X = tfidf.fit_transform(df['clean_message'])

y = df['label'].map({'ham': 0, 'spam': 1})

pickle.dump(tfidf, open("tfidf.pkl", "wb"))

df.to_csv("cleaned_spam.csv", index=False)

print("DONE")
print(X.shape)