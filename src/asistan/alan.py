"""Alan tanımı (Hafta 5, final projesi): asistanın hangi kurum ve iş alanı için çalıştığı.
.env'de ALAN boşsa Örnek Bank müşteri asistanıdır (Hafta 1-5). ALAN=final/ornek_it_destek/alan.yaml gibi bir yol
verilirse kategoriler, araçlar, prosedürler, kurallar ve üslup o dosyadan okunur; KOD DEĞİŞMEZ.
Dosyanın biçimi ve rehberi: final/REHBER.md. Bu dosya sadece okur ve yolları çözer; mantık içermez.

Final projesi eklemesi: alan.yaml'da isteğe bağlı "eklenti" bölümü. Alanın kendi Python dosyasındaki fonksiyonlar okuma
aracı ya da onaylı yazma işlemi olur (araca çevirme: araclar.py, kategorilere bağlama: kategoriler.py).
"""

import importlib.util
import json
import os
from datetime import datetime
from pathlib import Path

from asistan.ayarlar import PROJE_KOKU


def eklentiyi_yukle(eklenti: dict, klasor: Path) -> dict:
    """Eklenti dosyasını modül olarak yükler ve alan.yaml'da adı geçen her fonksiyonun gerçekten var olduğunu denetler."""
    dosya = klasor / eklenti["dosya"]
    if not dosya.exists():
        raise RuntimeError(f"Eklenti dosyası bulunamadı: {dosya}")
    tanim = importlib.util.spec_from_file_location("alan_eklentisi", dosya)
    modul = importlib.util.module_from_spec(tanim)
    tanim.loader.exec_module(modul)
    okuma, islemler = eklenti.get("okuma_araclari") or {}, eklenti.get("onayli_islemler") or {}
    for ad in [*okuma, *(i["arac"] for i in islemler.values())]:
        if not callable(getattr(modul, ad, None)):
            raise RuntimeError(f"{dosya.name} içinde '{ad}' fonksiyonu yok (alan.yaml: eklenti)")
    return {"modul": modul, "okuma_araclari": okuma, "onayli_islemler": islemler}


def alan_yukle() -> dict | None:
    """ALAN ayarındaki YAML'ı okur. Yollar YAML'ın bulunduğu klasöre göre çözülür. ALAN boşsa None."""
    yol = os.getenv("ALAN", "").strip()
    if not yol:
        return None
    import yaml  # sadece final projesinde gerekir

    dosya = (PROJE_KOKU / yol) if not Path(yol).is_absolute() else Path(yol)
    if not dosya.exists():
        raise RuntimeError(f"ALAN dosyası bulunamadı: {dosya} (.env'deki ALAN ayarını kontrol edin)")
    tanim = yaml.safe_load(dosya.read_text(encoding="utf-8"))
    klasor = dosya.parent
    for alan in ("ad", "kurum", "kurum_in", "kurallar", "uslup", "prosedur_klasoru", "test_seti", "kategoriler"):
        if not tanim.get(alan):
            raise RuntimeError(f"{dosya}: '{alan}' alanı eksik (final/REHBER.md'deki şablona bakın)")
    for alan in ("kurallar", "uslup", "prosedur_klasoru", "test_seti"):
        tanim[alan] = klasor / tanim[alan]
    for arac in (tanim.get("araclar") or {}).values():
        arac["veri"] = klasor / arac["veri"]
    tanim["klasor"] = klasor
    if tanim.get("eklenti"):
        tanim["eklenti"] = eklentiyi_yukle(tanim["eklenti"], klasor)
    return tanim


ALAN = alan_yukle()  # süreç başında bir kez okunur; değiştirince süreci yeniden başlatın
EKLENTI = (ALAN or {}).get("eklenti") or {"modul": None, "okuma_araclari": {}, "onayli_islemler": {}}


def alan_kaydi_ekle(dosya_adi: str, kayit: dict) -> None:
    """Alanın kayitlar/ klasöründeki JSONL dosyasına bir satır ekler (git'e girmez)."""
    yol = ALAN["klasor"] / "kayitlar" / dosya_adi
    yol.parent.mkdir(exist_ok=True)
    with open(yol, "a", encoding="utf-8") as f:
        f.write(json.dumps({"zaman": datetime.now().isoformat(timespec="seconds"), **kayit}, ensure_ascii=False) + "\n")


# İstemlerdeki kurum adı (sablonlar.py {kurum} ve {kurum_in} yer tutucularını bunlarla doldurur)
KURUM = ALAN["kurum"] if ALAN else "Örnek Bank"
KURUM_IN = ALAN["kurum_in"] if ALAN else "Örnek Bank'ın"
