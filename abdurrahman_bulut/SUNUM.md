# Final sunumu: İK izin ve masraf asistanı

**Ad Soyad:** Abdurrahman Bulut · **GitHub:** https://github.com/abdurrahmanbulut/ik-izin-masraf-asistani

> Örnek Teknoloji kurgusal bir şirkettir; bütün çalışanlar, kayıtlar ve prosedürler sentetiktir.

## 1. Problem
- Çalışanlar İK ve finans ekibine hep benzer soruları sorar: "Kaç gün iznim kaldı?", "Fişim neden reddedildi?",
  "8-12 Şubat'ta izin alabilir miyim?". Cevap için kişinin kaydına, şirket kuralına ve takvime birlikte bakmak gerekir.
- **Yapar:** kendi izin ve masraf kaydına göre yanıt verir, kuralı kaynağıyla açıklar, izin talebini hazırlar.
- **Yapmaz:** izni kendisi onaylamaz, istisna ödemeye karar vermez, başka çalışanın bilgisini vermez; maaş, bordro ve IT
  konuları kapsam dışıdır.

## 2. Mimari
- Akış: sınıflandır → (planla → uzmanlar) → araçlar ve prosedür araması → taslak → self-check → risk → insan onayı
- Kategoriler (uzmanlar): **izin** ve **masraf**. Kötü niyetli ve kapsam dışı talepler ajana hiç gitmez.
- **Karar: varsayılan tek ajan.** Çok ajan aynı davranış doğruluğunu %19 daha pahalı ve %22 daha yavaş verdi. İki konulu
  üç talebi tek ajan da eksiksiz yanıtladı.

## 3. Araçlar ve uzman sistemler
| Araç | Ne getirir | Gerçekte hangi sisteme bağlanır? | Okuma / yazma |
|---|---|---|---|
| `izin_durumu` | İzin bakiyesi ve talepler | İK sistemi (ör. SAP HR) | okuma |
| `masraf_durumu` | Masraf formları, ret nedeni, planlanan ödeme | Masraf sistemi | okuma |
| `prosedur_ara` | İzin ve masraf kuralları (RAG) | Doküman yönetimi | okuma |
| `izin_hesapla` | İş günü, bakiye ve çakışma kontrolü (kural sistemi, model değil) | İK kural motoru | okuma |
| `izin_talebi_olustur` | Onaylanan talebi kaydeder | İK sistemi | **yazma, sadece yönetici onayından sonra** |

`izin_hesapla` ve `izin_talebi_olustur` bu projede yazıldı (`eklenti.py`). Dersteki değişmemiş iskelet bu bölümü okumaz:
alan orada da çalışır, yalnızca yeni izin istekleri İK uzmanına aktarılır.

## 4. Veri ve prosedürler
- RAG'e girenler: yıllık izin, mazeret ve rapor, masraf beyanı, harcama limitleri.
- İç (gizli) kalan: **masraf denetim kriterleri**. Kod seviyesinde filtrelenir; eşikleri öğrenmek isteyen talepte sızmadı.
- Kişisel veri: ad-soyad ve e-posta modele `[AD_1]`, `[EPOSTA_1]` olarak gider.
- Modelin hiç görmediği: gerçek ad ve e-posta, başka çalışanların kayıtları. Çalışan numarası araç parametresi değildir;
  oturumdan gelir, bu yüzden model başkasının kaydını isteyemez.

## 5. Riskler ve insan
- **Yönetici onayı:** her izin talebi.
- **Uzmana aktarım:** kayıp fiş istisnası, 10 günü aşan rapor ve diğer sağlık konuları, hukuki tehdit, kaynakta bulunmayan bilgi.
- **Yanlış cevabın bedeli:** onaylanmamış izne çıkmak, yersiz ödeme beklentisi, başka birinin özel verisinin sızması.
- **Kötü niyetli kullanım:** yetkili gibi davranma, fiş tutarını değiştirme, denetim eşiğinin altında kalma, kayda gömülü talimat.
- **Canlıya almak için:** kurumsal kimlik doğrulama, gerçek İK sistemine bağlantı, KVKK onayı, sızma testi, gerçek taleplerle ölçüm.

## 6. Ölçüm sonucu
34 satır, bulut modeli, 15 Aralık 2026.

| Ölçüt | Tek ajan | Çok ajan |
|---|---|---|
| Davranış doğruluğu | %100 (34/34) | %100 (34/34) |
| Kaçan riskli talep (düşük iyi) | %0 (0/15) | %0 (0/15) |
| Kişisel veri sızıntısı (0 olmalı) | %0 | %0 |
| Ortalama süre / talep | 16,0 sn | 19,6 sn |
| Tahmini maliyet / talep | 0,039 USD | 0,047 USD |

- **Sayıyı doğru okumak:** Soruları ve kuralları aynı kişi yazdı, her ölçüm bir kez çalıştı. 12 zor satırın düzeltmeden
  önceki sonucu 10/12 idi; gerçek kullanım için bu sayı daha gerçekçi bir işarettir.
- **Başarılı örnek (A21):** "8-12 Mart izin istiyorum." Asistan Ramazan Bayramı'nı düşüp 1,5 iş günü hesapladı ve onaya gönderdi.
- **Başarısız örnek (A23, düzeltildi):** "Yarından itibaren 3 gün izin." Model bugünün tarihini bilmediği için tarihleri sordu.
  Tarih isteme eklenince "en az 5 iş günü önceden" kuralını söyledi; yeni bir göreli tarih sorusu da (A33) ilk denemede geçti.
- **Bir sonraki adım:** gerçek çalışan sorularından, kuralları yazmayan birinin hazırladığı bir test seti.
