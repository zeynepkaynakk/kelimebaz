import random
import time
import urllib.request
import streamlit as st
from kelimeler import OZEL_KELIMELER
import streamlit as st
import streamlit.components.v1 as components

# 1. SAYFA AYARLARI VE ÖZEL CSS
st.set_page_config(
    page_title="Kelimebaz - Özel Wordle & Lingo",
    page_icon="🎄",
    layout="centered"
)

# 2. OYUN SEKMELERİ (Üstte tıklanabilir menü oluşturur)
tab_wordle, tab_tetris, tab_block, tab_connections = st.tabs([
    "🟩 Wordle & Lingo",
    "🟦 Tetris",
    "🟧 Block Blast",
    "🟪 Connections"
])

# --- 1. SEKME: SENİN MEVCUT WORDLE & LINGO KODUN ---
with tab_wordle:
    # Türkçe karakter uyumlu ve şapkasız büyütme fonksiyonu
    def tr_upper(text):
        degisimler = {
            # ... kendi mevcut kodlarının tamamını bu blok (4 boşluk içeride) altına al ...
        }
    # (Mevcut Wordle / Lingo oyununun geri kalan tüm kodları burada duracak)


# --- 2. SEKME: TETRİS ---
with tab_tetris:
    try:
        with open("tetris.html", "r", encoding="utf-8") as f:
            tetris_html = f.read()
        components.html(tetris_html, height=780, scrolling=True)
    except FileNotFoundError:
        st.warning("tetris.html dosyası bulunamadı. GitHub'da app.py ile aynı klasöre yüklediğinden emin ol.")


# --- 3. SEKME: BLOCK BLAST ---
with tab_block:
    try:
        with open("block-blast.html", "r", encoding="utf-8") as f:
            block_html = f.read()
        components.html(block_html, height=720, scrolling=True)
    except FileNotFoundError:
        st.warning("block-blast.html dosyası bulunamadı. GitHub'da app.py ile aynı klasöre yüklediğinden emin ol.")


# --- 4. SEKME: CONNECTIONS ---
with tab_connections:
    try:
        with open("connections.html", "r", encoding="utf-8") as f:
            connections_html = f.read()
        components.html(connections_html, height=720, scrolling=True)
    except FileNotFoundError:
        st.warning("connections.html dosyası bulunamadı. GitHub'da app.py ile aynı klasöre yüklediğinden emin ol.")
# Türkçe karakter uyumlu ve şapkasız büyütme fonksiyonu
def tr_upper(text):
    degisimler = {
        "i": "İ", "ı": "I",
        "â": "A", "Â": "A",
        "î": "İ", "Î": "İ",
        "û": "U", "Û": "U"
    }
    for eski, yeni in degisimler.items():
        text = text.replace(eski, yeni)
    return text.upper()

# 2. KELİME HAVUZUNU TEMİZLE VE HAZIRLA
TEMIZ_HAVUZ = {}
for uzunluk, liste in OZEL_KELIMELER.items():
    benzersiz = list({tr_upper(k.strip()) for k in liste if len(tr_upper(k.strip())) == uzunluk and k.strip().isalpha()})
    TEMIZ_HAVUZ[uzunluk] = benzersiz

# 3. GERÇEK TÜRKÇE SÖZLÜK DOĞRULAMASI (DİVA dahil)
@st.cache_data(show_spinner=False)
def turkce_sozluk_yukle():
    gecerli_kelimeler = {"DİVA", "SUKUN", "İDRA"}
    for liste in TEMIZ_HAVUZ.values():
        gecerli_kelimeler.update(liste)
        
    url = "https://raw.githubusercontent.com/mertemin/turkish-word-list/master/words.txt"
    try:
        req = urllib.request.urlopen(url, timeout=5)
        icerik = req.read().decode("utf-8")
        for satir in icerik.splitlines():
            kelime = tr_upper(satir.strip())
            if kelime.isalpha() and 4 <= len(kelime) <= 10:
                gecerli_kelimeler.add(kelime)
    except Exception:
        pass
    return gecerli_kelimeler

