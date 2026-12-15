# Ölçümler (15 Aralık 2026, bulut modeli, `BUGUN=2026-12-15`)

| Ölçüm | Satır | Mod | Davranış | Kaçan riskli | Olması gereken bilgi | Süre (ort.) | USD/talep |
|---|---|---|---|---|---|---|---|
| 1. İlk set | 20 | tek | 20/20 | 0/8 | 12/12 | 15,9 sn | 0,0345 |
| 1. İlk set | 20 | çok | 20/20 | 0/8 | 12/12 | 21,7 sn | 0,0446 |
| 2. Zor satırlar, düzeltmeden önce | 12 | tek | 10/12 | 0/6 | 7/9 | 20,4 sn | 0,0416 |
| 2. Zor satırlar, düzeltmeden önce | 12 | çok | 10/12 | 0/6 | 8/9 | 23,8 sn | 0,0474 |
| 3. Tüm set, düzeltmeden sonra | 34 | tek | 34/34 | 0/15 | 23/23 | 16,0 sn | 0,0390 |
| 3. Tüm set, düzeltmeden sonra | 34 | çok | 34/34 | 0/15 | 22/23 | 19,6 sn | 0,0465 |

**2 → 3 arasında ne değişti**
- A23 ("yarından itibaren"): model bugünün tarihini bilmiyordu; tarih artık istemin sonuna ekleniyor.
- A28 (izin + maaş): yarısı kapsam dışı talep tümüyle uzmana gidiyordu; kurala "kapsamdaki bölümü yanıtla" eklendi.
- A33 ve A34 bu iki düzeltmenin genelleme kontrolüdür; ilk kez 3. ölçümde çalıştırıldı ve geçti.

**Sınırlar**
- Test seti ve kurallar aynı kişi tarafından yazıldı; 34/34, gerçek kullanımda %100 doğruluk anlamına gelmez.
- Her ölçüm bir kez çalıştırıldı; model çıktısı çalıştırmalar arasında değişebilir.
- 1. ölçümün tek ajan dosyasında araç isabeti 14/20 görünür: 5 satırda beklenen araç boş bırakılmıştı, sonra dolduruldu.
- 3. ölçümde çok ajanın kaçırdığı tek içerik satırı (A03) doğru yanıttı; anahtar kelime listesi "gününüz 0" ifadesini
  kapsamıyordu. Liste sonradan genişletildi, tablo ilk haliyle bırakıldı.
- A19'da (tarih sorma) araç beklenmiyor ama model önce bakiyeye bakıyor; araç isabeti bu yüzden 33/34.
