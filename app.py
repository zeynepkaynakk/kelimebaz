import random
import urllib.request
import streamlit as st
from kelimeler import OZEL_KELIMELER

# 1. SAYFA AYARLARI
st.set_page_config(page_title="Kelimebaz - Özel Wordle", page_icon="🎄", layout="centered")

# Türkçe karakter uyumlu büyütme fonksiyonu
def tr_upper(text):
    return text.replace("i", "İ").replace("ı", "I").replace("â", "A").replace("î", "İ").replace("û", "U").upper()

# 2. KELİME HAVUZUNU TEMİZLE VE HAZIRLA
# Her uzunluk için tam eşleşen ve tekrar etmeyen kelimeleri al
TEMIZ_HAVUZ = {}
for uzunluk, liste in OZEL_KELIMELER.items():
    benzersiz = list({tr_upper(k.strip()) for k in liste if len(k.strip()) == uzunluk and k.strip().isalpha()})
    TEMIZ_HAVUZ[uzunluk] = benzersiz

# 3. GERÇEK TÜRKÇE SÖZLÜK DOĞRULAMASI (İnternetten 1 kez çekilip hafızada tutulur)
@st.cache_data(show_spinner=False)
def turkce_sozluk_yukle():
    gecerli_kelimeler = set()
    # Önce kendi özel kelimelerimizi kesin geçerli olarak ekle
    for liste in TEMIZ_HAVUZ.values():
        gecerli_kelimeler.update(liste)
        
    # Açık kaynak geniş Türkçe kelime listesini çek
    url = "https://raw.githubusercontent.com/mertemin/turkish-word-list/master/words.txt"
    try:
        req = urllib.request.urlopen(url, timeout=5)
        icerik = req.read().decode("utf-8")
        for satir in icerik.splitlines():
            kelime = tr_upper(satir.strip())
            if kelime.isalpha() and 4 <= len(kelime) <= 10:
                gecerli_kelimeler.add(kelime)
    except Exception:
        # İnternet bağlantısı anlık koparsa bile kendi havuzumuzla oyun çalışmaya devam eder
        pass
    return gecerli_kelimeler

SOZLUK = turkce_sozluk_yukle()

# 4. OYUN DURUMUNU HAFIZADA TUTMA
if "harf_sayisi" not in st.session_state:
    st.session_state.harf_sayisi = 5
if "hedef_kelime" not in st.session_state:
    st.session_state.hedef_kelime = random.choice(TEMIZ_HAVUZ[5])
if "tahminler" not in st.session_state:
    st.session_state.tahminler = []
if "oyun_bitti" not in st.session_state:
    st.session_state.oyun_bitti = False

def oyunu_sifirla(yeni_uzunluk):
    st.session_state.harf_sayisi = yeni_uzunluk
    st.session_state.hedef_kelime = random.choice(TEMIZ_HAVUZ[yeni_uzunluk])
    st.session_state.tahminler = []
    st.session_state.oyun_bitti = False

# 5. ARAYÜZ BAŞLIĞI VE HARF SEÇİMİ
st.title("🎄 Özel Türkçe Wordle")
st.caption("Anneye özel seçilmiş, nitelikli ve köklü kelimelerden oluşan kelime oyunu.")

secilen_uzunluk = st.radio(
    "Kaç harfli kelime oynamak istersin?",
    options=[4, 5, 6, 7, 8, 9, 10],
    horizontal=True,
    index=[4, 5, 6, 7, 8, 9, 10].index(st.session_state.harf_sayisi)
)

# Kullanıcı harf sayısını değiştirirse oyunu yenile
if secilen_uzunluk != st.session_state.harf_sayisi:
    oyunu_sifirla(secilen_uzunluk)
    st.rerun()

# Seçili kategoride kaç kelime olduğunu bilgi olarak göster
st.markdown(f"<small style='color:gray;'>Bu kategoride <b>{len(TEMIZ_HAVUZ[secilen_uzunluk])}</b> özel kelime bulunuyor.</small>", unsafe_allow_html=True)