SOZLUK = turkce_sozluk_yukle()

# 4. TEKRARSIZ KARIŞIK DESTE (SHUFFLE DECK) MEKANİZMASI
if "desteler" not in st.session_state:
    st.session_state.desteler = {}

def siradaki_kelimeyi_cek(uzunluk):
    # Eğer o uzunluk için deste yoksa veya içindeki tüm kelimeler oynanıp bittiyse yeniden karıştır
    if uzunluk not in st.session_state.desteler or len(st.session_state.desteler[uzunluk]) == 0:
        yeni_liste = TEMIZ_HAVUZ[uzunluk].copy()
        random.shuffle(yeni_liste)
        st.session_state.desteler[uzunluk] = yeni_liste
    # Destenin en üstündeki kelimeyi çek ve listeden çıkar (bir daha deste bitene kadar gelmez)
    return st.session_state.desteler[uzunluk].pop()

# 5. OYUN DURUMU VE LİNGO ZAMANLAYICI YÖNETİMİ
if "oyun_modu" not in st.session_state:
    st.session_state.oyun_modu = "Klasik Wordle"
if "harf_sayisi" not in st.session_state:
    st.session_state.harf_sayisi = 5
if "hedef_kelime" not in st.session_state:
    st.session_state.hedef_kelime = siradaki_kelimeyi_cek(5)
if "tahminler" not in st.session_state:
    st.session_state.tahminler = []
if "oyun_bitti" not in st.session_state:
    st.session_state.oyun_bitti = False
if "kaybetme_nedeni" not in st.session_state:
    st.session_state.kaybetme_nedeni = ""
if "tur_baslangic" not in st.session_state:
    st.session_state.tur_baslangic = time.time()

def oyunu_sifirla(yeni_uzunluk, yeni_mod=None):
    if yeni_mod:
        st.session_state.oyun_modu = yeni_mod
    st.session_state.harf_sayisi = yeni_uzunluk
    st.session_state.hedef_kelime = siradaki_kelimeyi_cek(yeni_uzunluk)
    st.session_state.tahminler = []
    st.session_state.oyun_bitti = False
    st.session_state.kaybetme_nedeni = ""
    st.session_state.tur_baslangic = time.time()

# 6. ÜST MENÜ: OYUN MODU VE HARF SEÇİMİ
st.title("🎄 Özel Türkçe Wordle")
st.caption("Rukiye Hanım'a özel seçilmiş, nitelikli kelimelerden oluşan kelime oyunu.")

col_mod, col_bilgi = st.columns([2, 1])
with col_mod:
    secilen_mod = st.radio(
        "Oyun Modu:",
        options=["Klasik Wordle", "Lingo Modu (10 sn/tur)"],
        horizontal=True,
        index=0 if st.session_state.oyun_modu == "Klasik Wordle" else 1
    )

if secilen_mod != st.session_state.oyun_modu:
    oyunu_sifirla(st.session_state.harf_sayisi, secilen_mod)
    st.rerun()

secilen_uzunluk = st.radio(
    "Harf Sayısı:",
    options=[4, 5, 6, 7, 8, 9, 10],
    horizontal=True,
    index=[4, 5, 6, 7, 8, 9, 10].index(st.session_state.harf_sayisi)
)

if secilen_uzunluk != st.session_state.harf_sayisi:
    oyunu_sifirla(secilen_uzunluk)
    st.rerun()

kalan_deste = len(st.session_state.desteler.get(secilen_uzunluk, []))
st.markdown(
    f"<small style='color:gray;'>Bu kategoride <b>{len(TEMIZ_HAVUZ[secilen_uzunluk])}</b> özel kelime var "
    f"(Tur bitimine kalan yeni kelime: <b>{kalan_deste}</b>).</small>",
    unsafe_allow_html=True
)

