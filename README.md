# Amazon En Çok Satan Kitaplar Analizi (2009–2019)

Bu proje, Amazon'da **2009–2019** yılları arasında her yıl en çok satan 50 kitabın
(toplam 550 liste girişi, 351 tekil kitap) Python ve pandas ile analiz edilmesini içerir.

> **Notlar:**
> - Veri seti **2009–2019** dönemini kapsar; güncel kitap pazarı trendlerini yansıtmaz.
> - Aynı kitap birden fazla yıl listede yer alabildiği için (96 kitap birden fazla yıl listeye girmiştir) analizlerde **toplam liste girişi** ve **tekil kitap** ayrımı gözetilmiştir.

## Tek Komutla Çalıştırma

```bash
pip install -r requirements.txt
python main.py
```

Mini dashboard için:
```bash
streamlit run app.py
```

**Canlı Dashboard:** *(Streamlit Cloud'da yayınladıktan sonra linkini buraya yapıştır)*

---

## Grafikler ve Bulgular

### 1. Yıllara Göre Ortalama Fiyat
![Yıllara Göre Ortalama Fiyat](outputs/charts/avg_price_by_year.png)
**Bulgu:** 2009'da $15.40 olan ortalama kitap fiyatı 2019'da $10.08'e gerileyerek 11 yılda yaklaşık %35 düşüş göstermiştir.

### 2. Türe Göre Puan Dağılımı
![Türe Göre Puan Dağılımı](outputs/charts/rating_distribution_by_genre.png)
**Bulgu:** Fiction kitapların ortalama ve medyan puanı Non Fiction'dan hafifçe yüksek olsa da (4.65 vs. 4.60), puan yayılımı daha geniştir ve 3.3'e kadar düşen uç değerler içerir.

### 3. Listeye En Çok Giren 10 Yazar
![Listeye En Çok Giren 10 Yazar](outputs/charts/top_10_authors.png)
**Bulgu:** Jeff Kinney 12 farklı kitapla listeye 12 kez girerken, American Psychological Association (10 giriş) ve Gallup (9 giriş) sıralamaya tek bir kitabın yıllar boyu tekrar etmesiyle girmiştir.

---

## Derinlemesine Sorular ve Sayısal Cevaplar

1. **Yorum sayısı ile puan arasında ilişki var mı?**
   Tüm girişlerde (`n=550`) Pearson `r = -0.002` / Spearman `rho = 0.200`, tekil kitaplarda (`n=351`) Pearson `r = -0.056` / Spearman `rho = 0.107` bulunmuştur. Yorum sayısı ile puan arasında doğrusal bir ilişki yoktur; çok yorum almak daha yüksek puanı garanti etmemektedir.

2. **Pahalı kitaplar daha mı az puan alıyor?**
   Tüm girişlerde (`n=550`) zayıf negatif ilişki görünse de (`r = -0.133`, `rho = -0.231`), tekrar eden yıllar çıkarıldığında (`n=351`) ilişki neredeyse sıfırlanır (`r = -0.026`, `rho = -0.089`). Tekil kitaplarda fiyat segmentine göre ortalama puanlar `$0` için **4.75**, `$1–$10` için **4.63**, `$11–$20` için **4.56** ve `$21+` için **4.66**'dır; dolayısıyla pahalı kitaplar daha düşük puan almamaktadır.