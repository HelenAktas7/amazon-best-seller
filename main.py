from pathlib import Path                     # Dosya ve klasör yollarını işletim sisteminden bağımsız yönetmek için Path sınıfını alıyoruz
import matplotlib                            # Grafik çizim kütüphanesinin ana modülünü yüklüyoruz
matplotlib.use("Agg")                        # Ekranda pencere açmadan doğrudan PNG kaydetmek için etkileşimsiz (headless) moda geçiyoruz
import matplotlib.pyplot as plt              # Grafik çizim fonksiyonlarını (plot, boxplot, barh vb.) plt kısaltmasıyla alıyoruz
import pandas as pd                          # Veri okuma, temizleme ve analiz kütüphanesini pd kısaltmasıyla alıyoruz

# --- 1. DOSYA YOLLARI VE KLASÖR HAZIRLIĞI ---
DATA_PATH = Path("data/bestsellers.csv")     # Ham veri setinin bulunduğu yolu sabit olarak tanımlıyoruz
TABLES_DIR = Path("outputs/tables")          # CSV çıktılarının kaydedileceği klasör yolunu tanımlıyoruz
CHARTS_DIR = Path("outputs/charts")          # PNG grafiklerinin kaydedileceği klasör yolunu tanımlıyoruz
TABLES_DIR.mkdir(parents=True, exist_ok=True)  # outputs/tables klasörünü (yoksa üst klasörleriyle birlikte) oluşturuyoruz
CHARTS_DIR.mkdir(parents=True, exist_ok=True)  # outputs/charts klasörünü (yoksa) oluşturuyoruz

# --- 2. VERİ OKUMA VE TEMİZLEME ---
df = pd.read_csv(DATA_PATH)                  # CSV dosyasını pandas DataFrame tablosuna okuyoruz
df = df.drop_duplicates().copy()             # Tüm sütunları birebir aynı olan tekrar satırları temizleyip güvenli kopya alıyoruz
df = df.rename(columns={                     # Sütun adlarını analizde daha kolay kullanmak için yeniden adlandırıyoruz
    "Name": "Title",                         # "Name" sütununu "Title" yapıyoruz
    "Year": "Publication Year",              # "Year" sütununu "Publication Year" yapıyoruz
    "User Rating": "Rating",                 # "User Rating" sütununu "Rating" yapıyoruz
})                                           # rename sözlüğünü kapatıyoruz
df["Price"] = df["Price"].astype(float)      # Fiyat sütununu tam sayıdan ondalıklı sayıya (float) çeviriyoruz

# Aynı kitap birden fazla yıl listede yer alabildiği için tekil kitap tablosu oluşturuyoruz
df_unique = (                                # Tekil kitaplar için yeni bir DataFrame oluşturmaya başlıyoruz
    df.sort_values("Publication Year")       # Önce yıla göre sıralıyoruz ki en güncel kayıt sona gelsin
      .drop_duplicates(                      # Aynı kitabın farklı yıllardaki tekrarlarını kaldırıyoruz
          subset=["Title", "Author"],        # Tekilliği "Kitap Adı + Yazar" ikilisine göre kontrol ediyoruz
          keep="last"                        # Aynı kitaptan birden fazla varsa en son yılki kaydını tutuyoruz
      )                                      # drop_duplicates çağrısını kapatıyoruz
      .copy()                                # Sonucu bağımsız bir kopya olarak alıyoruz
)                                            # df_unique atamasını bitiriyoruz

# Genel özet bilgileri terminale yazdırıyoruz
multi_year_count = int((df.groupby("Title")["Publication Year"].nunique() > 1).sum())  # 1'den fazla yılda listeye giren kitap sayısını buluyoruz
print(f"Toplam liste girişi (2009-2019): {len(df)}")         # Toplam satır sayısını (550) yazdırıyoruz
print(f"Tekil (farklı) kitap sayısı    : {len(df_unique)}")  # Benzersiz kitap sayısını (351) yazdırıyoruz
print(f"Birden fazla yıl giren kitap   : {multi_year_count}")# Birden çok yıl listede kalan kitap sayısını (96) yazdırıyoruz

# --- 3. GRAFİK 1: YILLARA GÖRE ORTALAMA FİYAT ---
yearly_price = df.groupby("Publication Year")["Price"].agg(["mean", "median"])  # Her yılın ortalama ve medyan fiyatını hesaplıyoruz
fig, ax = plt.subplots(figsize=(9, 5))       # 9x5 inç boyutunda yeni bir grafik tuvali (fig) ve eksen (ax) oluşturuyoruz
ax.plot(yearly_price.index, yearly_price["mean"], marker="o", linewidth=2.5, label="Ortalama Fiyat ($)")    # Ortalama fiyatı çizgi + nokta olarak çiziyoruz
ax.plot(yearly_price.index, yearly_price["median"], marker="s", linestyle="--", label="Medyan Fiyat ($)")   # Aykırı değerleri görmek için medyanı kesikli çizgiyle ekliyoruz
for year, val in yearly_price["mean"].items():                # Her yılın ortalama fiyat değerini tek tek dolaşıyoruz
    ax.text(year, val + 0.4, f"${val:.2f}", ha="center", fontsize=8)  # Her noktanın biraz üstüne fiyat etiketini yazdırıyoruz