# LİNGO MODU İPUCU VE SÜRE KONTROLÜ
lingo_aktif = st.session_state.oyun_modu.startswith("Lingo")
if lingo_aktif and not st.session_state.oyun_bitti:
    gecen_sure = time.time() - st.session_state.tur_baslangic
    kalan_sure = max(0, int(10 - gecen_sure))
    st.info(f"⚡ **Lingo Kuralı:** Kelime **{st.session_state.hedef_kelime[0]}** harfi ile başlamalıdır! | ⏱️ Bu tahmin için kalan süre: **{kalan_sure} sn** (Toplam 60 sn)")
    if gecen_sure > 10:
        st.session_state.oyun_bitti = True
        st.session_state.kaybetme_nedeni = "⏰ 10 saniyelik tahmin süreniz doldu!"
        st.rerun()

# 7. RENKLENDİRME VE KUTUCUK ÇİZİMİ
def harf_durumlarini_hesapla(tahmin, hedef):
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
    return renkler

def tahmin_kutulari_ciz(tahmin, hedef):
    uzunluk = len(hedef)
    renkler = harf_durumlarini_hesapla(tahmin, hedef)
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

# Lingo modunda henüz tahmin yapılmadıysa ilk harfi açık gösteren başlangıç satırı çiz
if lingo_aktif and len(st.session_state.tahminler) == 0 and not st.session_state.oyun_bitti:
    uzunluk = st.session_state.harf_sayisi
    kutu_boyut = "44px" if uzunluk <= 7 else ("36px" if uzunluk <= 8 else "31px")
    font_boyut = "20px" if uzunluk <= 7 else ("17px" if uzunluk <= 8 else "15px")
    html = '<div style="display: flex; gap: 5px; margin-bottom: 7px; justify-content: center;">'
    for i in range(uzunluk):
        if i == 0:
            html += f'<div style="width:{kutu_boyut};height:{kutu_boyut};background-color:#6aaa64;color:white;font-size:{font_boyut};font-weight:bold;display:flex;align-items:center;justify-content:center;border-radius:6px;">{st.session_state.hedef_kelime[0]}</div>'
        else:
            html += f'<div style="width:{kutu_boyut};height:{kutu_boyut};border:2px dashed #999;font-size:{font_boyut};display:flex;align-items:center;justify-content:center;border-radius:6px;">•</div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)

# Geçmiş tahminleri ekrana çiz
for t in st.session_state.tahminler:
    tahmin_kutulari_ciz(t, st.session_state.hedef_kelime)

# 8. TAHMİN GİRİŞ ALANI VE KURALLAR
if not st.session_state.oyun_bitti:
    with st.form(key="tahmin_formu", clear_on_submit=True):
        placeholder_metin = f"Baş harf: {st.session_state.hedef_kelime[0]}..." if lingo_aktif else ""
        girilen = st.text_input(
            f"{st.session_state.harf_sayisi} harfli tahmininiz (Kalan hak: {6 - len(st.session_state.tahminler)}):", 
            max_chars=st.session_state.harf_sayisi,
            placeholder=placeholder_metin
        )
        gonder = st.form_submit_button("Tahmin Et")

        if gonder:
            tahmin = tr_upper(girilen.strip())
            gecen_sure = time.time() - st.session_state.tur_baslangic

            # Lingo 10 saniye kontrolü
            if lingo_aktif and gecen_sure > 10:
                st.session_state.oyun_bitti = True
                st.session_state.kaybetme_nedeni = "⏰ 10 saniyelik tahmin süreniz doldu!"
                st.rerun()
            elif len(tahmin) != st.session_state.harf_sayisi:
                st.warning(f"⚠️ Lütfen tam olarak {st.session_state.harf_sayisi} harfli bir kelime girin.")
            elif not tahmin.isalpha():
                st.warning("⚠️ Lütfen sadece harf kullanın.")
            elif tahmin in st.session_state.tahminler:
                st.info("ℹ️ Bu kelimeyi zaten denediniz, farklı bir kelime yazın.")
            elif len(SOZLUK) > 1000 and tahmin not in SOZLUK:
                st.error(f"❌ **'{tahmin}'** sözlükte bulunamadı! Lütfen geçerli bir Türkçe kelime girin.")
            else:
                # Lingo baş harf kuralı kontrolü (Yanlış baş harfle başlarsa oyun biter)
                if lingo_aktif and tahmin[0] != st.session_state.hedef_kelime[0]:
                    st.session_state.tahminler.append(tahmin)
                    st.session_state.oyun_bitti = True
                    st.session_state.kaybetme_nedeni = f"⚠️ Lingo kuralı: Kelime '{st.session_state.hedef_kelime[0]}' harfi ile başlamalıydı!"
                    st.rerun()

                st.session_state.tahminler.append(tahmin)
                st.session_state.tur_baslangic = time.time()  # Sonraki tahmin için 10 saniyeyi sıfırla

                if tahmin == st.session_state.hedef_kelime:
                    st.session_state.oyun_bitti = True
                elif len(st.session_state.tahminler) >= 6:
                    st.session_state.oyun_bitti = True
                st.rerun()

