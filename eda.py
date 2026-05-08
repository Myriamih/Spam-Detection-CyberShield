print("EDA WORKING")
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

print("START EDA")

# Charger dataset (IMPORTANT encoding)
df = pd.read_csv("data/spam.csv", encoding='latin-1')

# Garder seulement colonnes utiles
df = df[['v1', 'v2']]
df.columns = ['label', 'message']

# Nettoyage
df.dropna(inplace=True)
df.drop_duplicates(inplace=True)

print("\n=== HEAD ===")
print(df.head())

print("\n=== SHAPE ===")
print(df.shape)

print("\n=== LABEL COUNT ===")
print(df['label'].value_counts())

# Longueur message
df['length'] = df['message'].apply(len)

print("\n=== LENGTH AVG ===")
print(df.groupby('label')['length'].mean())

# Plot
sns.countplot(x='label', data=df)
plt.title("Spam vs Ham")
plt.show()

print("EDA DONE")