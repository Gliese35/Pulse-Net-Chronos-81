# 🏥 PULSE-NET CHRONOS 81: Ulusal Sağlık Ağı ve Acil Servis Kapasite Simülasyonu

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Framework-red)
![SimPy](https://img.shields.io/badge/SimPy-Simulation-green)
![Data Analysis](https://img.shields.io/badge/Data-Analytics-yellow)

## 📌 Projenin Vizyonu ve Amacı
Modern sağlık yönetiminde krizler anlık gelişir ve yatak kapasiteleri, personel dağılımları saniyeler içinde yetersiz kalabilir. **PULSE-NET CHRONOS 81**, Türkiye'nin 81 ilinin gerçek nüfus ve karakteristik sağlık verilerini kullanarak acil servislerdeki "Darboğaz (Bottleneck)" ve "Kapasite Erimesi" risklerini önceden tespit etmek amacıyla geliştirilmiş veri odaklı bir **Karar Destek Sistemidir (DSS)**.

Bu simülasyon, yöneticilerin personeli körleme değil; Kuyruk Teorisi (M/M/c), Nash Dengesi ve Pareto Optimizasyonu gibi akademik ve matematiksel modellere dayanarak atamasını sağlar.

## 🚀 Proje Nelerin Önüne Geçer?
1. **Önlenebilir Mortalite (Can Kaybı):** Kapasite aşımından kaynaklanan hasta bekleme sürelerini analiz ederek, sistem kilitlenmeden önce "Kırmızı Kod" veya "Fast-Track" poliklinik uyarısı verir.
2. **Finansal Toksisite ve Malpraktis:** Hatalı kaynak tahsisinin hastaneye getireceği tazminat ve operasyonel zarar yükünü eşzamanlı hesaplar.
3. **Asimetrik Yük Dağılımı:** İstanbul gibi mega şehirlerin sağlık turizmi dinamikleriyle, Bayburt gibi düşük nüfuslu illerin yerel dinamiklerini ayırt ederek gereksiz personel israfını (Atıl Kapasite) önler.

## 🧠 Geliştirme Süreci ve Akademik Altyapı
Bu projenin mimarisi, salt yazılım geliştirmenin ötesinde derin bir veri analitiği disiplini gerektirmektedir. Özellikle projenin veri setlerinin işlenmesi, Yapay Zeka (AI) karar destek mekanizmalarının algoritmik kurgusu ve görselleştirme aşamalarında **Veri Analizi Okulu**'nda aldığım eğitimlerin büyük bir katkısı olmuştur. Sağlık kurumları işletmeciliği teorisini, modern veri bilimi pratikleriyle harmanlayan bu sistem, geleceğin hastane yönetimi vizyonunu yansıtmaktadır.

## ⚙️ Temel Özellikler
* **81 İl Dinamik Veritabanı:** Her ilin nüfusuna, trafik yapısına ve sağlık karakteristiğine göre değişen hasta geliş varyansları.
* **Ajan Tabanlı Simülasyon (SimPy):** Triyajdan müşahadeye kadar hastaların kronolojik akışının gerçek zamanlı modellenmesi.
* **AI Destekli Yönetim Raporu:** Simülasyon bitiminde sistemin tıbbi ve finansal karnesini çıkaran akıllı analiz modülü.
* **Kurumsal PDF İhracı:** Yöneticilere sunulmak üzere anlık veri grafiklerini (Donut ve Area Chart) barındıran PDF çıktı sistemi.

## 💻 Kurulum ve Çalıştırma
Projeyi yerel makinenizde çalıştırmak için gerekli kütüphaneleri yükledikten sonra terminale aşağıdaki komutu girmeniz yeterlidir:
```bash
pip install simpy pandas matplotlib streamlit
streamlit run Proje-temlleri.py