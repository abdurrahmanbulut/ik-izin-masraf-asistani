"""İK izin eklentisinin ve iskelete bağlanışının testleri. Model veya servis gerekmez.
Çalıştırma:  python tests/test_ik_izin.py
"""

import os
import sys
import tempfile
from datetime import date
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
os.environ["ALAN"] = "abdurrahman_bulut/alan.yaml"
os.environ["BUGUN"] = "2026-12-15"
sys.path.insert(0, str(KOK / "src"))

from asistan.ajan import Taslak, islem_onerilerini_ayikla, onayli_islemi_uygula  # noqa: E402
from asistan.alan import EKLENTI  # noqa: E402
from asistan.araclar import OKUMA_ARACLARI, YAZMA_ARACLARI, ApiHatasi, musteri_oturumu  # noqa: E402
from asistan.kategoriler import KATEGORILER, onerilebilir_islemler  # noqa: E402

ik = EKLENTI["modul"]


def temiz_kayit() -> None:
    """Her test boş ve geçici bir talep dosyasıyla başlar; gerçek kayıtlara dokunmaz."""
    ik.TALEP_DOSYASI = Path(tempfile.mkdtemp()) / "kayitlar" / "izin_talepleri.jsonl"


def hata_verir(hata, fonksiyon, *girdi) -> str:
    try:
        fonksiyon(*girdi)
    except hata as e:
        return str(e)
    raise AssertionError(f"{hata.__name__} bekleniyordu")


def test_hafta_sonu_ve_tatiller_dusulur():
    tatiller = ik.tatilleri_oku()
    assert ik.is_gunu_say(date(2027, 2, 8), date(2027, 2, 14), tatiller) == (5, [])
    gun, dusulen = ik.is_gunu_say(date(2027, 3, 8), date(2027, 3, 12), tatiller)  # Ramazan Bayramı haftası
    assert gun == 1.5 and len(dusulen) == 4


def test_yeterli_bakiye_islem_onerir():
    temiz_kayit()
    s = ik.izin_hesapla("C0001", "2027-02-08", "2027-02-12")
    assert s["talep_edilebilir"] and s["onerilecek_islem"] == "izin_talebi:2027-02-08..2027-02-12"


def test_bekleyen_talep_bakiyeden_duser():
    temiz_kayit()
    s = ik.izin_hesapla("C0002", "2027-02-08", "2027-02-09")  # kalan 2 gün ama 2 gün onay bekliyor
    assert not s["talep_edilebilir"] and s["kullanilabilir_gun"] == 0 and s["onerilecek_islem"] == ""


def test_gecmis_tarih_ve_kisa_bildirim_engellenir():
    temiz_kayit()
    assert not ik.izin_hesapla("C0001", "2026-12-01", "2026-12-02")["talep_edilebilir"]
    assert "önceden" in ik.izin_hesapla("C0001", "2026-12-17", "2026-12-18")["engeller"][0]


def test_bozuk_tarih_hata_verir():
    hata_verir(ValueError, ik.izin_hesapla, "C0001", "8 Şubat", "12 Şubat")
    hata_verir(ValueError, ik.izin_hesapla, "C0001", "2027-02-12", "2027-02-08")


def test_kullanici_no_ve_yazma_araci_modele_gitmez():
    araclar = {a.name: a for a in OKUMA_ARACLARI}
    assert set(araclar["izin_hesapla"].args) == {"baslangic", "bitis"}
    assert "izin_talebi_olustur" not in araclar
    assert {a.name for a in YAZMA_ARACLARI} == {"temsilciye_aktar", "izin_talebi_olustur"}
    assert "izin_hesapla" in KATEGORILER["izin"]["araclar"] and "izin_hesapla" not in KATEGORILER["masraf"]["araclar"]


def test_masraf_talebinde_izin_islemi_onerilemez():
    taslak = Taslak(gerekce="", karar="yanitla", yanit="", onay_islemleri=["izin_talebi:2027-02-08..2027-02-12"])
    assert islem_onerilerini_ayikla(taslak, onerilebilir_islemler(["masraf"])) == ([], ["izin_talebi:2027-02-08..2027-02-12"])
    oneriler, _ = islem_onerilerini_ayikla(taslak, onerilebilir_islemler(["izin"]))
    assert oneriler[0]["kayit_no"] == "2027-02-08..2027-02-12"


def test_onaylanan_talep_kaydedilir_ikincisi_reddedilir():
    temiz_kayit()
    oneri = {"islem": "izin_talebi", "kayit_no": "2027-02-08..2027-02-12", "tutar": 0}
    with musteri_oturumu("C0001"):
        assert "yöneticiniz tarafından onaylandı" in onayli_islemi_uygula(oneri, "tatil", "Yönetici")
        assert ik.acilan_talepler("C0001")[0]["talep_no"] == "IZN-A0001"
        assert "çakışıyor" in hata_verir(ApiHatasi, onayli_islemi_uygula, oneri, "tatil", "Yönetici")
        hata_verir(ApiHatasi, onayli_islemi_uygula, oneri, "tatil", " ")
    assert len(ik.acilan_talepler("C0001")) == 1 and not ik.acilan_talepler("C0002")


if __name__ == "__main__":
    testler = [(ad, f) for ad, f in list(globals().items()) if ad.startswith("test_")]
    for ad, f in testler:
        f()
        print(f"✅ {ad}")
    print(f"{len(testler)} test geçti")
