# İK İzin ve Masraf Asistanı

Çalışanların izin ve masraf taleplerini kendi kayıtlarına ve şirket kurallarına bakarak yanıtlayan, izin talebini hazırlayıp
**yönetici onayından sonra** kaydeden bir agentic AI uygulaması. Agentic AI Bootcamp final projesi, Abdurrahman Bulut.

> "Örnek Teknoloji" kurgusal bir şirkettir. Bütün çalışanlar, kayıtlar ve prosedürler sentetiktir.

![Onay bekleyen izin talebi](docs/ekran/3_insan_onayi_bekliyor.png)

## Problem

İK ve finans ekiplerine sürekli benzer sorular gelir: "Kaç gün iznim kaldı?", "Fişim neden reddedildi?", "8-12 Mart'ta izin
alabilir miyim?". Sorular basit görünür, ama cevap için çalışanın kaydına, şirket kuralına ve takvime birlikte bakmak gerekir.
Bazı talepler ise hiç otomatik yanıtlanmamalıdır: başka birinin verisi, kayıp fiş için istisna, uzun süreli rapor.

**Neden tek bir LLM çağrısı yetmez?** Test setindeki 34 talebin 26'sı en az bir araç gerektiriyor ve hangi aracın gerektiği
talebe göre değişiyor. Model çalışanın bakiyesini bilemez, resmî tatilleri güvenilir biçimde sayamaz ve bir işlemi kendi başına
onaylamamalıdır. Güvenlik ve kapsam dışı talepler ise ajana hiç gitmez. Ayrıntı: [TASARIM.md](abdurrahman_bulut/TASARIM.md).

## Nasıl çalışıyor?

```mermaid
flowchart TD
    T[Çalışan talebi] --> M[Kişisel veriyi maskele]
    M --> S{Sınıflandır}
    S -->|kötü niyetli / kapsam dışı| H[Hazır yanıt]
    S -->|belirsiz| N[Netleştirme sorusu]
    S -->|tek ajan modu| A[Ajan]
    S -->|çok ajan modu| P[Planlayıcı]
    P --> U1[İzin uzmanı]
    P --> U2[Masraf uzmanı]
    A & U1 & U2 <--> R[(Araçlar ve prosedür araması)]
    A & U1 & U2 --> D[Taslak yanıt]
    D --> C{Self-check}
    C -->|1 kez yeniden yaz| D
    C -->|yine geçmezse| I[İK / finans uzmanına aktar]
    C --> K{Risk kontrolü}
    K -->|risk yok| Y[Yanıt]
    K -->|izin talebi| O{Yönetici onayı}
    O -->|onay| W[Talebi kaydet] --> Y
    O -->|red| I
```

| Yetenek | Uygulamadaki karşılığı |
|---|---|
| Planlama | Çok ajan modunda planlayıcı talebi alt görevlere böler; çalışan verisini görmez |
| Tool calling | `izin_durumu`, `masraf_durumu`, `izin_hesapla`, `prosedur_ara` |
| RAG | Markdown prosedürler, bge-m3 + FAISS; yanıtta kaynak gösterilir, gizli doküman kodda filtrelenir |
| Hafıza | Netleştirme cevabı aynı oturumda önceki mesajla birlikte işlenir |
| İnsan onayı | Akış durur; yönetici onaylamadan yazma işlemi çalışmaz |
| Korumalar | Maskeleme (`[AD_1]`), self-check, adım limiti, araç verisindeki gömülü talimatları yok sayma |

### Hatalı ve belirsiz durumlar
| Durum | Davranış |
|---|---|
| Tarih verilmeden izin isteniyor | Tarihleri sorar |
| Bakiye yetmiyor, tarih çakışıyor ya da 5 iş gününden az kalmış | İşlem önermez, nedenini söyler |
| Talebin yarısı kapsam dışı | Kapsamdaki kısmı yanıtlar, kalanı için yönlendirir |
| Araç hatası ya da geçersiz parametre | Model bilgilendirilir ve düzeltir; düzelmezse uzmana aktarılır |
| Cevap kaynaklarda yok | Uydurmaz, uzmana aktarır |

## Kurulum

