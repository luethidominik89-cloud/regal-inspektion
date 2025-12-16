import streamlit as st
import pandas as pd
from fpdf import FPDF
from datetime import datetime
from PIL import Image
import io

st.set_page_config(page_title="Regal-Check Pro", layout="centered")

# --- APP LOGIK ---
if 'inspections' not in st.session_state:
    st.session_state.inspections = []

st.title("🛡️ Regal-Inspektions-System")
st.info("Erfassen Sie Schäden gemäß DIN EN 15635")

# --- STAMMDATEN ---
with st.expander("Kunden- & Prüferinformationen", expanded=True):
    col_a, col_b = st.columns(2)
    kunde = col_a.text_input("Kunde / Objekt")
    inspektor = col_b.text_input("Geprüft von (Name)")
    datum = st.date_input("Datum der Prüfung", datetime.now())

# --- EINGABEMASKE ---
st.subheader("⚠️ Schadensaufnahme")
c1, c2 = st.columns(2)

with c1:
    regal_id = st.text_input("Regal-Bezeichnung / Zeile")
    bauteil = st.selectbox("Betroffenes Bauteil", ["Stütze", "Traverse", "Fachboden", "Rammschutz", "Sonstiges"])
    kategorie = st.select_slider("Gefahrenstufe", options=["Grün", "Gelb", "ROT"], value="Grün")

with c2:
    ursache = st.text_input("Ursache / Beschreibung")
    massnahme = st.text_area("Maßnahme (z.B. Austausch, Sperrung)")
    foto = st.file_uploader("Foto hochladen", type=['png', 'jpg', 'jpeg'])

if st.button("Schaden protokollieren"):
    # Foto verarbeiten
    img_path = None
    if foto:
        img = Image.open(foto)
        img_path = f"temp_img_{len(st.session_state.inspections)}.jpg"
        img.save(img_path)

    st.session_state.inspections.append({
        "Regal": regal_id,
        "Bauteil": bauteil,
        "Stufe": kategorie,
        "Mangel": ursache,
        "Massnahme": massnahme,
        "Foto": img_path
    })
    st.success(f"Schaden an {regal_id} hinzugefügt.")

# --- BERICHTS-GENERATOR ---
if st.session_state.inspections:
    st.divider()
    st.subheader("Aktuelle Mängelliste")
    df = pd.DataFrame(st.session_state.inspections).drop(columns=['Foto'])
    st.table(df)

    if st.button("PDF-Bericht erstellen"):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(200, 10, txt=f"Inspektionsbericht: {kunde}", ln=True, align='C')
        
        pdf.set_font("Arial", size=10)
        pdf.cell(200, 10, txt=f"Datum: {datum} | Prüfer: {inspektor}", ln=True, align='C')
        pdf.ln(10)

        for item in st.session_state.inspections:
            pdf.set_font("Arial", 'B', 12)
            # Farbe je nach Stufe
            color = (255, 0, 0) if item['Stufe'] == "ROT" else (255, 165, 0) if item['Stufe'] == "Gelb" else (0, 128, 0)
            pdf.set_text_color(*color)
            pdf.cell(0, 10, txt=f"Regal: {item['Regal']} - Status: {item['Stufe']}", ln=True)
            
            pdf.set_text_color(0, 0, 0)
            pdf.set_font("Arial", size=10)
            pdf.multi_cell(0, 5, txt=f"Bauteil: {item['Bauteil']}\nMangel: {item['Mangel']}\nMassnahme: {item['Massnahme']}")
            
            if item['Foto']:
                pdf.image(item['Foto'], x=10, w=50)
            pdf.ln(5)
            pdf.cell(0, 0, "", "T", ln=True) # Trennlinie
            pdf.ln(5)

        pdf_output = pdf.output(dest='S').encode('latin-1', 'replace')
        st.download_button(label="📥 PDF Herunterladen", data=pdf_output, file_name=f"Bericht_{kunde}.pdf", mime="application/pdf")