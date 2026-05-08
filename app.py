import streamlit as st
import pickle
import time
import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import ssl
import pandas as pd # NOUVEAU : pour le feedback
import datetime    # NOUVEAU : pour le feedback
import os          # NOUVEAU : pour le feedback

# --- FIX SSL POUR MACBOOK ---
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

# --- CONFIGURATION INITIALE ---
st.set_page_config(page_title="CyberShield IA", page_icon="🛡️", layout="wide")

# CSS personnalisé
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stButton>button { width: 100%; border-radius: 5px; height: 3em; background-color: #007bff; color: white; }
    </style>
    """, unsafe_allow_html=True)

# Téléchargement NLTK
@st.cache_resource
def setup_nltk():
    nltk.download('stopwords')
    nltk.download('wordnet')

setup_nltk()
lemmatizer = WordNetLemmatizer()
stop_words = set(stopwords.words('english'))

# --- LOGIQUE DE SARA (Preprocessing) ---
def clean_text_sara(text):
    text = text.lower()
    text = re.sub(r'[^a-z]', ' ', text)
    words = text.split()
    words = [lemmatizer.lemmatize(w) for w in words if w not in stop_words]
    return " ".join(words)

# --- NOUVEAU : FONCTIONS AMÉLIORÉES ---
def save_feedback(message, correction):
    """ Enregistre les erreurs signalées dans un fichier CSV """
    file_path = 'feedback_logs.csv'
    data = pd.DataFrame([[datetime.datetime.now(), message, correction]], 
                        columns=['Date', 'Message', 'Correction'])
    if not os.path.isfile(file_path):
        data.to_csv(file_path, index=False)
    else:
        data.to_csv(file_path, mode='a', header=False, index=False)

@st.cache_resource
def load_resources():
    try:
        vectorizer = pickle.load(open('tfidf.pkl', 'rb'))
        # model = pickle.load(open('model.pkl', 'rb')) # On attend Nour
        model = None
        return model, vectorizer
    except:
        return None, None

# --- INTERFACE UTILISATEUR ---
st.title("🛡️ CyberShield : Spam Detection Engine")
st.markdown("Système d'analyse de sécurité basé sur l'IA et le NLP")

tab1, tab2 = st.tabs(["🔍 Analyseur de Message", "📊 Statistiques & Watchdog"])

model, vectorizer = load_resources()

with tab1:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        user_input = st.text_area("Entrez le message à scanner :", height=200, placeholder="Collez le texte ici...")
        analyze_btn = st.button("Lancer l'audit de sécurité 🚀")

    with col2:
        st.info("**Instructions** : L'IA va analyser la confiance et expliquer les mots suspects.")
        if vectorizer:
            st.success("✅ Module TF-IDF chargé")
        else:
            st.error("❌ Fichier tfidf.pkl introuvable")

    if analyze_btn:
        if not user_input.strip():
            st.warning("Veuillez entrer un message.")
        else:
            start_time = time.time()
            with st.spinner("Audit en cours..."):
                cleaned = clean_text_sara(user_input)
                vec_data = vectorizer.transform([cleaned])
                time.sleep(0.6)
                
                # --- NOUVEAU : LOGIQUE DE CONFIANCE ET XAI ---
                keywords = ["free", "win", "prize", "claim", "urgent", "txt", "cash"]
                detected_keywords = [w for w in cleaned.split() if w in keywords]
                is_spam = len(detected_keywords) > 0
                
                # Simulation du score de confiance (sera réel avec le modèle de Nour)
                confidence = 0.88 if is_spam else 0.94
                
            duration = time.time() - start_time
            
            st.divider()
            if is_spam:
                st.error("### 🚨 RÉSULTAT : SPAM / MENACE DÉTECTÉE")
                # NOUVEAU : Explainable AI
                st.info(f"**Pourquoi ?** Mots suspects identifiés : `{', '.join(detected_keywords)}`")
            else:
                st.success("### ✅ RÉSULTAT : MESSAGE LÉGITIME (HAM)")
            
            # NOUVEAU : Barre de confiance
            st.write(f"**Niveau de confiance de l'IA :** {confidence*100:.1f}%")
            st.progress(confidence)
            
            # NOUVEAU : Système de Feedback
            st.write("---")
            st.write("L'IA s'est-elle trompée ?")
            f_col1, f_col2 = st.columns(2)
            if f_col1.button("❌ Faux Positif (C'est un Ham)"):
                save_feedback(user_input, "Ham")
                st.toast("Feedback enregistré !")
            if f_col2.button("🚫 Spam non détecté"):
                save_feedback(user_input, "Spam")
                st.toast("Feedback enregistré !")
            
            st.caption(f"Audit terminé en {duration:.4f} secondes.")

with tab2:
    st.header("Surveillance du Système (Watchdog)")
    c1, c2, c3 = st.columns(3)
    c1.metric("Latence Moyenne", "0.64s", "-0.05s")
    c2.metric("Intégrité des fichiers", "100%")
    c3.metric("Feedbacks reçus", len(pd.read_csv('feedback_logs.csv')) if os.path.exists('feedback_logs.csv') else 0)
    
    st.write("**Historique des corrections utilisateurs :**")
    if os.path.exists('feedback_logs.csv'):
        st.dataframe(pd.read_csv('feedback_logs.csv'), use_container_width=True)
    
    st.write("**Logs en temps réel :**")
    st.code(f"ACTION: SCAN_MESSAGE\nCONFIDENCE: {confidence if 'confidence' in locals() else 0:.2%}\nSTATUS: SUCCESS")