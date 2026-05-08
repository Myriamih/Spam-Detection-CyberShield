import pickle

# Charger TF-IDF
tfidf = pickle.load(open("tfidf.pkl", "rb"))

print("TF-IDF chargé avec succès")

# Tester phrase
sample = ["free money win now"]

vector = tfidf.transform(sample)

print(vector.shape)