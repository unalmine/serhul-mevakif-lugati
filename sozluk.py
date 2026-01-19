import streamlit as st
import json
import requests
import os
import base64

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="Mevâkıf Lügatı", page_icon="🌌", layout="centered")

# --- ARKA PLAN (YEREL) ---
def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

bg_img_code = "background-color: #0b1021;"
if os.path.exists("background.jpg"):
    bin_str = get_base64_of_bin_file("background.jpg")
    bg_img_code = f"""
        background-image: url("data:image/jpg;base64,{bin_str}");
        background-size: cover;
        background-attachment: fixed;
        background-position: center;
    """

# --- CSS TASARIMI ---
st.markdown(f"""
<style>
    .stApp {{ {bg_img_code} }}
    #MainMenu {{visibility: hidden;}}
    header {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    
    .big-font {{
        font-family: 'Georgia', serif; font-size: 4rem !important; font-weight: bold;
        text-align: center; color: #ffffff; margin-bottom: 10px;
        text-shadow: 0px 0px 20px rgba(255, 255, 255, 0.6);
    }}
    .subtitle {{
        font-family: 'Georgia', serif; font-style: italic; text-align: center;
        color: #dfe6e9; font-size: 1.4rem; margin-bottom: 50px;
        text-shadow: 0px 2px 5px rgba(0,0,0,0.8);
    }}
    /* Input ve Buton Stilleri */
    .stTextInput > div > div > input {{
        font-size: 1.3rem; padding: 12px 20px; border-radius: 8px;
        border: 1px solid rgba(255,255,255,0.3); background-color: rgba(255, 255, 255, 0.15);
        color: #ffffff; backdrop-filter: blur(10px);
    }}
    .stTextInput > div > div > input:focus {{
        border-color: #ffffff; background-color: rgba(255, 255, 255, 0.25);
        color: #ffffff;
    }}
    .stTextArea > div > div > textarea {{
        background-color: rgba(255, 255, 255, 0.1); color: white; border: 1px solid rgba(255,255,255,0.3);
    }}
    
    div.stButton > button {{
        width: 100%; height: 53px; background: linear-gradient(135deg, #0984e3, #00cec9) !important;
        color: white !important; font-size: 1.2rem; font-weight: bold; border-radius: 8px; border: none;
        box-shadow: 0px 4px 15px rgba(9, 132, 227, 0.4); transition: transform 0.2s;
    }}
    div.stButton > button:hover {{ transform: scale(1.03); }}
    
    .result-card {{
        background: rgba(16, 20, 35, 0.75); padding: 40px; border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.1); backdrop-filter: blur(15px);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37); margin-top: 40px; font-family: 'Georgia', serif;
    }}
    .word-title {{
        color: #ffffff; font-size: 2rem; font-weight: bold; border-bottom: 1px solid rgba(255,255,255,0.2);
        padding-bottom: 15px; margin-bottom: 20px; text-transform: uppercase; letter-spacing: 2px;
        text-shadow: 0px 0px 10px rgba(255,255,255,0.3);
    }}
    .meaning-text {{ font-size: 1.4rem; line-height: 1.7; color: #dfe6e9; }}
    .footer-text {{ text-align: center; color: rgba(255,255,255,0.4); font-size: 0.8rem; margin-top: 80px; }}
</style>
""", unsafe_allow_html=True)

# --- VERİTABANI İŞLEMLERİ ---
DOSYA_YOLU = "kelimeler.json"
def veri_yukle():
    if os.path.exists(DOSYA_YOLU):
        with open(DOSYA_YOLU, "r", encoding="utf-8") as f: return json.load(f)
    return {}
def veri_kaydet(yeni_veri):
    with open(DOSYA_YOLU, "w", encoding="utf-8") as f: json.dump(yeni_veri, f, ensure_ascii=False, indent=4)
veritabani = veri_yukle()

