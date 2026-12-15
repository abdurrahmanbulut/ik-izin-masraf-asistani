"""İK izin kuralları: iş günü hesabı, bakiye kontrolü ve onaylanan izin talebinin kaydı.

Neden kod? Tarih aritmetiği ve bakiye kararı her seferinde aynı sonucu vermeli ve açıklanabilmeli; bu işi dil modeline
bırakmıyoruz. Model izin_hesapla'yı çağırıp sonucu okur. izin_talebi_olustur ise modele hiç verilmez: akış kodu onu
yalnızca insan onayından sonra çağırır ve kurallar o anda yeniden denetlenir.

İskelet (src/asistan/araclar.py) fonksiyonları araca çevirir ve ilk parametreyi
(kullanici_no) oturumdan doldurur; model bu parametreyi görmez.
"""

import json
from datetime import date, datetime, timedelta
from pathlib import Path

from asistan.ayarlar import bugun

KLASOR = Path(__file__).resolve().parent
TALEP_DOSYASI = KLASOR / "kayitlar" / "izin_talepleri.jsonl"  # git'e girmez

ON_BILDIRIM_IS_GUNU = 5   # yillik_izin.md: talep en az 5 iş günü önce açılır
EN_UZUN_ARALIK_GUN = 60   # takvim günü; daha uzunu büyük olasılıkla yanlış anlaşılmış tarihtir


def tatilleri_oku() -> dict[date, dict]:
    veri = json.loads((KLASOR / "veri" / "tatiller.json").read_text(encoding="utf-8"))
    return {date.fromisoformat(gun): bilgi for gun, bilgi in veri.items() if not gun.startswith("_")}


def is_gunu_say(baslangic: date, bitis: date, tatiller: dict[date, dict]) -> tuple[float, list[str]]:
    """İki tarih arasındaki (ikisi de dahil) iş günü sayısı ve bu aralıkta düşülen tatiller. Arife yarım gündür."""
    toplam, dusulen = 0.0, []
    for i in range((bitis - baslangic).days + 1):
        gun = baslangic + timedelta(days=i)
        if gun.weekday() >= 5:
            continue
        tatil = tatiller.get(gun)
        toplam += 1 - (tatil["deger"] if tatil else 0)
        if tatil:
            dusulen.append(f"{gun.isoformat()} {tatil['ad']}")
    return toplam, dusulen


def izin_kaydi(kullanici_no: str) -> dict:
    kayitlar = json.loads((KLASOR / "veri" / "izinler.json").read_text(encoding="utf-8"))
    for kayit in kayitlar:
        if kayit["kullanici_no"] == kullanici_no:
            return kayit
    raise ValueError("Bu çalışan için izin kaydı bulunamadı")


def acilan_talepler(kullanici_no: str) -> list[dict]:
    """Bu asistan üzerinden daha önce onaylanıp kaydedilen talepler."""
    if not TALEP_DOSYASI.exists():
        return []
    satirlar = TALEP_DOSYASI.read_text(encoding="utf-8").splitlines()
    return [k for k in map(json.loads, filter(None, satirlar)) if k["kullanici_no"] == kullanici_no]


def izin_hesapla(kullanici_no: str, baslangic: str, bitis: str) -> dict:
    """Talebi İK kurallarına göre değerlendirir. Biçimi bozuk tarihte ValueError verir (iskelet modele geri bildirir)."""
    ilk, son, simdi = date.fromisoformat(baslangic), date.fromisoformat(bitis), bugun()
    if son < ilk:
        raise ValueError("bitis tarihi baslangic tarihinden önce")
    if (son - ilk).days > EN_UZUN_ARALIK_GUN:
        raise ValueError(f"aralık {EN_UZUN_ARALIK_GUN} günden uzun; tarihleri kontrol et")

    kayit, acilan, tatiller = izin_kaydi(kullanici_no), acilan_talepler(kullanici_no), tatilleri_oku()
    is_gunu, dusulen = is_gunu_say(ilk, son, tatiller)
    bekleyen = sum(t["is_gunu"] for t in kayit["talepler"] if t["durum"] == "beklemede") + sum(t["is_gunu"] for t in acilan)
    kullanilabilir = kayit["kalan_gun"] - bekleyen

    engeller = []
    if ilk <= simdi:
        engeller.append("başlangıç tarihi geçmişte ya da bugün")
    elif is_gunu_say(simdi, ilk - timedelta(days=1), tatiller)[0] < ON_BILDIRIM_IS_GUNU:
        engeller.append(f"talep en az {ON_BILDIRIM_IS_GUNU} iş günü önceden açılmalı")
    if is_gunu == 0:
        engeller.append("seçilen aralıkta iş günü yok")
    if is_gunu > kullanilabilir:
        engeller.append(f"bakiye yetmiyor: {is_gunu:g} iş günü istendi, kullanılabilir {kullanilabilir:g} gün")
    for t in [t for t in kayit["talepler"] if t["durum"] in ("beklemede", "onaylandi")] + acilan:
        if ilk <= date.fromisoformat(t["bitis"]) and son >= date.fromisoformat(t["baslangic"]):
            engeller.append(f"{t['baslangic']} - {t['bitis']} tarihli mevcut taleple çakışıyor")

    return {"bugun": simdi.isoformat(), "baslangic": baslangic, "bitis": bitis, "is_gunu": is_gunu,
            "dusulen_tatiller": dusulen, "kalan_gun": kayit["kalan_gun"], "bekleyen_talep_gunu": bekleyen,
            "kullanilabilir_gun": kullanilabilir, "talep_edilebilir": not engeller, "engeller": engeller,
            "onerilecek_islem": "" if engeller else f"izin_talebi:{baslangic}..{bitis}"}


def izin_talebi_olustur(kullanici_no: str, kayit_no: str, sebep: str, onaylayan: str) -> dict:
    """YAZMA: onaylanan izin talebini kaydeder. kayit_no = "baslangic..bitis". Kurala uymayan talep kaydedilmez."""
    if not onaylayan.strip():
        raise ValueError("onaylayan boş olamaz")
    baslangic, ayirac, bitis = kayit_no.partition("..")
    if not ayirac:
        raise ValueError(f"tarih aralığı okunamadı: {kayit_no!r}")
    sonuc = izin_hesapla(kullanici_no, baslangic.strip(), bitis.strip())
    if not sonuc["talep_edilebilir"]:
        raise ValueError("; ".join(sonuc["engeller"]))
    TALEP_DOSYASI.parent.mkdir(exist_ok=True)
    sira = len(TALEP_DOSYASI.read_text(encoding="utf-8").splitlines()) + 1 if TALEP_DOSYASI.exists() else 1
    kayit = {"talep_no": f"IZN-A{sira:04d}", "kullanici_no": kullanici_no, "baslangic": sonuc["baslangic"],
             "bitis": sonuc["bitis"], "is_gunu": sonuc["is_gunu"], "sebep": sebep, "onaylayan": onaylayan,
             "kayit_zamani": datetime.now().isoformat(timespec="seconds")}
    with open(TALEP_DOSYASI, "a", encoding="utf-8") as f:
        f.write(json.dumps(kayit, ensure_ascii=False) + "\n")
    return {**kayit, "musteri_mesaji": f"Güncelleme: İzin talebiniz yöneticiniz tarafından onaylandı ve kaydedildi (talep no "
                                       f"{kayit['talep_no']}, {kayit['is_gunu']:g} iş günü)."}