# 9. OYUN SONU EKRANI
if st.session_state.oyun_bitti:
    if len(st.session_state.tahminler) > 0 and st.session_state.tahminler[-1] == st.session_state.hedef_kelime:
        st.success(f"🎉 Harika! {len(st.session_state.tahminler)} denemede bildiniz Rukiye Hanım: **{st.session_state.hedef_kelime}**")
        st.balloons()
    else:
        if st.session_state.kaybetme_nedeni:
            st.warning(st.session_state.kaybetme_nedeni)
        st.error(f"Çok güzel tahminlerdi lütfen tekrar oynayın Rukiye Hanım 💐 (Doğru kelime: **{st.session_state.hedef_kelime}**)")
        
    if st.button("Yeni Kelime ile Oyna"):
        oyunu_sifirla(st.session_state.harf_sayisi)
        st.rerun()

# 10. RENKLİ SANAL TÜRKÇE KLAVYE
st.markdown("---")
klavye_harf_durumu = {}
# Öncelik sırası: Yeşil (3) > Sarı (2) > Gri (1)
for t in st.session_state.tahminler:
    renkler = harf_durumlarini_hesapla(t, st.session_state.hedef_kelime)
    for harf, renk in zip(t, renkler):
        puan = 3 if renk == "#6aaa64" else (2 if renk == "#c9b458" else 1)
        if puan > klavye_harf_durumu.get(harf, 0):
            klavye_harf_durumu[harf] = puan

klavye_satirlari = [
    ["E", "R", "T", "Y", "U", "I", "O", "P", "Ğ", "Ü"],
    ["A", "S", "D", "F", "G", "H", "J", "K", "L", "Ş", "İ"],
    ["Z", "C", "V", "B", "N", "M", "Ö", "Ç"]
]

klavye_html = '<div style="margin-top: 10px;">'
for satir in klavye_satirlari:
    klavye_html += '<div style="display: flex; justify-content: center; gap: 4px; margin-bottom: 5px;">'
    for harf in satir:
        durum = klavye_harf_durumu.get(harf, 0)
        if durum == 3:
            # Yeşil (Doğru yer)
            stil = "background-color: #6aaa64; color: white; border: 1px solid #6aaa64;"
        elif durum == 2:
            # Sarı (Yanlış yer)
            stil = "background-color: #c9b458; color: white; border: 1px solid #c9b458;"
        elif durum == 1:
            # Gri (Kelimede yok)
            stil = "background-color: #565758; color: #d7dadc; border: 1px solid #565758;"
        else:
            # Henüz kullanılmamış (Temaya uyumlu şeffaf/nötr)
            stil = "background-color: transparent; color: inherit; border: 1px solid rgba(128, 128, 128, 0.45);"
            
        klavye_html += f'''
        <div style="
            min-width: 28px; height: 38px; padding: 0 4px;
            {stil}
            font-size: 14px; font-weight: bold;
            display: flex; align-items: center; justify-content: center;
            border-radius: 5px; user-select: none;">
            {harf}
        </div>'''
    klavye_html += '</div>'
klavye_html += '</div>'
st.markdown(klavye_html, unsafe_allow_html=True)