# 6. RENKLENDİRME VE KUTUCUK ÇİZİMİ
def tahmin_kutulari_ciz(tahmin, hedef):
    uzunluk = len(hedef)
    renkler = ["#787c7e"] * uzunluk  # Gri (Yok)
    hedef_harfler = list(hedef)
    
    # Yeşil (Doğru yer)
    for i in range(uzunluk):
        if tahmin[i] == hedef[i]:
            renkler[i] = "#6aaa64"
            hedef_harfler[i] = None
            
    # Sarı (Yanlış yer)
    for i in range(uzunluk):
        if renkler[i] != "#6aaa64" and tahmin[i] in hedef_harfler:
            renkler[i] = "#c9b458"
            hedef_harfler[hedef_harfler.index(tahmin[i])] = None

    # Uzun kelimelerde (9-10 harf) ekrana sığması için kutu boyutunu dinamik ayarla
    kutu_boyut = "44px" if uzunluk <= 7 else ("36px" if uzunluk <= 8 else "31px")
    font_boyut = "20px" if uzunluk <= 7 else ("17px" if uzunluk <= 8 else "15px")

    html = '<div style="display: flex; gap: 5px; margin-bottom: 7px; justify-content: center;">'
    for harf, renk in zip(tahmin, renkler):
        html += f'''
        <div style="
            width: {kutu_boyut}; height: {kutu_boyut}; 
            background-color: {renk}; color: white; 
            font-size: {font_boyut}; font-weight: bold; 
            display: flex; align-items: center; justify-content: center; 
            border-radius: 6px; user-select: none;">
            {harf}
        </div>'''
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)

# Geçmiş tahminleri ekrana çiz
for t in st.session_state.tahminler:
    tahmin_kutulari_ciz(t, st.session_state.hedef_kelime)

# 7. TAHMİN GİRİŞ ALANI VE SÖZLÜK KONTROLÜ
if not st.session_state.oyun_bitti:
    with st.form(key="tahmin_formu", clear_on_submit=True):
        girilen = st.text_input(
            f"{st.session_state.harf_sayisi} harfli tahminini yaz (Kalan hak: {6 - len(st.session_state.tahminler)}):", 
            max_chars=st.session_state.harf_sayisi
        )
        gonder = st.form_submit_button("Tahmin Et")

        if gonder:
            tahmin = tr_upper(girilen.strip())
            if len(tahmin) != st.session_state.harf_sayisi:
                st.warning(f"⚠️ Lütfen tam olarak {st.session_state.harf_sayisi} harfli bir kelime gir.")
            elif not tahmin.isalpha():
                st.warning("⚠️ Lütfen sadece harf kullan.")
            elif tahmin in st.session_state.tahminler:
                st.info("ℹ️ Bu kelimeyi zaten denedin, farklı bir kelime yaz.")
            elif len(SOZLUK) > 1000 and tahmin not in SOZLUK:
                st.error(f"❌ **'{tahmin}'** sözlükte bulunamadı! Lütfen geçerli bir Türkçe kelime gir.")
            else:
                st.session_state.tahminler.append(tahmin)
                if tahmin == st.session_state.hedef_kelime:
                    st.session_state.oyun_bitti = True
                elif len(st.session_state.tahminler) >= 6:
                    st.session_state.oyun_bitti = True
                st.rerun()

# 8. OYUN SONU EKRANI
if st.session_state.oyun_bitti:
    if st.session_state.tahminler[-1] == st.session_state.hedef_kelime:
        st.success(f"🎉 Harika! {len(st.session_state.tahminler)} denemede bildin: **{st.session_state.hedef_kelime}**")
        st.balloons()
    else:
        st.error(f"Hakkın doldu! Doğru kelime: **{st.session_state.hedef_kelime}**")
        
    if st.button("Yeni Kelime ile Oyna"):
        oyunu_sifirla(st.session_state.harf_sayisi)
        st.rerun()
