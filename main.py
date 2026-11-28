import os
import json
import streamlit as st
from PIL import Image

st.set_page_config(page_title="Kunden-Bildbewertung", layout="wide")

# 1. Kunden-Namen aus der URL auslesen
query_params = st.query_params
kunde = query_params.get("kunde", "").lower().strip()

# 2. Zuordnung von Kunden zu ihren Passwörtern
# (Kannst du beliebig erweitern)
kunden_passwoerter = {
    "anna": "geheim123",
    "mueller": "familie2026",
    "jasin": "jasin123"
}

# Prüfen, ob der Kunde in der URL existiert
if not kunde or kunde not in kunden_passwoerter:
    st.error("❌ Ungültiger oder fehlender Kunden-Link. Bitte verwende den Link aus deiner E-Mail.")
    st.stop()

# 3. Session-State für den Login-Status initialisieren
if f"authenticated_{kunde}" not in st.session_state:
    st.session_state[f"authenticated_{kunde}"] = False

# 4. Passwort-Eingabe erzwingen, falls noch nicht eingeloggt
if not st.session_state[f"authenticated_{kunde}"]:
    st.title(f"🔐 Geschützter Bereich für {kunde.capitalize()}")
    st.write("Bitte gib das Passwort ein, das du vom Fotografen erhalten hast.")
    
    entered_password = st.text_input("Passwort", type="password", key=f"pwd_{kunde}")
    
    if st.button("Anmelden"):
        if entered_password == kunden_passwoerter[kunde]:
            st.session_state[f"authenticated_{kunde}"] = True
            st.rerun()
        else:
            st.error("❌ Falsches Passwort. Bitte versuche es erneut.")
    st.stop()  # Hält die App hier an, solange kein Login erfolgt ist

# --- AB HIER: EINGELOGGT UND SICHER ---
st.title(f"📷 Bildauswahl & Bewertung")
st.markdown(f"Hallo **{kunde.capitalize()}**! Wähle hier deine Favoriten aus und bewerte die Bilder.")

BASE_FOLDER = "kunden_bilder"
customer_folder = os.path.join(BASE_FOLDER, kunde)
rating_file = f"bewertungen_{kunde}.json"

# Bewertungen laden
if os.path.exists(rating_file):
    with open(rating_file, "r") as f:
        ratings = json.load(f)
else:
    ratings = {}

# Bilder anzeigen und bewerten
if os.path.exists(customer_folder):
    images = [f for f in os.listdir(customer_folder) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    
    if not images:
        st.warning(f"Keine Bilder im Ordner für '{kunde}' gefunden.")
    else:
        cols = st.columns(3)
        
        for i, img_name in enumerate(images):
            img_path = os.path.join(customer_folder, img_name)
            col = cols[i % 3]
            
            with col:
                image = Image.open(img_path)
                st.image(image, caption=img_name, use_column_width=True)
                
                current_rating = ratings.get(img_name, 3)
                new_rating = st.slider("Bewertung", 1, 5, current_rating, key=f"{kunde}_{img_name}")
                ratings[img_name] = new_rating

        if st.button("Bewertungen speichern"):
            with open(rating_file, "w") as f:
                json.dump(ratings, f)
            st.success("Vielen Dank! Deine Bewertungen wurden erfolgreich gespeichert.")
else:
    st.error(f"Der Ordner '{customer_folder}' existiert auf dem Server nicht.")