---
name: kaynak-dogrulama
description: Metinde veya basvuru/kaynaklar/KAYNAKCA.md'de atıf yapılan kaynakların gerçekten var olduğunu ve iddiayı desteklediğini kontrol etmek gerektiğinde kullan (hayali kaynak avı, başvuru metni teslim öncesi).
---

# Kaynak doğrulama

1. **Listele.** Taslaktaki veya `basvuru/kaynaklar/KAYNAKCA.md`'deki her atıfı ve onu kullanan iddiayı çıkar.
2. **Varlığı kontrol et** (her kaynak için):
   - URL'yi `WebFetch` ile aç; sayfa gerçekten o kaynak mı?
   - DOI varsa `https://doi.org/<doi>` ile çöz; başlık, yazar, yıl, dergi eşleşiyor mu?
   - DOI/URL yoksa başlığı Google Scholar, DergiPark, YÖK Tez veya OpenAlex'te ara.
3. **İddiayı kontrol et.** Kaynağın ilgili bölümünü bul. Sayı, tarih ve alıntı **birebir** mi? Kaynak iddiayı gerçekten destekliyor mu, yoksa abartıldı/yanlış anlaşıldı mı?
4. **Hayali kaynak avı.** Şu işaretlere bak: açılmayan URL, DOI başka makaleye gidiyor, yazar-dergi uyuşmuyor, aranınca hiç sonuç yok, aşırı "tam uyan" başlık. Şüpheliyi uydurma say ve çıkarılmasını öner.
5. **Tablo üret** (kullanıcıya Türkçe):

   | Kaynak | Var mı | İddiayı destekliyor mu | Alıntı birebir mi | Durum |
   |---|---|---|---|---|
   | ... | Evet/Hayır | Evet/Kısmen/Hayır | Evet/Hayır/Yok | Tamam / Düzelt / Çıkar |

6. **Kaydet.** Doğrulananlarda `basvuru/kaynaklar/KAYNAKCA.md` "Doğrulandı mı" sütununu "Evet (YYYY-AA-GG)" yap. Erişilemeyenleri "Teyit edilmeli" bırak.
7. **Sonuç.** Çıkarılan/düzeltilen kaynakları ve metinde etkilenen cümleleri raporla. Kendi hafızandan "doğrudur" deme; sadece açıp baktığını onayla.