ax.set_title("Amazon En Çok Satan Kitaplar: Yıllara Göre Ortalama Fiyat (2009–2019)")  # Grafik başlığını (tarih aralığıyla) koyuyoruz
ax.set_xlabel("Yıl")                         # X ekseni adını yazıyoruz
ax.set_ylabel("Fiyat (USD)")                 # Y ekseni adını yazıyoruz
ax.set_xticks(yearly_price.index)            # X ekseninde 2009'dan 2019'a tüm yılların tek tek görünmesini sağlıyoruz
ax.set_ylim(0, yearly_price["mean"].max() + 3)  # Etiketlerin üstten taşmaması için Y eksenine üst boşluk bırakıyoruz
ax.grid(True, linestyle="--", alpha=0.5)     # Değerleri okumayı kolaylaştıran hafif ızgara çizgileri ekliyoruz
ax.legend()                                  # Hangi çizginin ortalama/medyan olduğunu gösteren açıklamayı ekliyoruz
fig.tight_layout()                           # Kenar boşluklarını otomatik ayarlayarak yazıların kesilmesini önlüyoruz
fig.savefig(CHARTS_DIR / "avg_price_by_year.png", dpi=150)    # Grafiği 150 DPI kalitesinde outputs/charts klasörüne kaydediyoruz
plt.close(fig)                               # Belleği temizlemek için grafiği kapatıyoruz

# --- 4. GRAFİK 2: TÜRE GÖRE PUAN DAĞILIMI ---
fiction = df[df["Genre"] == "Fiction"]["Rating"]              # Sadece Fiction türündeki kitapların puanlarını seçiyoruz
non_fiction = df[df["Genre"] == "Non Fiction"]["Rating"]      # Sadece Non Fiction türündeki kitapların puanlarını seçiyoruz
fig, ax = plt.subplots(figsize=(8, 5))       # 8x5 inç boyutunda yeni bir grafik oluşturuyoruz
ax.boxplot([fiction, non_fiction], tick_labels=["Fiction", "Non Fiction"], patch_artist=True)  # İki türün puan dağılımını yan yana kutu grafiğiyle çiziyoruz
ax.set_title("Amazon En Çok Satan Kitaplar: Türe Göre Puan Dağılımı (2009–2019)")  # Grafik başlığını ekliyoruz
ax.set_ylabel("Kullanıcı Puanı (5 üzerinden)")                # Y ekseni adını ekliyoruz
ax.grid(True, axis="y", linestyle="--", alpha=0.5)            # Sadece yatay kılavuz çizgileri ekleyerek puanları okumayı kolaylaştırıyoruz
fig.tight_layout()                           # Kenar boşluklarını düzenliyoruz
fig.savefig(CHARTS_DIR / "rating_distribution_by_genre.png", dpi=150)  # Grafiği PNG olarak kaydediyoruz
plt.close(fig)                               # Grafiği bellekten kapatıyoruz

# --- 5. GRAFİK 3: LİSTEYE EN ÇOK GİREN 10 YAZAR ---
author_stats = (                             # Yazar bazlı özet tablosu hazırlıyoruz
    df.groupby("Author")                     # Veriyi yazara göre grupluyoruz
      .agg(                                  # Her yazar için iki ayrı metrik hesaplıyoruz:
          Appearances=("Title", "count"),    # 1) Toplam kaç kez listeye girdiği (aynı kitap tekrarları dahil)
          Unique_Books=("Title", "nunique")  # 2) Kaç farklı (tekil) kitapla listeye girdiği
      )                                      # agg fonksiyonunu kapatıyoruz
      .sort_values(["Appearances", "Unique_Books"], ascending=False)  # Önce toplam girişe, eşitlikte tekil kitaba göre büyükten küçüğe sıralıyoruz
)                                            # author_stats atamasını bitiriyoruz
top10 = author_stats.head(10).iloc[::-1]     # İlk 10 yazarı alıp yatay grafikte 1. sıra en üstte dursun diye ters çeviriyoruz
fig, ax = plt.subplots(figsize=(10, 5.5))    # Uzun yazar isimleri rahat sığsın diye 10x5.5 inç tuval açıyoruz
ax.barh(top10.index, top10["Appearances"], color="#93C5FD", label="Toplam Liste Girişi")       # Arka bara toplam liste girişini açık mavi çiziyoruz
ax.barh(top10.index, top10["Unique_Books"], color="#1D4ED8", label="Tekil (Farklı) Kitap")     # Üstüne tekil kitap sayısını koyu mavi çiziyoruz
for idx, (_, row) in enumerate(top10.iterrows()):             # Her yazar satırını sırasıyla geziyoruz
    label = f"{int(row['Appearances'])} giriş ({int(row['Unique_Books'])} kitap)"  # Barın yanına yazılacak açıklamayı hazırlıyoruz
    ax.text(row["Appearances"] + 0.15, idx, label, va="center", fontsize=8.5)      # Açıklamayı ilgili barın sağına ortalayarak yazıyoruz
