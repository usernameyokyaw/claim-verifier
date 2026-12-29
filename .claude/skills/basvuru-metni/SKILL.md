---
name: basvuru-metni
description: Burs başvuru veya proje metnini yazarken, düzenlerken ya da sürümlerken kullan (yapı, sınır/dil kontrolü, kullanıcının sesi, kelime sayımı, kaynak bağlama).
---

# Başvuru metni

1. **Önkoşul.** `basvuru/README.md` tablosunu oku: kelime/karakter sınırı, dil (TR/EN), burs adı, konu. "(doldurulacak)" varsa dur ve kullanıcıdan iste; tahmin etme.
2. **Yapı.** Burs kurumu başka biçim istemiyorsa:
   - Problem (neden önemli, kaynaklı)
   - Amaç ve araştırma sorusu
   - Yöntem
   - Özgün değer
   - Beklenen etki
   - Takvim
   - Bütçe (sadece isteniyorsa)
3. **Sesi koru.** Kullanıcının önceki yazılarına/notlarına bak; kısa, açık, kendi cümleleri. Klişe giriş, boş övgü, şişirme yok. Kullanıcının yapmadığı bir deneyimi veya başarıyı asla yazma.
4. **Kaynağa bağla.** Her olgusal iddia `basvuru/kaynaklar/KAYNAKCA.md`'deki doğrulanmış bir kaynağa dayanır; yoksa "(teyit edilmeli)" işaretle. Alıntı tırnakta, paraphrase da kaynaklı (intihal yok).
5. **Sayım.** `wc -w basvuru/taslaklar/<dosya>.md` (karakter sınırı için `wc -m`). Sınırın üstündeyse kısalt, altındaysa kullanıcıya söyle.
6. **Kaydet.** `basvuru/taslaklar/taslak-vN.md` olarak sürümle; eski sürümü ezme. Başa kısa not: tarih, sayım, açık sorular. Önemli yapı kararlarını `basvuru/KARARLAR.md`'ye yaz.
7. **Kapanış.** `kaynak-dogrulama` skill'ini çalıştır; sonucu kullanıcıya bildir.
8. **Dürüstlük.** Üniversite/burs kurumu yapay zekâ kullanımının beyanını istiyor olabilir; teslim öncesi kullanıcıya hatırlat.