# --- GÜVENLİ YÖNETİCİ PANELİ (SİLME ÖZELLİĞİ EKLENDİ) ---
query_params = st.query_params
if query_params.get("admin") == "true":
    with st.sidebar:
        st.warning("🔒 GÜVENLİ GİRİŞ")
        
        girilen_sifre = st.text_input("Yönetici Şifresi:", type="password")
        
        if girilen_sifre == st.secrets["admin_password"]:
            st.success("Giriş Başarılı ✅")
            st.divider()
            
            # SEKME YAPISI (TABS)
            tab1, tab2 = st.tabs(["📝 Ekle / Düzenle", "🗑️ Sil"])
            
            # --- SEKME 1: EKLEME VE DÜZENLEME ---
            with tab1:
                st.info("Var olan kelimeyi yazarsan günceller.")
                y_kelime = st.text_input("Kelime").lower().strip()
                
                # Eğer kelime zaten varsa, eski anlamını otomatik getir (Kolaylık olsun)
                varsayilan_anlam = ""
                if y_kelime in veritabani:
                    varsayilan_anlam = veritabani[y_kelime]
                    st.caption(f"⚠️ Bu kelime zaten var. Kaydedersen güncellenir.")
                
                y_anlam = st.text_area("Anlamı", value=varsayilan_anlam, height=150)
                
                if st.button("Kaydet / Güncelle"):
                    if y_kelime and y_anlam:
                        veritabani[y_kelime] = y_anlam
                        veri_kaydet(veritabani)
                        st.success(f"'{y_kelime}' veritabanına işlendi!")
                        st.rerun() # Sayfayı yenile ki liste güncellensin
                    else:
                        st.error("Alanları boş bırakmayınız.")

            # --- SEKME 2: SİLME ---
            with tab2:
                st.error("Dikkat: Silinen kelime geri gelmez.")
                # Listeden seçmeli silme (Yazım hatası yapmamak için)
                if len(veritabani) > 0:
                    silinecek = st.selectbox("Silinecek Kelimeyi Seç:", options=list(veritabani.keys()))
                    
                    if st.button("Seçili Kelimeyi Sil"):
                        del veritabani[silinecek] # Python sözlüğünden sil
                        veri_kaydet(veritabani)   # Dosyayı güncelle
                        st.success(f"'{silinecek}' silindi!")
                        st.rerun()
                else:
                    st.write("Veritabanı şu an boş.")
            
            st.divider()
            if st.button("Admin Modundan Çık"):
                st.query_params.clear()
                st.rerun()
        
        elif girilen_sifre:
            st.error("Hatalı Şifre!")

# --- ARAYÜZ ---
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown('<div class="big-font">Şerhu\'l-Mevâkıf Lügatı</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">"İlim, manaya ulaşmaktır."</div>', unsafe_allow_html=True)

# ARAMA
with st.form(key='search_form'):
    col1, col2 = st.columns([4, 1], gap="small")
    with col1: word_input = st.text_input("", placeholder="Kelimeyi buraya yazınız...", label_visibility="collapsed")
    with col2: submit_button = st.form_submit_button(label='ARA', use_container_width=True)

# SONUÇ
word = word_input.lower().strip()
if submit_button or word:
    if word:
        if word in veritabani:
            st.markdown(f"""<div class="result-card"><div class="word-title">{word}</div><div class="meaning-text">{veritabani[word]}</div></div>""", unsafe_allow_html=True)
        else:
            def tdk_getir(w):
                try:
                    r = requests.get(f"https://sozluk.gov.tr/gts?ara={w}", timeout=2); d = r.json()
                    return d[0]["anlamlarListe"][0]["anlam"] if isinstance(d, list) else None
                except: return None
            anlam = tdk_getir(word)
            if anlam:
                st.markdown(f"""<div class="result-card" style="border: 1px solid rgba(255,200,200,0.3);"><div class="word-title" style="color: #ff7675;">{word} (Genel Sözlük)</div><p style="color: #fab1a0; font-size: 0.9rem;"><em>* Özel lügatta yok, TDK anlamı:</em></p><div class="meaning-text">{anlam}</div></div>""", unsafe_allow_html=True)
            else: st.error("Kayıt bulunamadı.")

st.markdown('<div class="footer-text">© 2026 Dijital Mevâkıf Projesi | v2.1 (CRUD)</div>', unsafe_allow_html=True)