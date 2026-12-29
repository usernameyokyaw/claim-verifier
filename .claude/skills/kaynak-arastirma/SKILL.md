---
name: kaynak-arastirma
description: Bir araştırma sorusunu kaynaklı biçimde araştırmak gerektiğinde kullan (literatür, veri, kurum raporu taraması; basvuru/notlar/ ve basvuru/kaynaklar/KAYNAKCA.md'ye yazma).
---

# Kaynak araştırma

1. **Soruyu böl.** `basvuru/README.md` ve `basvuru/KARARLAR.md`'yi oku. Araştırma sorusunu 3-6 alt soruya ayır; alt soruları `basvuru/notlar/<konu>.md` başına yaz.
2. **Ara.** `WebSearch` ile geniş başla, sonra akademik kaynaklara in:
   - arXiv (arxiv.org; bu reponun kendi doğrulayıcısı `src/claim_verifier/verify.py` ile alıntılanan cümlelerin arXiv özetinde gerçekten geçtiği kontrol edilebilir)
   - Google Scholar, DergiPark, YÖK Ulusal Tez Merkezi, Semantic Scholar, OpenAlex
   - Resmî kurum siteleri (TÜİK, ilgili bakanlık, uluslararası kuruluş raporları)
   - Geniş konuda `anthropic-skills:deep-research` ve paralel alt ajanlar kullan.
3. **Kaliteyi puanla (0-3).** Her kaynağa not ver:
   - 3: hakemli makale, resmî veri, birincil kaynak
   - 2: kurum raporu, tez, kitap
   - 1: haber, blog (sadece destekleyici, işaretle)
   - 0: kaynağı belirsiz; kullanma
4. **Notu yaz.** `basvuru/notlar/` altına her bulgu için: iddia, kaynak (yazar, yıl, URL/DOI), erişim tarihi, kalite puanı, kısa alıntı veya özet. Emin olmadığını "(teyit edilmeli)" ile işaretle.
5. **Kaynakçaya ekle.** `basvuru/kaynaklar/KAYNAKCA.md` tablosuna APA 7 biçiminde satır ekle; "Doğrulandı mı" sütunu başta "Hayır".
6. **Çelişkileri işaretle.** Kaynaklar çelişiyorsa notta "ÇELİŞKİ:" başlığıyla iki tarafı ve nedenini yaz; birini sessizce seçme.
7. **Bitir.** Bulunamayan şeyi "bulunamadı" diye yaz, uydurma. Sonuçta kısa özet ve kalan boşlukları kullanıcıya Türkçe bildir. Yeni kaynakları `kaynak-dogrulama` ile kontrol ettir.