ax.set_xlim(0, top10["Appearances"].max() + 4)                # Sağdaki yazıların çerçeveden taşmaması için X eksenini genişletiyoruz
ax.set_title("Listeye En Çok Giren 10 Yazar: Toplam Giriş vs. Tekil Kitap (2009–2019)")        # Grafik başlığını yazıyoruz
ax.set_xlabel("Sayı")                        # X ekseni adını yazıyoruz
ax.grid(True, axis="x", linestyle="--", alpha=0.5)            # Dikey kılavuz çizgileri ekliyoruz
ax.legend(loc="lower right")                 # Açıklama kutusunu sağ alta yerleştiriyoruz
fig.tight_layout()                           # Uzun yazar adlarının soldan kesilmemesi için düzenleme yapıyoruz
fig.savefig(CHARTS_DIR / "top_10_authors.png", dpi=150)       # 3. grafiği kaydediyoruz
plt.close(fig)                               # Grafiği bellekten kapatıyoruz

# --- 6. DERİNLEMESİNE 2 SORU (SAYISAL CEVAPLAR) ---
print("\n--- Soru 1: Yorum Sayısı ile Puan Arasında İlişki Var mı? ---")         # Başlık yazdırıyoruz
print(f"Tüm girişler (n={len(df)}): Pearson r = {df['Reviews'].corr(df['Rating']):.3f}, "      # Tüm 550 satırda doğrusal korelasyon
      f"Spearman rho = {df['Reviews'].corr(df['Rating'], method='spearman'):.3f}")             # Tüm 550 satırda sıralama korelasyonu
print(f"Tekil kitap (n={len(df_unique)}): Pearson r = {df_unique['Reviews'].corr(df_unique['Rating']):.3f}, "  # 351 tekil kitapta doğrusal korelasyon
      f"Spearman rho = {df_unique['Reviews'].corr(df_unique['Rating'], method='spearman'):.3f}")               # 351 tekil kitapta sıralama korelasyonu

print("\n--- Soru 2: Pahalı Kitaplar Daha mı Az Puan Alıyor? ---")              # Başlık yazdırıyoruz
print(f"Tüm girişler (n={len(df)}): Pearson r = {df['Price'].corr(df['Rating']):.3f}, "        # Tüm 550 satırda fiyat-puan doğrusal korelasyonu
      f"Spearman rho = {df['Price'].corr(df['Rating'], method='spearman'):.3f}")               # Tüm 550 satırda fiyat-puan sıralama korelasyonu
print(f"Tekil kitap (n={len(df_unique)}): Pearson r = {df_unique['Price'].corr(df_unique['Rating']):.3f}, "    # Tekil kitaplarda doğrusal korelasyon
      f"Spearman rho = {df_unique['Price'].corr(df_unique['Rating'], method='spearman'):.3f}")                 # Tekil kitaplarda sıralama korelasyonu

bins = [-1, 0, 10, 20, 200]                  # Fiyatları ayıracağımız aralık sınırlarını belirliyoruz (-1..0 = $0, 1..10, 11..20, 21+)
labels = ["Ücretsiz ($0)", "$1-$10", "$11-$20", "$21+"]       # Her fiyat aralığına okunaklı etiket veriyoruz
df_unique["Price_Tier"] = pd.cut(df_unique["Price"], bins=bins, labels=labels)  # Her tekil kitabı kendi fiyat grubuna atıyoruz
print("\nTekil Kitaplarda Fiyat Segmentine Göre Ortalama Puan:")                # Tablo başlığı yazdırıyoruz
print(df_unique.groupby("Price_Tier", observed=False)["Rating"].agg(["count", "mean", "median"]).round(2))  # Her fiyat grubunun sayısı, ortalaması ve medyanını basıyoruz

# --- 7. CSV ÇIKTILARINI DIŞA AKTARMA ---
author_stats.head(10).to_csv(TABLES_DIR / "top_authors.csv")                    # İlk 10 yazarı (giriş + tekil kitap) CSV'ye aktarıyoruz
df.groupby("Genre")["Rating"].agg(["count", "mean", "median"]).to_csv(TABLES_DIR / "avg_rating_by_genre.csv")  # Tür özetini CSV'ye aktarıyoruz
yearly_price.to_csv(TABLES_DIR / "yearly_price_summary.csv")                    # Yıllık fiyat özetini CSV'ye aktarıyoruz
print("\nTamamlandı! Çıktılar 'outputs/' klasörüne kaydedildi.")                # İşlemin bittiğini kullanıcıya bildiriyoruz