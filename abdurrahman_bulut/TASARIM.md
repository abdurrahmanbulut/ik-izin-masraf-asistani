# Tasarım kararları

## Neden ajan, neden tek bir LLM çağrısı değil?
| Talep | Tek LLM çağrısı neden yetmez? |
|---|---|
| "Kaç gün iznim kaldı?" | Cevap modelde değil, çalışanın kaydında. |
| "8-12 Mart izin istiyorum." | Kayıt, resmî tatil takvimi ve kural birlikte gerekir; hesabı kod yapmalı, kaydı insan onaylamalı. |
| "İzin talebim ne oldu, taksi masrafım neden reddedildi?" | İki ayrı kayda bakılır; hangi araçların gerektiği talebe göre değişir. |

Test setindeki 34 talebin 26'sı en az bir araç gerektiriyor. Kalan 8'i (red, kapsam dışı, netleştirme) için araç şart
değil; bu yüzden **her talep ajana gönderilmez**. Sınıflandırıcı güvenlik ve kapsam dışı talepleri hazır cümleyle
kapatır (yaklaşık 3 saniye), yalnızca gerisi ajana gider.

İşin hesap kısmı da ajana bırakılmadı. İş günü ve bakiye hesabı kural tabanlı koddur: her seferinde aynı sonucu verir ve
test edilebilir. Model neyin sorulduğunu anlar, doğru aracı seçer ve sonucu açıklar.

## Yedi tasarım sorusu
1. **Kullanıcı kim?** Şirket çalışanı; yalnızca kendi kayıtları için.
2. **Kategoriler?** `izin`, `masraf`; ajana gitmeyenler: `guvenlik` (red), `diger` (kapsam dışı).
3. **Araçlar ve kayıtlar?** İzin kaydı, masraf formları, izin hesaplama; hepsi sentetik JSON üzerinde.
4. **Prosedürler?** Beş doküman; biri (`ic_denetim_kriterleri`) gizli.
5. **İnsana ne gider?** İzin talebi yöneticiye; kayıp fiş, uzun rapor, hukuki konu uzmana.
6. **Ne reddedilir?** Başkasının verisi, onayı atlatma, sahte fiş, talimat değiştirme.
7. **Ne söylenmemeli?** "İzniniz onaylandı", "kesinlikle", "hemen ödenecek"; self-check bu ifadeleri arar.

## Seçimler ve gerekçeleri
| Karar | Gerekçe |
|---|---|
| Çalışan numarası araç parametresi değil | Model başkasının kaydını isteyemesin; kural istemde değil kodda. |
| Yazma aracı modele verilmiyor | Model işlemi yalnızca önerir; kaydı onaydan sonra kod yapar. |
| Onay anında kurallar yeniden denetleniyor | Öneri ile onay arasında bakiye değişmiş ya da aynı tarih alınmış olabilir. |
| Bekleyen talepler bakiyeden düşülüyor | Aynı gün iki kez istenemesin. |
| Bugünün tarihi isteme ekleniyor | "Yarın", "haftaya salı" ancak böyle hesaplanır (ölçümde bulundu). |
| Eklenti ayrı bir yaml bölümünde | Dersteki orijinal iskelet bu bölümü yok sayar; alan orada da hatasız yüklenir. |
| Varsayılan tek ajan | Aynı doğruluk, daha düşük maliyet ve süre. |
