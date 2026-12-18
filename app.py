from pathlib import Path                     # Veri dosyasının yolunu tanımlamak için Path alıyoruz
import matplotlib.pyplot as plt              # Dashboard içinde grafik çizmek için Matplotlib alıyoruz
import pandas as pd                          # Veri işleme için pandas alıyoruz
import streamlit as st                       # Web arayüzünü oluşturmak için Streamlit alıyoruz

st.set_page_config(page_title="Amazon Bestsellers (2009–2019)", layout="wide")  # Tarayıcı sekmesi başlığını ve geniş sayfa düzenini ayarlıyoruz

@st.cache_data                               # Veriyi her filtre değişiminde tekrar diskten okumamak için önbelleğe alıyoruz
def load_data() -> pd.DataFrame:             # Veriyi okuyup temizleyen fonksiyonu tanımlıyoruz
    df = pd.read_csv(Path("data/bestsellers.csv")).drop_duplicates()            # CSV'yi okuyup birebir tekrarları siliyoruz
    df = df.rename(columns={"Name": "Title", "Year": "Publication Year", "User Rating": "Rating"})  # Sütun adlarını düzenliyoruz
    df["Price"] = df["Price"].astype(float)  # Fiyatı float türüne çeviriyoruz
    return df                                # Temizlenmiş tabloyu geri döndürüyoruz

df = load_data()                             # Önbellekli fonksiyondan veriyi çekiyoruz

st.title("Amazon En Çok Satan Kitaplar Analizi (2009–2019)")  # Sayfanın ana başlığını ekrana basıyoruz
st.caption("Not: Veri seti 2009–2019 dönemini kapsar (güncel trendleri yansıtmaz).")  # Zaman aralığı uyarısını başlığın altına ekliyoruz

# --- SOL MENÜ (FİLTRELER) ---
st.sidebar.header("Filtreler")               # Sol yan panelde filtreler başlığı açıyoruz
year_range = st.sidebar.slider("Yıl Aralığı", 2009, 2019, (2009, 2019))         # Başlangıç ve bitiş yılı seçmek için kaydırıcı ekliyoruz
genres = st.sidebar.multiselect(             # Çoklu tür seçimi kutusu oluşturuyoruz
    "Tür",                                   # Kutunun etiketi
    options=["Fiction", "Non Fiction"],      # Seçilebilecek türler
    default=["Fiction", "Non Fiction"],      # Başlangıçta ikisi de seçili gelsin
)                                            # multiselect çağrısını kapatıyoruz
unique_only = st.sidebar.checkbox("Aynı kitap tekrarlarını birleştir (tekil kitap)", value=False)  # Tekil kitap moduna geçiş kutusu ekliyoruz

# Seçilen filtrelere göre veriyi süzüyoruz
filtered = df[                               # Orijinal tablodan filtreleme başlatıyoruz
    df["Publication Year"].between(year_range[0], year_range[1])                # Seçilen yıl aralığındaki satırları alıyoruz
    & df["Genre"].isin(genres)               # Seçilen türlerdeki satırları alıyoruz
]                                            # Filtrelemeyi kapatıyoruz
if unique_only:                              # Kullanıcı tekil kitap kutusunu işaretlediyse:
    filtered = filtered.sort_values("Publication Year").drop_duplicates(subset=["Title", "Author"], keep="last")  # Aynı kitabın sadece son yılını tutuyoruz

if filtered.empty:                           # Eğer filtre sonucu hiç veri kalmadıysa:
    st.warning("Seçilen filtrelere uygun kayıt bulunamadı.")  # Uyarı gösteriyoruz
    st.stop()                                # Hata almamak için sayfanın kalanını durduruyoruz

# --- KPI ÖZET KARTLARI ---
c1, c2, c3, c4 = st.columns(4)               # Ekranı yan yana 4 eşit sütuna bölüyoruz
c1.metric("Kayıt Sayısı", len(filtered))     # 1. kutuda filtrelenmiş toplam kayıt sayısını gösteriyoruz
c2.metric("Tekil Kitap", filtered["Title"].nunique())         # 2. kutuda benzersiz kitap sayısını gösteriyoruz
c3.metric("Ortalama Puan", f"{filtered['Rating'].mean():.2f}")# 3. kutuda ortalama kullanıcı puanını gösteriyoruz
c4.metric("Ortalama Fiyat", f"${filtered['Price'].mean():.2f}")  # 4. kutuda ortalama fiyatı dolar olarak gösteriyoruz

# --- GRAFİKLER ---
left, right = st.columns(2)                  # İki grafiği yan yana koymak için 2 sütun açıyoruz

with left:                                   # Sol sütunun içine yazıyoruz
    st.subheader("Yıllara Göre Ortalama Fiyat")               # Alt başlık ekliyoruz
    yearly = filtered.groupby("Publication Year")["Price"].mean()               # Yıllık ortalama fiyatı hesaplıyoruz
    fig1, ax1 = plt.subplots(figsize=(6, 3.8))                # Grafik tuvali oluşturuyoruz
    ax1.plot(yearly.index, yearly.values, marker="o", color="#1D4ED8")          # Çizgi grafiğini çiziyoruz
    ax1.set_xlabel("Yıl")                    # X ekseni etiketi
    ax1.set_ylabel("Fiyat (USD)")            # Y ekseni etiketi
    ax1.grid(True, linestyle="--", alpha=0.5)# Hafif ızgara çizgisi
    st.pyplot(fig1)                          # Grafiği Streamlit sayfasına basıyoruz
    plt.close(fig1)                          # Grafiği bellekten kapatıyoruz

with right:                                  # Sağ sütunun içine yazıyoruz
    st.subheader("Listeye En Çok Giren 10 Yazar")             # Alt başlık ekliyoruz
    top_auth = filtered["Author"].value_counts().head(10).iloc[::-1]            # İlk 10 yazarı bulup ters çeviriyoruz
    fig2, ax2 = plt.subplots(figsize=(6, 3.8))                # Grafik tuvali oluşturuyoruz
    ax2.barh(top_auth.index, top_auth.values, color="#2563EB")# Yatay çubuk grafiği çiziyoruz
    ax2.set_xlabel("Kayıt Sayısı")           # X ekseni etiketi
    ax2.grid(True, axis="x", linestyle="--", alpha=0.5)       # Dikey kılavuz çizgisi
    st.pyplot(fig2)                          # Grafiği ekrana basıyoruz
    plt.close(fig2)                          # Grafiği bellekten kapatıyoruz

st.subheader("Filtrelenmiş Veri Tablosu")    # Alt kısma veri tablosu başlığı ekliyoruz
st.dataframe(filtered, use_container_width=True)              # Aranabilir ve sıralanabilir etkileşimli tabloyu gösteriyoruz