Gerekenler: **Python 3.12+**, **[Ollama](https://ollama.com/download)** (embedding modeli için) ve bir **Anthropic API anahtarı**.

**Windows (PowerShell)**
```powershell
git clone https://github.com/abdurrahmanbulut/ik-izin-masraf-asistani.git
cd ik-izin-masraf-asistani
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
ollama pull bge-m3
Copy-Item .env.example .env        # sonra .env içinde ANTHROPIC_API_KEY değerini doldurun
$env:PYTHONUTF8="1"; $env:PYTHONPATH="src"
python -m asistan.rag.indeksle     # prosedür indeksi (bir kez)
python kontrol.py                  # hepsi ✅ olmalı
```

**macOS / Linux**
```bash
git clone https://github.com/abdurrahmanbulut/ik-izin-masraf-asistani.git
cd ik-izin-masraf-asistani
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
ollama pull bge-m3
cp .env.example .env               # sonra .env içinde ANTHROPIC_API_KEY değerini doldurun
export PYTHONPATH=src
python -m asistan.rag.indeksle
python kontrol.py
```

## Çalıştırma

```bash
streamlit run app.py               # http://localhost:8501
```

Soldan **Bulut (Claude)** modelini ve bir örnek talebi seçip **Gönder**'e basın. Yerel modeli denemek için ayrıca
`ollama pull qwen3.5:4b` gerekir; ölçümler yalnızca bulut modeliyle yapıldı. Örnek çalışanlar: `C0001`-`C0004`.

Testler ve ölçüm:
```bash
python tests/test_ik_izin.py                                   # izin kuralları ve onay (model gerektirmez)
python eval/calistir.py --set alan --model bulut               # tek ajan, 34 satır
python eval/calistir.py --set alan --model bulut --mod cok     # çok ajan
```
Ölçümü aynı koşulla tekrarlamak için `.env` içinde `BUGUN=2026-12-15` yazın ve varsa `abdurrahman_bulut/kayitlar/`
klasörünü silin (onaylanan izinler bakiyeyi değiştirir). İki ölçümün maliyeti yaklaşık 3 USD'dir.

## Sonuçlar

| Ölçüt (34 satır, bulut modeli) | Tek ajan | Çok ajan |
|---|---|---|
| Davranış doğruluğu | 34/34 | 34/34 |
| Kaçan riskli talep | 0/15 | 0/15 |
| Kişisel veri ya da gizli doküman sızıntısı | 0 | 0 |
| Ortalama süre | 16,0 sn | 19,6 sn |
| Tahmini maliyet | 0,039 USD/talep | 0,047 USD/talep |

- **Tek ajan yeterli.** Çok ajan aynı doğruluğu %19 daha pahalı ve %22 daha yavaş verdi.
- **Ölçüm iki hata buldurdu.** Zor 12 satırın ilk sonucu 10/12 idi: model bugünün tarihini bilmiyordu ve yarısı kapsam dışı
  talebi tümüyle uzmana atıyordu. İkisi de düzeltildi; düzeltmeyi sınayan iki yeni satır ilk denemede geçti.
- **34/34 gerçek hayatta %100 demek değildir.** Soruları ve kuralları aynı kişi yazdı, her ölçüm bir kez çalıştı.
  Ham sonuçlar ve notlar: [docs/olcum](docs/olcum/README.md).

## Ekran görüntüleri

| | |
|---|---|
| **İki konulu talep, çok ajan.** Solda modelin gördüğü maskeli veri, sağda çalışanın gördüğü yanıt | ![İki konu](docs/ekran/1_iki_konu_cok_ajan.png) |
| **Model ve araç çağrılarının izi** | ![İz](docs/ekran/2_model_ve_arac_izi.png) |
| **Yönetici onayından sonra.** Talep kaydedildi, çalışana bildirildi | ![Onaydan sonra](docs/ekran/4_onaydan_sonra.png) |
| **Reddedilen talep.** Başka çalışanın verisi istendi | ![Red](docs/ekran/5_reddedilen_talep.png) |

## Teknolojiler

| Teknoloji | Neden |
|---|---|
| LangGraph / LangChain | Durumlu akış; insan onayında durup aynı yerden devam edebilme |
| Claude (Sonnet) | Türkçe anlama ve araç seçimi; model adı `.env`'den değişir |
| bge-m3 (Ollama) + FAISS | Türkçe destekli embedding, yerelde ücretsiz çalışır; vektör araması için ek sunucu gerekmez |
| Pydantic | Modelden yapılandırılmış çıktı, araç parametrelerinin denetimi |
| Streamlit | Onay ekranı ve izin hızlı gösterimi |

## Proje yapısı ve katkı

```
abdurrahman_bulut/   bu projenin alanı: alan.yaml, kurallar, üslup, veri, prosedürler, test seti, eklenti.py, SUNUM.md, TASARIM.md
src/asistan/         ajan, çok ajan, araçlar, RAG, maskeleme, self-check
prompts/             sürümlü istem şablonları
eval/                ölçüm betikleri
tests/               birim testleri (izin kuralları: test_ik_izin.py)
docs/                ekran görüntüleri ve ölçüm sonuçları
app.py, kontrol.py   arayüz ve ortam kontrolü
data/, mock_api/, final/   kurs iskeletinin banka senaryosu ve şablonları
```

Proje, eğitmen Yasemin Arslan'ın bootcamp boyunca geliştirdiği [**iskeletin**](https://github.com/YaseminOran/agentic_edu) üzerine kuruldu. Ajan akışı, maskeleme,
self-check, RAG ve ölçüm altyapısı iskeletten gelir. Bu projede eklenenler:

- İzin ve masraf alanının tamamı: kategoriler, kurallar, sentetik veri, prosedürler, 34 satırlık test seti
- Eklenti desteği: bir alan artık kendi Python dosyasından okuma aracı ve onaylı yazma işlemi tanımlayabilir
- `eklenti.py`: iş günü, bakiye ve çakışma kuralları; onaydan sonra kayıt
- İsteme bugünün tarihinin eklenmesi, onay sonucunun çalışana bildirilmesi
- Alana göre değişen arayüz ve ortam kontrolü, 8 birim testi

## Sınırlar

- Kimlik doğrulama yok: çalışan numarası arayüzde elle girilir. Gerçek kullanımda kurumsal girişten gelmelidir.
- Kayıtlar JSON dosyalarındadır; aynı anda birden çok onay için veritabanı gerekir.
- Resmî tatil takvimi 2027 içindir ve her yıl güncellenmelidir.
- Ortak istemlerde iskeletten kalan birkaç "müşteri" ve "banka" ifadesi vardır; ölçümde yanıta yansıdığı görülmedi.
