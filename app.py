import random
import streamlit as st

# 1. SAYFA AYARLARI VE TASARIM
st.set_page_config(page_title="Kelimebaz - Özel Wordle", page_icon="🧩")

# Türkçe karakter uyumlu büyütme fonksiyonu
def tr_upper(text):
    return text.replace("i", "İ").replace("ı", "I").upper()

# 2. NİTELİKLİ KELİME HAVUZU (Burayı istediğin kadar çoğaltabilirsin)
KELIME_HAVUZU = {
    5: ["GİZEM", "EFSUN", "KADİM", "TEBİR", "VAKAR", "HÜLYA", "SEZGİ", "İDRAK"],
    6: ["KAFİYE", "MÜŞFİK", "MAHZUN", "TEŞRİF", "DİRAYET", "SÜKUN", "GURBET"],
    7: ["MÜTEVAZI", "İSTİKBAL", "MÜstesna".upper(), "TEDARİK", "MÜŞTEREK", "ZİYAFET"],
    8: ["KUMARBAZ", "KADİRŞİNAS", "SERGÜZEŞT", "MÜTEŞEBBİS", "MÜSTESNA", "TEVEKKÜL"]
}

# Yanlışlıkla farklı uzunlukta kelime yazılırsa otomatik filtrele
for harf_sayisi in KELIME_HAVUZU:
    KELIME_HAVUZU[harf_sayisi] = [tr_upper(k) for k in KELIME_HAVUZU[harf_sayisi] if len(k) == harf_sayisi]

# 3. OYUN DURUMUNU HAFIZADA TUTMA (Session State)
if "harf_sayisi" not in st.session_state:
    st.session_state.harf_sayisi = 5
if "hedef_kelime" not in st.session_state:
    st.session_state.hedef_kelime = random.choice(KELIME_HAVUZU[5])
if "tahminler" not in st.session_state:
    st.session_state.tahminler = []
if "oyun_bitti" not in st.session_state:
    st.session_state.oyun_bitti = False

def oyunu_sifirla(yeni_uzunluk):
    st.session_state.harf_sayisi = yeni_uzunluk
    st.session_state.hedef_kelime = random.choice(KELIME_HAVUZU[yeni_uzunluk])
    st.session_state.tahminler = []
    st.session_state.oyun_bitti = False

# 4. ARAYÜZ BAŞLIĞI VE HARF SEÇİMİ
st.title("🎄 Özel Türkçe Wordle")
st.write("Anneye özel seçilmiş, nitelikli kelimelerden oluşan kelime oyunu.")

secilen_uzunluk = st.radio(
    "Kaç harfli kelime oynamak istersin?",
    options=[5, 6, 7, 8],
    horizontal=True,
    index=[5, 6, 7, 8].index(st.session_state.harf_sayisi)
)

# Kullanıcı harf sayısını değiştirirse oyunu yenile
if secilen_uzunluk != st.session_state.harf_sayisi:
    oyunu_sifirla(secilen_uzunluk)
    st.rerun()

# 5. RENKLENDİRME MANTIĞI (HTML Kutucukları ile Şık Görünüm)
def tahmin_kutulari_ciz(tahmin, hedef):
    uzunluk = len(hedef)
    renkler = ["#787c7e"] * uzunluk  # Varsayılan Gri
    hedef_harfler = list(hedef)
    
    # Önce tam eşleşenleri (Yeşil) bul
    for i in range(uzunluk):
        if tahmin[i] == hedef[i]:
            renkler[i] = "#6aaa64"  # Yeşil
            hedef_harfler[i] = None
            
    # Sonra yeri yanlış olanları (Sarı) bul
    for i in range(uzunluk):
        if renkler[i] != "#6aaa64" and tahmin[i] in hedef_harfler:
            renkler[i] = "#c9b458"  # Sarı
            hedef_harfler[hedef_harfler.index(tahmin[i])] = None

    # Kutucukları yan yana HTML olarak oluştur
    html = '<div style="display: flex; gap: 6px; margin-bottom: 8px;">'
    for harf, renk in zip(tahmin, renkler):
        html += f'''
        <div style="
            width: 45px; height: 45px; 
            background-color: {renk}; color: white; 
            font-size: 22px; font-weight: bold; 
            display: flex; align-items: center; justify-content: center; 
            border-radius: 6px;">
            {harf}
        </div>'''
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)

# Geçmiş tahminleri ekrana çiz
for t in st.session_state.tahminler:
    tahmin_kutulari_ciz(t, st.session_state.hedef_kelime)

# 6. TAHMİN GİRİŞ ALANI
if not st.session_state.oyun_bitti:
    with st.form(key="tahmin_formu", clear_on_submit=True):
        girilen = st.text_input(
            f"{st.session_state.harf_sayisi} harfli tahminini yaz:", 
            max_chars=st.session_state.harf_sayisi
        )
        gonder = st.form_submit_button("Tahmin Et")

        if gonder:
            tahmin = tr_upper(girilen.strip())
            if len(tahmin) != st.session_state.harf_sayisi:
                st.warning(f"Lütfen tam olarak {st.session_state.harf_sayisi} harfli bir kelime gir.")
            else:
                st.session_state.tahminler.append(tahmin)
                if tahmin == st.session_state.hedef_kelime:
                    st.session_state.oyun_bitti = True
                elif len(st.session_state.tahminler) >= 6:
                    st.session_state.oyun_bitti = True
                st.rerun()

# 7. OYUN SONU MESAJI VE YENİ OYUN BUTONU
if st.session_state.oyun_bitti:
    if st.session_state.tahminler[-1] == st.session_state.hedef_kelime:
        st.success(f"🎉 Harika! {len(st.session_state.tahminler)} denemede bildin: **{st.session_state.hedef_kelime}**")
        st.balloons()
    else:
        st.error(f"Hakkın doldu! Doğru kelime: **{st.session_state.hedef_kelime}**")
        
    if st.button("Yeni Kelime ile Oyna"):
        oyunu_sifirla(st.session_state.harf_sayisi)
        st.rerun()