import simpy
import random
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import streamlit as st
import time
import io
import textwrap

# ==========================================
# 1. TÜRKÇE VE GÖRSEL AYARLAR
# ==========================================
st.set_page_config(page_title="PULSE-NET CHRONOS 81", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #f1f5f9; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
    [data-testid="stMetricValue"] { font-size: 28px !important; font-weight: 800 !important; color: #0f172a !important; }
    .floorplan { display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; background: white; padding: 20px; border-radius: 15px; border: 1px solid #e2e8f0; margin-top:20px; }
    .r-card { background: #f8fafc; border-radius: 10px; padding: 15px; border: 1px solid #e2e8f0; border-top: 5px solid #64748b; height: 220px; display: flex; flex-direction: column; }
    .r-title { font-weight: 800; font-size: 13px; color: #1e293b; margin-bottom: 10px; border-bottom: 1px solid #e2e8f0; padding-bottom: 5px; }
    .r-content { flex-grow: 1; overflow-y: auto; }
    .r-content::-webkit-scrollbar { width: 4px; } .r-content::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 4px; }
    .hasta-badge { display: inline-block; padding: 4px 8px; margin: 2px; border-radius: 6px; font-weight: 700; font-size: 10px; }
    .hasta-k { background: #fee2e2; color: #991b1b; border: 1px solid #fecaca; } 
    .hasta-t { background: #ffedd5; color: #9a3412; border: 1px solid #fed7aa; } 
    .hasta-m { background: #dbeafe; color: #1e40af; border: 1px solid #bfdbfe; } 
    .hasta-eksitus { background: #1e293b; color: white; border: 1px solid #0f172a; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. 81 İL TÜRKİYE VERİTABANI
# ==========================================
TURKIYE_81_IL = {
    "Adana": {"nufus": 2270298, "yogunluk": "Çok Yüksek", "karakter": "Bölgesel sıcaklık kaynaklı akut vakalar."},
    "Adıyaman": {"nufus": 632148, "yogunluk": "Orta", "karakter": "Yerel devlet hastanesi rutini."},
    "Afyonkarahisar": {"nufus": 751330, "yogunluk": "Orta", "karakter": "Kavşak noktası, yüksek trafik kazası riski."},
    "Ağrı": {"nufus": 509339, "yogunluk": "Düşük", "karakter": "Zorlu iklim, bölgesel sevk ihtiyacı."},
    "Aksaray": {"nufus": 439711, "yogunluk": "Orta", "karakter": "Transit yol üstü trafik travmaları."},
    "Amasya": {"nufus": 339230, "yogunluk": "Orta", "karakter": "Orta Karadeniz yerel dinamikleri."},
    "Ankara": {"nufus": 5910320, "yogunluk": "Çok Yüksek", "karakter": "Kamu nüfusu, yüksek kapasiteli sevk merkezi."},
    "Antalya": {"nufus": 2777677, "yogunluk": "Çok Yüksek", "karakter": "Turizm sezonunda kapasite aşımı."},
    "Ardahan": {"nufus": 90392, "yogunluk": "Düşük", "karakter": "Çok düşük nüfus, temel sağlık ihtiyacı."},
    "Artvin": {"nufus": 167531, "yogunluk": "Düşük", "karakter": "Sınır kapısı ve sarp arazi."},
    "Aydın": {"nufus": 1172107, "yogunluk": "Yüksek", "karakter": "Yaşlı nüfus ve yaz turizmi baskısı."},
    "Balıkesir": {"nufus": 1284517, "yogunluk": "Yüksek", "karakter": "Yaşlı nüfus ve yazlıkçı yoğunluğu."},
    "Bartın": {"nufus": 206663, "yogunluk": "Düşük", "karakter": "Batı karadeniz yerel akışı."},
    "Batman": {"nufus": 634491, "yogunluk": "Orta", "karakter": "Güneydoğu dinamikleri."},
    "Bayburt": {"nufus": 82836, "yogunluk": "Düşük", "karakter": "Türkiye'nin en düşük nüfuslu ili."},
    "Bilecik": {"nufus": 233368, "yogunluk": "Düşük", "karakter": "Marmara bölgesi sanayi hattı."},
    "Bingöl": {"nufus": 285398, "yogunluk": "Düşük", "karakter": "Doğu Anadolu yerel dinamikleri."},
    "Bitlis": {"nufus": 358337, "yogunluk": "Düşük", "karakter": "Doğu Anadolu yerel hasta havuzu."},
    "Bolu": {"nufus": 326683, "yogunluk": "Orta", "karakter": "Anadolu otoyolu ağır travma geçişi."},
    "Burdur": {"nufus": 278805, "yogunluk": "Düşük", "karakter": "Göller yöresi yerel hasta hacmi."},
    "Bursa": {"nufus": 3263011, "yogunluk": "Çok Yüksek", "karakter": "Sanayi bölgesi, yüksek iş kazası riski."},
    "Çanakkale": {"nufus": 570499, "yogunluk": "Orta", "karakter": "Boğaz trafiği ve yazlık nüfus."},
    "Çankırı": {"nufus": 202949, "yogunluk": "Düşük", "karakter": "Ankara'ya yüksek sevk oranı."},
    "Çorum": {"nufus": 525161, "yogunluk": "Orta", "karakter": "İç Anadolu yerel dinamikleri."},
    "Denizli": {"nufus": 1059332, "yogunluk": "Yüksek", "karakter": "Tekstil sanayisi ve bölgesel merkez."},
    "Diyarbakır": {"nufus": 1818060, "yogunluk": "Çok Yüksek", "karakter": "Bölge hastanesi statüsünde yoğunluk."},
    "Düzce": {"nufus": 416468, "yogunluk": "Orta", "karakter": "Batı Karadeniz bağlantı noktası."},
    "Edirne": {"nufus": 419913, "yogunluk": "Orta", "karakter": "Sınır kapısı ve balkan sağlık turizmi."},
    "Elazığ": {"nufus": 595638, "yogunluk": "Yüksek", "karakter": "Bölgesel araştırma hastanesi merkezi."},
    "Erzincan": {"nufus": 243399, "yogunluk": "Düşük", "karakter": "Kırsal nüfus yerel sağlık talebi."},
    "Erzurum": {"nufus": 749754, "yogunluk": "Yüksek", "karakter": "Doğu Anadolu'nun sevk merkezi. Kış koşulları."},
    "Eskişehir": {"nufus": 925316, "yogunluk": "Yüksek", "karakter": "Öğrenci nüfusu ve merkezi konum."},
    "Gaziantep": {"nufus": 2168028, "yogunluk": "Çok Yüksek", "karakter": "Güneydoğu sevk üssü, travma vakaları."},
    "Giresun": {"nufus": 453912, "yogunluk": "Orta", "karakter": "Sahil şeridi yerel hasta yükü."},
    "Gümüşhane": {"nufus": 148539, "yogunluk": "Düşük", "karakter": "Düşük nüfus, sınırlı uzman kapasitesi."},
    "Hakkâri": {"nufus": 286476, "yogunluk": "Düşük", "karakter": "Sınır ve coğrafi izolasyon."},
    "Hatay": {"nufus": 1748167, "yogunluk": "Yüksek", "karakter": "Sınır bölgesi dinamikleri."},
    "Iğdır": {"nufus": 207842, "yogunluk": "Düşük", "karakter": "Doğu sınır hattı yerel yoğunluğu."},
    "Isparta": {"nufus": 448298, "yogunluk": "Orta", "karakter": "Üniversite hastanesi çekim merkezi."},
    "İstanbul": {"nufus": 15754053, "yogunluk": "Çok Yüksek", "karakter": "Sağlık turizmi, mega yoğunluk."},
    "İzmir": {"nufus": 4504185, "yogunluk": "Çok Yüksek", "karakter": "Ege sevk merkezi. Yaşlı nüfus kardiyoloji talebi."},
    "Kahramanmaraş": {"nufus": 1171609, "yogunluk": "Yüksek", "karakter": "Bölgesel sanayi vakaları."},
    "Karabük": {"nufus": 255242, "yogunluk": "Düşük", "karakter": "Ağır sanayi yaralanma riskleri."},
    "Karaman": {"nufus": 263963, "yogunluk": "Düşük", "karakter": "İç Anadolu yerleşik nüfusu."},
    "Kars": {"nufus": 274829, "yogunluk": "Düşük", "karakter": "Ağır kış şartları ve izole yerleşimler."},
    "Kastamonu": {"nufus": 388990, "yogunluk": "Düşük", "karakter": "Geniş coğrafya, uzun ambulans süreleri."},
    "Kayseri": {"nufus": 1488756, "yogunluk": "Çok Yüksek", "karakter": "İç Anadolu ana sevk merkezi."},
    "Kilis": {"nufus": 157363, "yogunluk": "Düşük", "karakter": "Sınır bölgesi sağlık yükü."},
    "Kırıkkale": {"nufus": 280840, "yogunluk": "Orta", "karakter": "Anadolu kavşağı yoğunluğu."},
    "Kırklareli": {"nufus": 377252, "yogunluk": "Orta", "karakter": "Trakya yerel dinamikleri."},
    "Kırşehir": {"nufus": 247179, "yogunluk": "Düşük", "karakter": "Yerel devlet hastanesi rutini."},
    "Kocaeli": {"nufus": 2153079, "yogunluk": "Çok Yüksek", "karakter": "Ağır sanayi, toksikoloji ve iş kazası."},
    "Konya": {"nufus": 2330024, "yogunluk": "Çok Yüksek", "karakter": "Geniş coğrafya, uzun varış süreleri."},
    "Kütahya": {"nufus": 580701, "yogunluk": "Orta", "karakter": "İç Ege transit yol yoğunluğu."},
    "Malatya": {"nufus": 812274, "yogunluk": "Yüksek", "karakter": "Bölgesel klinik merkez."},
    "Manisa": {"nufus": 1512433, "yogunluk": "Yüksek", "karakter": "Tarım ve sanayi işçi nüfusu."},
    "Mardin": {"nufus": 891077, "yogunluk": "Orta", "karakter": "Sınır ticareti ve demografik yoğunluk."},
    "Mersin": {"nufus": 1942535, "yogunluk": "Çok Yüksek", "karakter": "Liman şehri, yüksek sirkülasyon."},
    "Muğla": {"nufus": 1048185, "yogunluk": "Yüksek", "karakter": "Turizm sezonunda ekstrem dalgalanma."},
    "Muş": {"nufus": 399879, "yogunluk": "Düşük", "karakter": "Kırsal nüfus yerel sağlık talebi."},
    "Nevşehir": {"nufus": 310870, "yogunluk": "Orta", "karakter": "Kapadokya turizm dalgalanmaları."},
    "Niğde": {"nufus": 365346, "yogunluk": "Düşük", "karakter": "İç Anadolu kırsal ağırlıklı."},
    "Ordu": {"nufus": 763190, "yogunluk": "Orta", "karakter": "Karadeniz sahil hattı yoğunluğu."},
    "Osmaniye": {"nufus": 559410, "yogunluk": "Orta", "karakter": "Geçiş güzergahı yoğunluğu."},
    "Rize": {"nufus": 354908, "yogunluk": "Orta", "karakter": "Sarp coğrafya kaynaklı lojistik zorluklar."},
    "Sakarya": {"nufus": 1096338, "yogunluk": "Yüksek", "karakter": "Sanayi ve transit yol travmaları."},
    "Samsun": {"nufus": 1378139, "yogunluk": "Çok Yüksek", "karakter": "Karadeniz bölgesi sağlık üssü."},
    "Siirt": {"nufus": 347412, "yogunluk": "Düşük", "karakter": "Bölgesel kısıtlı kapasite."},
    "Sinop": {"nufus": 221365, "yogunluk": "Düşük", "karakter": "Yaşlı nüfus ağırlıklı geriatrik talep."},
    "Sivas": {"nufus": 650401, "yogunluk": "Yüksek", "karakter": "Geniş yüzölçümü, uzun sevk süreleri."},
    "Şanlıurfa": {"nufus": 2237745, "yogunluk": "Çok Yüksek", "karakter": "Yüksek doğum oranı, pediatri."},
    "Şırnak": {"nufus": 572546, "yogunluk": "Düşük", "karakter": "Sınır hattı yerel yoğunluğu."},
    "Tekirdağ": {"nufus": 1166627, "yogunluk": "Yüksek", "karakter": "Trakya sanayi hattı yoğunluğu."},
    "Tokat": {"nufus": 602048, "yogunluk": "Orta", "karakter": "Orta Karadeniz yerel dinamikleri."},
    "Trabzon": {"nufus": 824342, "yogunluk": "Çok Yüksek", "karakter": "Doğu Karadeniz ana sevk noktası."},
    "Tunceli": {"nufus": 85083, "yogunluk": "Düşük", "karakter": "Seyrek yerleşim."},
    "Uşak": {"nufus": 377086, "yogunluk": "Orta", "karakter": "İç Ege sanayi ve yerel talep."},
    "Van": {"nufus": 1155086, "yogunluk": "Çok Yüksek", "karakter": "Doğu Anadolu sınır hattı sevk merkezi."},
    "Yalova": {"nufus": 304780, "yogunluk": "Orta", "karakter": "Marmara içi yüksek geçiş ve yaşlı nüfus."},
    "Yozgat": {"nufus": 418442, "yogunluk": "Düşük", "karakter": "Kırsal nüfus yerel sağlık talebi."},
    "Zonguldak": {"nufus": 588515, "yogunluk": "Orta", "karakter": "Maden sektörü solunum ve travma vakaları."}
}

TR_ALFABE = {'A':1,'B':2,'C':3,'Ç':4,'D':5,'E':6,'F':7,'G':8,'Ğ':9,'H':10,'I':11,'İ':12,'J':13,'K':14,'L':15,'M':16,'N':17,'O':18,'Ö':19,'P':20,'R':21,'S':22,'Ş':23,'T':24,'U':25,'Ü':26,'V':27,'Y':28,'Z':29}
def tr_siralama(kelime): return [TR_ALFABE.get(harf.upper(), ord(harf)) for harf in kelime]
ILLER_SIRALI = sorted(list(TURKIYE_81_IL.keys()), key=tr_siralama)

# ==========================================
# 3. SİMÜLASYON MOTORU VE TİPOLOJİ
# ==========================================
hastane_odalari_base = {"Triyaj": [], "Yatak Bekleyenler": [], "Uzman Müdahalesi": [], "Pratisyen Polikliniği": [], "Müşahade (Gözetim)": [], "Eksitus (Kayıp)": [], "Taburcu": []}
hastane_odalari = hastane_odalari_base.copy()
hasta_kayitlari = []
finansal_durum = {"Toplam Maliyet": 0, "Malpraktis": 0, "Gelir": 0}
klinik_durum = {"Mortalite": 0, "Toplam Vaka": 0}

kirmizi_vakalar = ["Kalp Krizi", "Ağır Travma", "Solunum Durması", "İnme", "İç Kanama"]
turuncu_vakalar = ["Göğüs Ağrısı", "Açık Kırık", "Bilinç Bulanıklığı", "Yanık"]
mavi_vakalar = ["Rutin Kontrol", "Reçete Yazımı", "Soğuk Algınlığı", "Baş Ağrısı"]

def get_hastane_ayarlari(tip):
    modeller = {
        "Şehir Hastanesi (Mega Kompleks)": {"probs": [0.35, 0.45, 0.20], "maliyet": 2.5, "gelir": 1.5},
        "Üniversite Hastanesi": {"probs": [0.50, 0.35, 0.15], "maliyet": 2.0, "gelir": 1.2},
        "Devlet Hastanesi": {"probs": [0.10, 0.30, 0.60], "maliyet": 1.0, "gelir": 0.6},
        "Özel Hastane (A Sınıfı)": {"probs": [0.05, 0.25, 0.70], "maliyet": 3.0, "gelir": 4.0}
    }
    return modeller.get(tip, modeller["Devlet Hastanesi"])

def simulasyon_adimi(env, uzman, pratisyen, hemsire, yatak, h_ayar, il_verisi, sehir_adi):
    klinik_durum["Toplam Vaka"] += 1
    gelis_zamani = env.now
    
    olasilik = random.random()
    probs = h_ayar["probs"]
    
    if olasilik < probs[0]: aciliyet, renk, vaka = 1, "hasta-k", random.choice(kirmizi_vakalar); v_m, v_g = 8000, 15000
    elif olasilik < (probs[0]+probs[1]): aciliyet, renk, vaka = 2, "hasta-t", random.choice(turuncu_vakalar); v_m, v_g = 3000, 6000
    else: aciliyet, renk, vaka = 3, "hasta-m", random.choice(mavi_vakalar); v_m, v_g = 500, 1500
        
    badge = f"<span class='hasta-badge {renk}'>{'🚨' if aciliyet==1 else '🩺'} {vaka}</span>"
    
    if aciliyet != 1:
        hastane_odalari["Triyaj"].append(badge)
        with hemsire.request() as req: 
            yield req; yield env.timeout(random.uniform(1, 3))
        hastane_odalari["Triyaj"].remove(badge)
    
    hastane_odalari["Yatak Bekleyenler"].append(badge)
    doktor = pratisyen if aciliyet == 3 else uzman

    with doktor.request(priority=aciliyet) as req:
        yield req 
        hastane_odalari["Yatak Bekleyenler"].remove(badge) 
        bekleme = env.now - gelis_zamani
        
        if aciliyet == 1 and bekleme > 15:
            klinik_durum["Mortalite"] += 1
            finansal_durum["Malpraktis"] += 1500000 * h_ayar["maliyet"]
            hastane_odalari["Eksitus (Kayıp)"].append(badge)
        else:
            oda = "Pratisyen Polikliniği" if aciliyet == 3 else "Uzman Müdahalesi"
            hastane_odalari[oda].append(badge)
            yield env.timeout(random.randint(5, 20))
            hastane_odalari[oda].remove(badge)
            
            if aciliyet != 3 and random.random() > 0.3:
                with yatak.request() as req_y:
                    yield req_y; hastane_odalari["Müşahade (Gözetim)"].append(badge)
                    yield env.timeout(random.randint(15, 60))
                    hastane_odalari["Müşahade (Gözetim)"].remove(badge)
            
            hastane_odalari["Taburcu"].append(badge)
            finansal_durum["Toplam Maliyet"] += v_m * h_ayar["maliyet"]
            finansal_durum["Gelir"] += v_g * h_ayar["gelir"]
    
    hasta_kayitlari.append({"Şehir": sehir_adi, "Aciliyet": aciliyet, "Tanı": vaka, "Bekleme(dk)": round(bekleme,1)})

def motor_dongusu(env, uzman, pratisyen, hemsire, yatak, h_ayar, il_verisi, sehir_adi):
    nufus_hizi = (5000000 / il_verisi["nufus"]) 
    while True: 
        env.process(simulasyon_adimi(env, uzman, pratisyen, hemsire, yatak, h_ayar, il_verisi, sehir_adi)) 
        yield env.timeout(random.uniform(nufus_hizi * 0.1, nufus_hizi * 2.0))

# ==========================================
# 4. SIDEBAR VE KONTROL PANELİ
# ==========================================
with st.sidebar:
    st.markdown("<h2 style='color:#0ea5e9; font-weight:900; text-align:center;'>CHRONOS 81</h2>", unsafe_allow_html=True)
    st.markdown("<h4 style='color:#475569; font-size:13px;'>🌍 LOKASYON & KURUM</h4>", unsafe_allow_html=True)
    secilen_il = st.selectbox("İl Seçiniz:", ILLER_SIRALI)
    secilen_hastane = st.selectbox("Hastane Sınıfı:", ["Şehir Hastanesi (Mega Kompleks)", "Üniversite Hastanesi", "Devlet Hastanesi", "Özel Hastane (A Sınıfı)"])
    
    st.markdown("<hr style='margin:10px 0;'><h4 style='color:#475569; font-size:13px;'>🧬 DEV KAPASİTE YÖNETİMİ</h4>", unsafe_allow_html=True)
    hemsire_sayisi = st.slider("Triyaj Hemşiresi", 1, 100, 10)
    uzman_sayisi = st.slider("Uzman Doktor", 1, 150, 15)
    pratisyen_sayisi = st.slider("Pratisyen Hekim", 1, 150, 20)
    yatak_sayisi = st.slider("Gözetim/YBÜ Yatağı", 1, 500, 50)
    
    st.markdown("<hr style='margin:10px 0;'><h4 style='color:#475569; font-size:13px;'>⚙️ OPERASYON</h4>", unsafe_allow_html=True)
    sim_sure = st.slider("Simülasyon Süresi (Dakika)", 100, 1440, 720) 
    
    hiz_etiketi = st.select_slider("Motor Hızı", options=["🐢 Yavaş", "🚶 Normal", "🚀 Turbo"], value="🚀 Turbo")
    hiz_katsayisi = {"🐢 Yavaş": 0.1, "🚶 Normal": 0.05, "🚀 Turbo": 0.001}[hiz_etiketi]
    
    baslat = st.button("SİSTEMİ DEVREYE AL 🚀", use_container_width=True)

st.markdown("<h1 style='text-align:center; font-weight:900; color:#0f172a;'>TÜRKİYE ULUSAL SAĞLIK AĞI SİMÜLASYONU</h1>", unsafe_allow_html=True)
il_data = TURKIYE_81_IL[secilen_il]
st.info(f"**📌 {secilen_il} Seçildi:** Nüfus: {il_data['nufus']:,} | Yoğunluk: {il_data['yogunluk']} | Dinamik: {il_data['karakter']}")

tab1, tab2 = st.tabs(["🗺️ 2D MİMARİ CANLI SİMÜLASYON", "🧠 DAHİ AI STRATEJİ & KREATİF PDF"])

with tab1:
    m1, m2, m3, m4 = st.columns(4)
    c_saat, c_mortalite, c_gelir, c_gider = m1.empty(), m2.empty(), m3.empty(), m4.empty()
    harita_alani = st.empty()

with tab2:
    ai_dashboard = st.empty()

# ==========================================
# 5. ÇALIŞTIRMA DÖNGÜSÜ
# ==========================================
net_finans = 0 
if baslat:
    for k in hastane_odalari_base.keys(): hastane_odalari[k] = []
    hasta_kayitlari.clear()
    klinik_durum = {"Mortalite": 0, "Toplam Vaka": 0}
    finansal_durum = {"Toplam Maliyet": 0, "Malpraktis": 0, "Gelir": 0}

    env = simpy.Environment()
    u_kaynak = simpy.PriorityResource(env, capacity=uzman_sayisi)
    p_kaynak = simpy.PriorityResource(env, capacity=pratisyen_sayisi)
    y_kaynak = simpy.Resource(env, capacity=yatak_sayisi) 
    h_kaynak = simpy.Resource(env, capacity=hemsire_sayisi) 
    
    h_ayar = get_hastane_ayarlari(secilen_hastane)
    env.process(motor_dongusu(env, u_kaynak, p_kaynak, h_kaynak, y_kaynak, h_ayar, il_data, secilen_il))
    
    for t in range(sim_sure):
        env.run(until=t+1)
        if t % 10 == 0 or t == sim_sure - 1: 
            c_saat.metric("Operasyon Saati", f"T + {t} Dk")
            c_mortalite.metric("Mortalite (Can Kaybı)", f"{klinik_durum['Mortalite']} Vaka")
            c_gelir.metric("Toplam Vaka Yükü", f"{klinik_durum['Toplam Vaka']} Hasta")
            net_finans = finansal_durum["Gelir"] - (finansal_durum["Toplam Maliyet"] + finansal_durum["Malpraktis"])
            c_gider.metric("Net Finansal Denge", f"{int(net_finans):,} ₺")

            h_triyaj = "".join(hastane_odalari["Triyaj"])
            h_bekleme = "".join(hastane_odalari["Yatak Bekleyenler"])
            h_uzman = "".join(hastane_odalari["Uzman Müdahalesi"])
            h_pratisyen = "".join(hastane_odalari["Pratisyen Polikliniği"])
            h_musahade = "".join(hastane_odalari["Müşahade (Gözetim)"])
            h_eksitus = "".join(hastane_odalari["Eksitus (Kayıp)"])
            
            html_content = (
                "<div class='floorplan'>"
                f"<div class='r-card' style='border-top-color:#3b82f6;'><div class='r-title'>TRİYAJ ({len(hastane_odalari['Triyaj'])})</div><div class='r-content'>{h_triyaj}</div></div>"
                f"<div class='r-card' style='border-top-color:#f59e0b;'><div class='r-title'>BEKLEME SALONU ({len(hastane_odalari['Yatak Bekleyenler'])})</div><div class='r-content'>{h_bekleme}</div></div>"
                f"<div class='r-card' style='border-top-color:#ef4444;'><div class='r-title'>UZMAN MÜDAHALE ({len(hastane_odalari['Uzman Müdahalesi'])})</div><div class='r-content'>{h_uzman}</div></div>"
                f"<div class='r-card' style='border-top-color:#10b981;'><div class='r-title'>POLİKLİNİK ({len(hastane_odalari['Pratisyen Polikliniği'])})</div><div class='r-content'>{h_pratisyen}</div></div>"
                f"<div class='r-card' style='border-top-color:#8b5cf6;'><div class='r-title'>MÜŞAHADE ({len(hastane_odalari['Müşahade (Gözetim)'])})</div><div class='r-content'>{h_musahade}</div></div>"
                f"<div class='r-card' style='border-top-color:#1e293b;'><div class='r-title'>EKSİTUS/MORG ({klinik_durum['Mortalite']})</div><div class='r-content'>{h_eksitus}</div></div>"
                "</div>"
            )
            harita_alani.markdown(html_content, unsafe_allow_html=True)
            time.sleep(hiz_katsayisi)

    # ==========================================
    # 6. DAHİ AI RAPORU, YARATICI PDF VE GRAFİKLER
    # ==========================================
    if hasta_kayitlari:
        df = pd.DataFrame(hasta_kayitlari)
        olum_orani = klinik_durum["Mortalite"] / max(1, klinik_durum["Toplam Vaka"])
        kayip_katsayisi = (finansal_durum["Malpraktis"] / max(1, finansal_durum["Gelir"])) * 100
        
        # 🧠 DAHİ AI MANTIĞI
        if olum_orani > 0.05:
            m_renk = "#ef4444"
            m_yazi = f"🚨 SİSTEMSEL ÇÖKÜŞ VE KAOS TEORİSİ: {secilen_il} lokasyonunda Kuyruk Teorisi (M/M/c) sınırları aşılmış ve 'Kapasite Erimesi (Capacity Erosion)' başlamıştır. Gelen hasta hızı, doktorların işlem hızından yüksek olduğu için kuyruk sonsuza gitmektedir. ÇÖZÜM: Derhal bölgesel 'Kırmızı Kod' ilan edilmeli, elektif işlemler durdurulmalı ve çevre illerden destek talep edilmelidir."
        elif net_finans < 0 or kayip_katsayisi > 30:
            m_renk = "#f59e0b"
            m_yazi = f"⚠️ FİNANSAL TOKSİSİTE VE PARETO İHLALİ: Sistem tıbbi olarak hayatta kalsa da finansal olarak kanıyor. Elde edilen gelirin %{kayip_katsayisi:.1f}'i malpraktis tazminatlarına gitmektedir. Kaynakların %80'i hastaların %20'sine harcanarak Pareto Optimizasyonu ihlal ediliyor. ÇÖZÜM: 'Fast-Track' poliklinikleri büyütülerek rutin hastaların devir hızı (Turnover) artırılmalıdır."
        else:
            m_renk = "#10b981"
            m_yazi = f"✨ OPERASYONEL MÜKEMMELLİK VE NASH DENGESİ: {secilen_il} modelinde arz-talep eğrisi kusursuz bir 'Nash Dengesi'ne ulaşmıştır. Triyaj hızı ve Uzman absorpsiyon oranı senkronizedir. Sistem, Harvard Business Review 'Yalın Hastane (Lean Hospital)' standartlarında çalışmaktadır."
        
        with ai_dashboard.container():
            st.markdown(f"<div style='background:white; padding:20px; border-radius:12px; border:1px solid #e2e8f0;'><h3 style='margin-top:0; color:#0f172a;'>🤖 {secilen_il} Yönetim Kurulu AI Analizi</h3><div style='background:#f8fafc; padding:15px; border-left:5px solid {m_renk}; font-size:15px; line-height:1.6;'>{m_yazi}</div></div>", unsafe_allow_html=True)
            
            # --- PROFESYONEL GRAFİKLER ---
            st.markdown("<br><h4 style='color:#1e293b;'>📊 İleri Düzey Operasyonel Analitik</h4>", unsafe_allow_html=True)
            col_g1, col_g2 = st.columns([2, 1])
            
            with col_g1:
                fig1, ax1 = plt.subplots(figsize=(8, 3.5))
                fig1.patch.set_facecolor('#f8fafc')
                ax1.set_facecolor('#ffffff')
                ax1.plot(df.index, df["Bekleme(dk)"], color="#0ea5e9", linewidth=2)
                ax1.fill_between(df.index, df["Bekleme(dk)"], color="#0ea5e9", alpha=0.15)
                ax1.set_ylabel("Gecikme (Dakika)", fontweight='bold', color="#475569")
                ax1.set_xlabel("Kronolojik Vaka Akışı", fontweight='bold', color="#475569")
                ax1.grid(True, linestyle='--', alpha=0.5)
                for spine in ax1.spines.values(): spine.set_edgecolor('#cbd5e1')
                st.pyplot(fig1)
                
            with col_g2:
                dagilim = df["Tanı"].value_counts()
                fig2, ax2 = plt.subplots(figsize=(5, 5))
                
                # HATA BURADAYDI: 'transparent' yerine arka plan rengini (#f8fafc) kullanıyoruz
                fig2.patch.set_facecolor('#f8fafc') 
                
                renkler = ["#3b82f6", "#ef4444", "#f59e0b", "#10b981", "#8b5cf6", "#14b8a6", "#f43f5e", "#84cc16", "#a855f7"]
                wedges, texts, autotexts = ax2.pie(dagilim, autopct='%1.1f%%', colors=renkler, startangle=140, pctdistance=0.8, textprops={'fontsize': 9}, wedgeprops=dict(width=0.4, edgecolor='white', linewidth=2))
                ax2.legend(wedges, dagilim.index, title="Hastalık Sınıfları", loc="center left", bbox_to_anchor=(1, 0, 0.5, 1), frameon=False, fontsize=9)
                st.pyplot(fig2)

            # --- YARATICI VE KURUMSAL PDF İHRACI ---
            st.markdown("<hr>", unsafe_allow_html=True)
            st.markdown("<h4 style='color:#1e293b;'>📄 Kurumsal Yönetim Raporu Çıktısı</h4>", unsafe_allow_html=True)
            
            buf = io.BytesIO()
            with PdfPages(buf) as pdf:
                # SAYFA 1: KAPAK VE YÖNETİCİ ÖZETİ
                fig_pdf = plt.figure(figsize=(8.5, 11), facecolor="#f8fafc")
                ax_p = fig_pdf.add_axes([0, 0, 1, 1])
                ax_p.axis('off')
                
                # Üst Banner (Lacivert)
                ax_p.add_patch(plt.Rectangle((0, 0.85), 1, 0.15, color="#0f172a"))
                ax_p.text(0.5, 0.92, "NEXUS-E CHRONOS: EXECUTIVE INTELLIGENCE", color="white", fontsize=20, fontweight='heavy', ha='center', fontfamily='sans-serif')
                ax_p.text(0.5, 0.88, f"T.C. {secilen_il.upper()} IL SAGLIK MUDURLUGU SIMULASYON RAPORU", color="#cbd5e1", fontsize=11, ha='center')
                
                # Metrik Kutuları
                ax_p.add_patch(plt.Rectangle((0.1, 0.65), 0.35, 0.12, color="#ffffff", ec="#e2e8f0", lw=2, transform=ax_p.transAxes, capstyle='round'))
                ax_p.text(0.15, 0.73, "TOPLAM VAKA", fontsize=12, color="#64748b", fontweight='bold')
                ax_p.text(0.15, 0.68, f"{klinik_durum['Toplam Vaka']}", fontsize=24, color="#0f172a", fontweight='bold')

                ax_p.add_patch(plt.Rectangle((0.55, 0.65), 0.35, 0.12, color="#ffffff", ec="#e2e8f0", lw=2))
                ax_p.text(0.60, 0.73, "MORTALITE", fontsize=12, color="#ef4444", fontweight='bold')
                ax_p.text(0.60, 0.68, f"{klinik_durum['Mortalite']}", fontsize=24, color="#ef4444", fontweight='bold')

                ax_p.add_patch(plt.Rectangle((0.1, 0.48), 0.8, 0.12, color="#ffffff", ec="#e2e8f0", lw=2))
                ax_p.text(0.15, 0.56, "NET FINANSAL BILANCO", fontsize=12, color="#64748b", fontweight='bold')
                ax_p.text(0.15, 0.51, f"{int(net_finans):,} TL", fontsize=24, color="#10b981" if net_finans>0 else "#ef4444", fontweight='bold')
                
                # AI Raporu Bölümü
                ax_p.text(0.1, 0.40, "YAPAY ZEKA (AI) STRATEJIK ANALIZ TESPITI:", fontsize=14, color="#0f172a", fontweight='bold')
                
                # Türkçe Karakter Koruması
                safe_text = m_yazi.replace("Ş", "S").replace("ş", "s").replace("Ç", "C").replace("ç", "c").replace("Ğ", "G").replace("ğ", "g").replace("İ", "I").replace("ı", "i").replace("Ö", "O").replace("ö", "o").replace("Ü", "U").replace("ü", "u")
                wrapped_text = textwrap.fill(safe_text, width=75)
                ax_p.text(0.1, 0.35, wrapped_text, fontsize=12, color=m_renk, style='italic', va='top')

                pdf.savefig(fig_pdf)
                plt.close(fig_pdf)

                # SAYFA 2: GRAFİKLER
                fig_pdf2 = plt.figure(figsize=(8.5, 11), facecolor="#ffffff")
                
                # Gecikme Grafiği
                ax1_pdf = fig_pdf2.add_axes([0.1, 0.55, 0.8, 0.35])
                ax1_pdf.plot(df.index, df["Bekleme(dk)"], color="#0ea5e9", linewidth=2.5)
                ax1_pdf.fill_between(df.index, df["Bekleme(dk)"], color="#0ea5e9", alpha=0.15)
                ax1_pdf.set_title("Akut Darbogaz: Kronolojik Bekleme Suresi (dk)", fontweight='bold', fontsize=14)
                ax1_pdf.grid(True, linestyle='--', alpha=0.6)
                
                # Donut Grafiği (PDF İçin)
                ax2_pdf = fig_pdf2.add_axes([0.1, 0.1, 0.4, 0.35])
                wedges_p, texts_p, autotexts_p = ax2_pdf.pie(dagilim, autopct='%1.1f%%', colors=renkler, startangle=140, pctdistance=0.8, wedgeprops=dict(width=0.4, edgecolor='white'))
                ax2_pdf.set_title("Vaka Dagilim Matrisi", fontweight='bold', fontsize=14)
                ax2_pdf.legend(wedges_p, dagilim.index, title="Kategoriler", loc="center left", bbox_to_anchor=(1, 0, 0.5, 1), frameon=False)

                pdf.savefig(fig_pdf2)
                plt.close(fig_pdf2)

            st.download_button(
                label="📄 KURUMSAL PDF RAPORUNU İNDİR",
                data=buf.getvalue(),
                file_name=f"Chronos_Executive_Report_{secilen_il}.pdf",
                mime="application/pdf"
            )