---
name: burs-takvim
description: Burs son başvuru tarihini, istenen belgeleri ve eksikleri takip etmek gerektiğinde kullan (kontrol listesi, geri sayım, eksik belge listesi).
---

# Burs takvimi

1. **Oku.** `basvuru/README.md` tablosundan "Son başvuru tarihi" ve "İstenen belgeler" alanlarını al. İkisi de "(doldurulacak)" ise dur: kullanıcıdan resmî duyuru metnini/bağlantısını iste. Tarihi tahmin etme.
2. **Geri sayım.** Bugünün tarihini `date +%F` ile al; kalan gün sayısını hesapla (`date -j -f %F` ile macOS'ta). Şunu yaz: "Son tarihe X gün kaldı."
3. **Kontrol listesi.** İstenen belgeleri tek tek maddele (örn. başvuru formu, proje metni, transkript, referans mektubu). Her madde için durum: Hazır / Taslak / Eksik. Listeyi `basvuru/notlar/belge-kontrol.md`'ye yaz.
4. **Eksikler.** Eksik belgeleri, kimden/nereden alınacağını ve tahmini süresini listele. Süresi uzun olanları (resmî belge, referans mektubu) öne al.
5. **Ara tarihler.** Son tarihten geriye doğru plan öner: araştırma bitişi, ilk taslak, doğrulama, kullanıcının son okuması, gönderim (en az 2-3 gün tampon).
6. **Güvenlik.** Kimlik no, not dökümü gibi kişisel belgelerin içeriğini repoya yazma; sadece "hazır/eksik" durumunu yaz.
7. **Rapor.** Kullanıcıya Türkçe kısa özet: kalan gün, hazır belgeler, eksikler, bu hafta yapılacaklar. Tarih değişirse `basvuru/README.md`'yi kullanıcı onayıyla güncelle ve `basvuru/KARARLAR.md`'ye not düş.
