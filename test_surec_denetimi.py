#!/usr/bin/env python3
"""surec_denetimi.py testleri.

Her test geçici bir klasörde küçük bir örnek proje kurar, betiği oraya kopyalayıp ayrı bir süreç olarak
çalıştırır ve çıkış koduyla raporu denetler. Ölçü assets/araclar/README.md'dir. Metinler ve künyeler örnektir.

HAKEMLI_ARACLAR ortam değişkeni başka bir araç klasörünü sınatır (ör. betiğin bozulmuş bir kopyası).
"""
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
# Bu dosyanın kendi .pyc'si yukarıdaki satırdan önce yazılmış olabilir; depoda kalmasın.
shutil.rmtree(str(pathlib.Path(__file__).resolve().parent / "__pycache__"), ignore_errors=True)

DEPO = pathlib.Path(os.environ.get("HAKEMLI_DEPO") or pathlib.Path(__file__).resolve().parent.parent / "hakemli").resolve()
ARACLAR = pathlib.Path(os.environ.get("HAKEMLI_ARACLAR") or DEPO / "assets" / "araclar").resolve()
ISKELETLER = DEPO / "references" / "iskeletler"
PROTOKOL = DEPO / "references" / "protokol.md"
BITIS = "<!-- RAPOR SONU -->"
KUNYE = "- [@ornek2020] Örnek A. Örnek başlık. Örnek Dergi. 2020;1(1):1-2. [tam metin]"


def cumle(n, ek=""):
    """n kelimelik cümle; ek (ör. atıf) cümlenin ortasına girer."""
    k = ["Örnek"] + ["kelime"] * (n - 1)
    if ek:
        k.insert(n // 2, ek)
    return " ".join(k) + "."


def paragraf(adet=6, uzunluk=20, ek="[@ornek2020]"):
    return " ".join([cumle(uzunluk, ek)] + [cumle(uzunluk)] * (adet - 1))


def birim_metni(kod, govde=None, kaynakca=KUNYE, devir=True):
    """Dört kısımlı birim dosyası. Devir notundaki iç dil bilerek var: orada alarm vermemeli."""
    t = (f"<!-- yazar: ornek-oturum · 01.01.2026 -->\n### I. Örnek başlık\n\n{govde or paragraf()}\n\n"
         f"### Birim kaynakçası ({kod})\n\n{kaynakca}\n\n### Kaynak kontrolü ({kod})\n\nÖrnek not.\n\n"
         f"### Araştırma notu ({kod})\n\nÖrnek not.\n")
    return t + (f"\n### Orkestratöre devir notu ({kod})\n\nAsıl yer ve K-001 kaydı burada anılabilir.\n" if devir else "")


class Proje:
    """Yeşil başlangıç: G birleştirilmiş, Y kabul edilmiş, B yazımda (dosyası yok), T bekliyor."""

    def __init__(self, test):
        self.kok = pathlib.Path(os.path.realpath(tempfile.mkdtemp(prefix="hakemli_surec_")))
        test.addCleanup(shutil.rmtree, str(self.kok), ignore_errors=True)
        self.ck = self.kok / "calisma"
        self.araclar = self.ck / "_araclar"
        self.den = self.ck / "_yonetim" / "denetim"
        self.araclar.mkdir(parents=True)
        for ad in ("surec_denetimi.py", "surec_ayarlari.json"):
            shutil.copy(str(ARACLAR / ad), str(self.araclar / ad))
        self.ayar(hacim={k: [100, 200, 3] for k in "GYBT"})
        self.durum = {"G": ("birleştirildi", "✔"), "Y": ("kabul edildi", "✔"), "B": ("yazımda", "—"), "T": ("bekliyor", "—")}
        self.kararlar = ["### K-001 — Örnek karar", "### K-002 — G kabul: örnek", "### K-003 — Y kabul: örnek"]
        for kod in "GY":
            self.birim(kod, birim_metni(kod))
            self.raporla(kod, 1)
        self.ana_metin(paragraf())
        self.yonetim_yaz()

    # --- dosyalar
    def yaz(self, yol, metin):
        y = self.ck / yol
        y.parent.mkdir(parents=True, exist_ok=True)
        y.write_text(metin, encoding="utf-8")

    def oku(self, yol):
        return (self.ck / yol).read_text(encoding="utf-8")

    def degistir(self, yol, eski, yeni):
        t = self.oku(yol)
        assert eski in t, f"{yol} içinde yok: {eski}"
        self.yaz(yol, t.replace(eski, yeni, 1))

    def ayar(self, sil=(), **alanlar):
        yol = self.araclar / "surec_ayarlari.json"
        a = json.loads(yol.read_text(encoding="utf-8"))
        a.update(alanlar)
        for k in sil:
            a.pop(k, None)
        yol.write_text(json.dumps(a, ensure_ascii=False), encoding="utf-8")

    def dosya(self, kod):
        return "bolumler/" + json.loads(self.oku("_araclar/surec_ayarlari.json"))["birimler"][kod]

    def birim(self, kod, metin, arsiv=True):
        self.yaz(self.dosya(kod), metin)
        if arsiv:
            self.yaz(f"bolumler/_arsiv/{kod}_kabul_2026-01-02.md", metin)

    def raporla(self, kod, tur, turler=("kaynak", "alan"), son=BITIS):
        for t in turler:
            self.yaz(f"_yonetim/denetim/{kod}_{t}_tur{tur}.md", f"# Örnek denetim raporu\n\nBulgu yok.\n\n{son}\n")

    def ana_metin(self, giris, ek_bolumler="", kaynakca=KUNYE):
        self.yaz("Ana metin.md", f"# Örnek çalışma\n\n## Giriş\n\n{giris}\n\n{ek_bolumler}## Kaynaklar\n\n{kaynakca}\n")

    def yonetim_yaz(self, onay="Yok.", guncelleme="02.01.2026 10:00"):
        satir = "".join(f"| {k} | Örnek | {d} | — | `calisma/bolumler/{k}.md` | 1 | {kabul} | 02.01.2026 |\n"
                        for k, (d, kabul) in self.durum.items())
        self.yaz("_yonetim/ilerleme.md",
                 f"# İlerleme\n\n> **Son güncelleme:** {guncelleme} — örnek\n\n## 1. İş birimleri\n\n"
                 "| Birim | Başlıklar | Durum | Oturum | Dosya | Denetim turu | Kabul | Son güncelleme |\n"
                 f"|---|---|---|---|---|---|---|---|\n{satir}\n## 2. Bölüm durumu (ana metin)\n\nÖrnek.\n\n"
                 f"## 3. Bekleyen onay noktası\n\n{onay}\n\n## 4. Bekleyen sorular\n\nYok.\n")
        self.yaz("_yonetim/karar_defteri.md", "# Karar defteri\n\n" + "\n- **Karar:** örnek\n\n".join(self.kararlar) + "\n")

    def durum_ver(self, kod, durum, kabul="—"):
        self.durum[kod] = (durum, kabul)
        self.yonetim_yaz()

    def dipnotlu(self):
        """Atıf türünü dipnota çevirir; metinler [^g-1] biçiminde yeniden yazılır."""
        self.ayar(atif_turu="dipnot")
        for kod in "GY":
            e = kod.lower() + "-1"
            self.birim(kod, birim_metni(kod, paragraf(ek=f"kelime[^{e}]") + f"\n\n[^{e}]: Örnek künye. [tam metin]", "- Örnek künye."))
        self.ana_metin(paragraf(ek="kelime[^g-1]") + "\n\n[^g-1]: Örnek künye.", kaynakca="- Örnek künye.")

    # --- çalıştırma
    def calistir(self, *arg):
        s = subprocess.run([sys.executable, "-B", str(self.araclar / "surec_denetimi.py"), *arg], cwd=str(self.kok),
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8",
                           env={"PATH": os.environ["PATH"], "PYTHONIOENCODING": "utf-8"})
        yol = self.den / "surec_durumu.md"
        return Sonuc(s.returncode, yol.read_text(encoding="utf-8") if yol.exists() else "", s.stdout, s.stderr)


class Sonuc:
    def __init__(self, kod, rapor, cikti, hata):
        self.kod, self.rapor, self.cikti, self.hata = kod, rapor, cikti, hata

    def kisim(self, baslik):
        m = re.search(r"^## " + re.escape(baslik) + r"\n(.*?)(?=^## |\Z)", self.rapor, re.M | re.S)
        return m.group(1) if m else ""

    @property
    def kirmizi(self):
        return [s for s in self.kisim("Kırmızı maddeler").splitlines() if s.startswith("- ")]

    @property
    def notlar(self):
        return self.kisim("Notlar")

    @property
    def atlanan(self):
        return self.kisim("Betiğin denetlemedikleri").split("Bu çalıştırmada atlananlar:")[-1]

    def kelime(self, kod):
        """Rapor tablosundaki kelime sayısı."""
        return int(re.search(rf"^\| {kod} \|[^|]*\| \S+ (\d+) \(", self.rapor, re.M).group(1))


class SurecTesti(unittest.TestCase):
    maxDiff = None

    def setUp(self):
        self.p = Proje(self)

    def yesil(self, s=None):
        s = s or self.p.calistir()
        self.assertEqual((s.kod, s.kirmizi), (0, []), s.hata)
        self.assertIn("Kırmızı madde yok.", s.rapor)
        return s

    def tek_kirmizi(self, *parcalar):
        """Çıkış 1, tam bir kırmızı madde ve o maddede beklenen sözler."""
        s = self.p.calistir()
        self.assertEqual((s.kod, len(s.kirmizi)), (1, 1), "\n".join(s.kirmizi) + s.hata)
        for x in parcalar:
            self.assertIn(x, s.kirmizi[0])
        return s

    def betik_hatasi(self, *parcalar, arg=()):
        """Çıkış 2; mesaj beklenen hatadır (çökme değil) ve eski rapor geçersiz kılınmıştır."""
        s = self.p.calistir(*arg)
        self.assertEqual(s.kod, 2, s.cikti + s.hata)
        self.assertNotIn("beklenmeyen hata", s.hata)
        self.assertNotIn("Traceback", s.hata)
        for x in parcalar:
            self.assertIn(x, s.hata)
        self.assertIn("**Betik hata verdi:**", s.rapor)
        self.assertNotIn("Kırmızı madde yok.", s.rapor)
        return s


class TemizProje(SurecTesti):
    def test_temiz_proje_cikis_0(self):
        s = self.yesil()
        self.assertIn("Kırmızı madde: 0", s.cikti)
        self.assertIn("- Son karar numarası: K-003", s.rapor)
        self.assertIn("- Bekleyen onay noktası: Yok.", s.rapor)

    def test_yalniz_rapor_yazar(self):
        def goruntu():
            return {str(y): y.read_bytes() for y in self.p.kok.rglob("*") if y.is_file() and y.name != "surec_durumu.md"}
        once = goruntu()
        self.yesil()
        self.assertEqual(once, goruntu())

    def test_bom_ve_windows_satir_sonu_alarm_vermez(self):
        for y in self.p.ck.rglob("*.md"):
            y.write_bytes(b"\xef\xbb\xbf" + y.read_bytes().replace(b"\n", b"\r\n"))
        self.yesil()

    def test_dipnotlu_proje_temiz(self):
        self.p.dipnotlu()
        self.yesil()

    def test_denetlenmeyenler_ve_denetleyeni_yazilir(self):
        k = self.yesil().kisim("Betiğin denetlemedikleri")
        for x in ("İçerik ve kaynak doğruluğu", "gerçekten okunup okunmadığı", "§1", "§7", "takılmış", "Devam et"):
            self.assertIn(x, k)
        self.assertIn("— kaynak ve alan denetçileri", k)

    def test_rapor_denetlenmeyenler_bolumuyle_biter(self):
        # README: "Rapor her zaman bu bölümle biter".
        self.assertEqual(re.findall(r"^## (.+)$", self.yesil().rapor, re.M)[-1], "Betiğin denetlemedikleri")

    def test_atlanan_denetimler_listelenir(self):
        self.p.ayar(rapor_bitis_isareti=None)
        shutil.rmtree(str(self.p.ck / "bolumler/_arsiv"))
        a = self.yesil().atlanan
        self.assertIn("rapor_bitis_isareti tanımlı değil", a)
        self.assertIn("kabul arşivi yok (G, Y)", a)


class Cikis2(SurecTesti):
    def setUp(self):
        super().setUp()
        self.yesil()          # yerinde eski yeşil bir rapor olsun

    def test_bozuk_json(self):
        self.p.yaz("_araclar/surec_ayarlari.json", '{"ana_metin": "Ana metin.md",\n "birimler": {')
        self.betik_hatasi("geçerli JSON değil", "satır 2")

    def test_ust_duzey_nesne_degil(self):
        self.p.yaz("_araclar/surec_ayarlari.json", "[1, 2]")
        self.betik_hatasi("üst düzeyi")

    def test_ayar_dosyasi_yok(self):
        self.betik_hatasi("ayar dosyası yok", arg=("--ayar", str(self.p.kok / "yok.json")))

    def test_yanlis_tip(self):
        asil = self.p.oku("_araclar/surec_ayarlari.json")
        for alan, deger in (("birimler", ["G"]), ("birimler", {"G": 1}), ("bolumler", {"Giriş": "G"}), ("ana_metin", 5),
                            ("surec_raporu", {"Giriş": 1}), ("rapor_kaliplari", "{kod}_x.md"), ("eski_kalip", [1]),
                            ("rapor_bitis_isareti", True), ("ic_dil_birim_kodlari", "true"), ("bolum_payi", "1.05"),
                            ("cumle", {"uzun": "35"}), ("hacim", {"G": [100, 200]}), ("hacim", {"G": [1, 2, "3"]}),
                            ("hacim", "çok"), ("kilavuz_hacim_bolumu", ["### 6.2"]), ("kisaltmalar", "vb"),
                            ("cikti_klasoru", 1)):
            with self.subTest(alan=alan, deger=deger):
                self.p.yaz("_araclar/surec_ayarlari.json", asil)
                self.p.ayar(**{alan: deger})
                self.betik_hatasi(f'"{alan}" alanı hatalı')

    def test_gecersiz_duzenli_ifade(self):
        for alan, deger in (("ic_dil", ["(kapanmamış"]), ("eski_kalip", ["[a-"]), ("bolum_sonu_deseni", "(x")):
            with self.subTest(alan=alan):
                q = self.p.oku("_araclar/surec_ayarlari.json")
                self.p.ayar(**{alan: deger})
                self.betik_hatasi(f'"{alan}"', "derlenemedi")
                self.p.yaz("_araclar/surec_ayarlari.json", q)

    def test_kod_disinda_yer_tutucu(self):
        for alan, deger in (("rapor_kaliplari", ["{birim}_kaynak_tur*.md"]), ("kabul_kaydi", "{} kabul"),
                            ("rapor_kaliplari", ["{kod_kaynak.md"])):
            with self.subTest(alan=alan, deger=deger):
                q = self.p.oku("_araclar/surec_ayarlari.json")
                self.p.ayar(**{alan: deger})
                self.betik_hatasi(f'"{alan}"')
                self.p.yaz("_araclar/surec_ayarlari.json", q)

    def test_bilinmeyen_atif_turu(self):
        self.p.ayar(atif_turu="numarali")
        self.betik_hatasi('"atif_turu"', "numarali")

    def test_ilerleme_yok(self):
        (self.p.ck / "_yonetim/ilerleme.md").unlink()
        self.betik_hatasi("ilerleme.md yok")

    def test_kilavuz_yok_ve_hacim_null(self):
        self.p.ayar(hacim=None)
        self.betik_hatasi("yazim_kilavuzu.md yok")

    def test_utf8_olmayan_birim(self):
        (self.p.ck / self.p.dosya("G")).write_bytes("### Örnek şğı".encode("cp1254"))
        self.betik_hatasi("UTF-8")

    def test_ozel_cikti_klasorunde_eski_yesil_rapor_kalmaz(self):
        # README: "Kod 2'de … eski yeşil rapor yerinde kalmaz"; özel "cikti_klasoru" için de geçerlidir.
        yeni = self.p.kok / "araclar"
        self.p.araclar.rename(yeni)
        self.p.araclar = yeni
        ayar = json.loads((yeni / "surec_ayarlari.json").read_text(encoding="utf-8"))
        ayar["cikti_klasoru"] = "../calisma"

        def yaz():
            (yeni / "surec_ayarlari.json").write_text(json.dumps(ayar), encoding="utf-8")
        yaz()
        self.yesil()
        ayar["birimler"] = []
        yaz()
        self.betik_hatasi('"birimler"')


class Ayar(SurecTesti):
    def test_taninmayan_anahtar(self):
        self.p.ayar(ana_metn="x.md")
        self.tek_kirmizi("tanınmayan anahtar", "ana_metn", '"ana_metin" mi?')

    def test_alt_cizgili_anahtar_aciklamadir(self):
        self.p.ayar(_notum={"herhangi": 1})
        self.yesil()

    def test_birim_yoksa_not(self):
        self.p.ayar(birimler={}, bolumler={})
        self.assertIn("Ayarda birim yok", self.yesil().notlar)


class Atif(SurecTesti):
    def govde(self, metin, **ad):
        self.p.birim("Y", birim_metni("Y", metin, **ad))

    def test_tanimsiz_anahtar(self):
        self.govde(paragraf(ek="[@yok2020]"))
        s = self.tek_kirmizi("**Y:**", "atıf eşleşmesi bozuk", "yok2020")
        self.assertIn("ornek2020", s.notlar)          # atıfsız künye yalnız nottur

    def test_atif_yapilmayan_kunye_yalniz_not(self):
        iki = KUNYE + "\n- [@fazla2021] Örnek B. İkinci örnek. Örnek Dergi. 2021;1(1):1-2."
        self.govde(paragraf(), kaynakca=iki)
        self.p.ana_metin(paragraf(), kaynakca=iki)
        self.assertEqual(self.yesil().notlar.count("fazla2021"), 2)       # birimde ve ana metinde

    def test_belgelenen_atif_bicimleri(self):
        iki = KUNYE + "\n- [@ornek2021] Örnek B. İkinci örnek. Örnek Dergi. 2021;1(1):1-2."
        for ek in ("[@ornek2020] [@ornek2021]", "[@ornek2020; @ornek2021]", "[@ornek2020, s. 12; @ornek2021]", "[-@ornek2020] [@ornek2021]"):
            with self.subTest(ek=ek):
                self.govde(paragraf(ek=ek), kaynakca=iki)
                self.assertNotIn("atıf yapılmayan", self.yesil().notlar)

    def test_kose_parantezin_basinda_olmayan_anahtar(self):
        """"[bkz. @x]" atıf sayılmaz; eskiden kaynak yalnız "atıf yapılmayan" diye not ediliyor, yazım hatası görünmüyordu."""
        for yazim in ("[bkz. @ornek2020]", "(bkz. @ornek2020)", "[bkz. @yok2020]"):
            with self.subTest(yazim):
                self.p.birim("G", birim_metni("G", paragraf() + " " + cumle(20, yazim)))
                self.tek_kirmizi("**G:**", "köşeli parantezin başında", yazim.strip("[]()").split()[-1])
        self.p.birim("G", birim_metni("G", paragraf() + " " + cumle(20, "bkz. [@ornek2020] yazar@ornek2020.org https://ornek.org/@ornek2020")))
        self.yesil()

    def test_ana_metinde_kose_parantezin_basinda_olmayan_anahtar(self):
        self.p.ana_metin(paragraf() + " " + cumle(20, "[ör. @ornek2020]"))
        self.tek_kirmizi("**Ana metin:**", "köşeli parantezin başında")

    def test_coklu_atifta_tanimsiz_ikinci_anahtar(self):
        self.govde(paragraf(ek="[@ornek2020, s. 12; -@yok2021]"))
        self.tek_kirmizi("atıf eşleşmesi bozuk", "yok2021")

    def test_tanim_yalniz_birim_kaynakcasindan_okunur(self):
        t = birim_metni("Y").replace(KUNYE, "Örnek.").replace("Örnek not.", KUNYE, 1)   # künye Kaynak kontrolü'nde
        self.p.birim("Y", t)
        self.tek_kirmizi("atıf eşleşmesi bozuk", "ornek2020")

    def test_birim_kaynakcasi_basligi_yok(self):
        self.p.birim("Y", birim_metni("Y").replace("### Birim kaynakçası (Y)", "Kaynaklar"))
        s = self.p.calistir()
        self.assertEqual(s.kod, 1)
        self.assertTrue(any("Birim kaynakçası" in x and "başlığı yok" in x for x in s.kirmizi), s.kirmizi)

    def test_yinelenen_tanim(self):
        self.govde(paragraf(), kaynakca=KUNYE + "\n" + KUNYE)
        self.tek_kirmizi("birden çok kez tanımlı", "ornek2020")

    def test_anahtar_modunda_dipnot_isareti(self):
        self.govde(paragraf(ek="[@ornek2020] kelime[^y-1]"))
        self.tek_kirmizi("[^…]", "y-1")

    def test_dipnot_modunda_anahtar_isareti(self):
        self.p.dipnotlu()
        self.p.degistir(self.p.dosya("Y"), "kelime.", "kelime [@ornek2020] kelime.")
        self.p.birim("Y", self.p.oku(self.p.dosya("Y")))
        self.tek_kirmizi("[@…]", "ornek2020")

    def test_dipnot_modunda_tanimsiz_dipnot(self):
        self.p.dipnotlu()
        self.p.birim("Y", self.p.oku(self.p.dosya("Y")).replace("[^y-1]: Örnek künye. [tam metin]\n", ""))
        self.tek_kirmizi("atıf eşleşmesi bozuk", "y-1")

    def test_erisim_etiketi_metinde(self):
        for ek in ("[@ornek2020] kelime [tam metin]", "[@ornek2020, özet]"):
            with self.subTest(ek=ek):
                self.govde(paragraf(ek=ek))
                self.tek_kirmizi("erişim etiketi")

    def test_ozet_baglantisi_etiket_sayilmaz(self):
        self.govde(paragraf(ek="[@ornek2020] [Özet](#ozet)"))
        self.yesil()

    def test_ana_metinde_tanimsiz_anahtar(self):
        self.p.ana_metin(paragraf(ek="[@yok2020]"))
        self.tek_kirmizi("**Ana metin:**", "atıf eşleşmesi bozuk", "yok2020")


class Hacim(SurecTesti):
    def test_sinirlar_dahildir(self):
        n = self.yesil().kelime("Y")
        for alt, ust, yesil in ((n, n, True), (n + 1, n + 9, False), (1, n - 1, False)):
            with self.subTest(alt=alt, ust=ust):
                self.p.ayar(hacim={k: [100, 200, 3] if k != "Y" else [alt, ust, 3] for k in "GYBT"})
                if yesil:
                    self.yesil()
                else:
                    self.tek_kirmizi("**Y:**", f"hacim {n} kelime", f"{alt}–{ust}")

    def test_kelime_sayisi_atif_ve_birim_sonunu_saymaz(self):
        self.p.birim("Y", birim_metni("Y", cumle(110, "[@ornek2020]")))
        self.p.ayar(cumle={"ort_alt": 1, "ort_ust": 200, "uzun": 200})
        self.assertEqual(self.p.calistir().kelime("Y"), 110 + 3)      # + "I. Örnek başlık"

    def test_nokta_oncesi_atif_kelime_sayilmaz(self):
        # "metin [@a]." içinde atıf silinince kalan nokta ayrı kelime sayılmamalı.
        self.p.birim("Y", birim_metni("Y", paragraf(6, 35, "").replace("kelime.", "kelime [@ornek2020].")))
        self.p.ayar(cumle={"ort_alt": 15, "ort_ust": 35, "uzun": 35}, hacim={k: [100, 300, 3] for k in "GYBT"})
        self.assertEqual(self.yesil().kelime("Y"), 6 * 35 + 3)

    def test_atif_siniri(self):
        uc = "\n".join(KUNYE.replace("2020]", f"{y}]") for y in (2020, 2021, 2022))
        self.p.birim("Y", birim_metni("Y", paragraf(ek="[@ornek2020; @ornek2021; @ornek2022]"), kaynakca=uc))
        self.yesil()
        self.p.ayar(hacim={k: [100, 200, 2] for k in "GYBT"})
        self.tek_kirmizi("**Y:**", "3 kaynak; üst sınır 2")

    def test_siniri_olmayan_birim(self):
        self.p.ayar(hacim={"G": [100, 200, 3]})
        self.tek_kirmizi("**Y:**", "hacim sınırı yok")

    def test_ana_metinde_bolum_ust_siniri(self):
        self.p.ana_metin(paragraf(30))
        self.tek_kirmizi("**Giriş:**", "bölüm üst sınırı 200")


class Kilavuz(SurecTesti):
    """hacim null iken sınırlar yazim_kilavuzu.md § 6.2 tablosundan okunur."""

    def kilavuz(self, satirlar, once=""):
        self.p.ayar(hacim=None)
        self.p.yaz("_yonetim/yazim_kilavuzu.md", f"# Yazım kılavuzu\n\n{once}### 6.2 Hacim hedefleri\n\n"
                   f"| Birim | Hedef | Atıf üst sınırı |\n|---|---|---|\n{satirlar}\n### 6.3 Üslup\n\n| Yöntem | örnek |\n")

    def test_takma_ad_coklu_birim_ve_binlik_nokta(self):
        self.kilavuz("| Giriş, Y | 100–200 kelime | 3 |\n| **B** | 4.000–5.000 kelime | 70 |\n")
        self.assertIn("- Hacim sınırı okunan birim sayısı: 3", self.yesil().rapor)
        self.p.yaz(self.p.dosya("B"), birim_metni("B").replace("<!-- yazar", "<!-- DEVAM EDİYOR -->\n<!-- yazar"))
        self.assertIn("sınır 4000–5000", self.yesil().notlar)      # yazımı süren birimde kırmızı değil not

    def test_okunamayan_satir(self):
        for satir, neden in (("| Y | 100–200 kelime |", "3 sütun"), ("| Y | yüz kelime | 3 |", "alt ve üst"),
                             ("| Y | 100–200 kelime | üç |", "yalnız sayı")):
            with self.subTest(satir=satir):
                self.kilavuz("| Giriş | 100–200 | 3 |\n" + satir + "\n")
                s = self.p.calistir()
                self.assertEqual(s.kod, 1)
                self.assertTrue(any("Hacim tablosu" in k and neden in k for k in s.kirmizi), s.kirmizi)


class IcDil(SurecTesti):
    def test_ic_dil_kaliplari(self):
        for ek in ("K-012", "asıl yer", "karar defteri", "devir notu", "orkestratör", "çerçeve notu"):
            with self.subTest(ek=ek):
                self.p.birim("Y", birim_metni("Y", paragraf(ek="[@ornek2020] " + ek)))
                self.tek_kirmizi("**Y:**", "iç yönetim dili", ek)

    def test_birim_kodu(self):
        self.p.ayar(birimler={"G": "G_giris.md", "Y1a": "Y1a_yontem.md"}, hacim={k: [100, 200, 3] for k in ("G", "Y1a")})
        self.p.durum = {"G": ("birleştirildi", "✔"), "Y1a": ("yazımda", "—")}
        self.p.yonetim_yaz()
        self.p.yaz("bolumler/Y1a_yontem.md", birim_metni("Y1a", paragraf(ek="[@ornek2020] Y1a"), devir=False))
        self.tek_kirmizi("iç yönetim dili", "Y1a")
        self.p.ayar(ic_dil_birim_kodlari=False)
        self.yesil()

    def test_tek_harfli_kod_ve_yorum_alarm_vermez(self):
        self.p.birim("Y", birim_metni("Y", paragraf(ek="[@ornek2020] Y ve G <!-- asıl yer K-012 -->")))
        self.yesil()

    def test_ana_metinde(self):
        self.p.ana_metin(paragraf(ek="[@ornek2020] K-012"))
        self.tek_kirmizi("**Giriş:**", "iç yönetim dili")

    def test_ingilizce_ic_dil_ornegi(self):
        self.p.ayar(**{k: v for k, v in json.loads(self.p.oku("_araclar/surec_ayarlari.json"))["_ingilizce_ic_dil_ornegi"].items()
                       if not k.startswith("_")})
        for ek in ("orchestrator", "auditor", "decision log", "handoff note", "K-012"):
            with self.subTest(ek=ek):
                self.p.birim("Y", birim_metni("Y", paragraf(ek="[@ornek2020] " + ek)))
                self.tek_kirmizi("**Y:**", "iç yönetim dili", ek)

    def test_eski_kalip(self):
        self.p.birim("Y", birim_metni("Y", paragraf(ek="[@ornek2020] söz konusu")))
        self.yesil()
        self.p.ayar(eski_kalip=["söz konusu"])
        self.tek_kirmizi("eski kalıp", "söz konusu")

    def test_dipnot_metninde(self):
        # Dipnot metni de okura görünür.
        self.p.dipnotlu()
        self.p.birim("Y", self.p.oku(self.p.dosya("Y")).replace("[^y-1]: Örnek künye.", "[^y-1]: Asıl yer K-012 kaydındadır."))
        self.tek_kirmizi("**Y:**", "iç yönetim dili")

    def test_satir_sonunda_bolunen_kalip(self):
        # Satır kaydırılmış metinde "asıl⏎yer" da bulunmalı.
        self.p.birim("Y", birim_metni("Y", paragraf(ek="[@ornek2020] asıl\nyer")))
        self.tek_kirmizi("**Y:**", "iç yönetim dili")


class Cumle(SurecTesti):
    def test_uzun_cumle_esigi(self):
        self.p.birim("Y", birim_metni("Y", cumle(35, "[@ornek2020]") + " " + paragraf(5, 15, "")))
        self.yesil()
        self.p.birim("Y", birim_metni("Y", cumle(36, "[@ornek2020]") + " " + paragraf(5, 15, "")))
        self.tek_kirmizi("**Y:**", "1 cümle 35 kelimeyi aşıyor")

    def test_satir_kaydirma_olcumu_degistirmez(self):
        kaydir = re.sub(r"((?:\S+ ){7})", r"\1\n", paragraf())
        self.p.birim("Y", birim_metni("Y", kaydir))
        self.yesil()
        uzun = re.sub(r"((?:\S+ ){7})", r"\1\n", cumle(36, "[@ornek2020]") + " " + paragraf(5, 15, ""))
        self.p.birim("Y", birim_metni("Y", uzun))
        self.tek_kirmizi("1 cümle 35 kelimeyi aşıyor")

    def test_ortalama(self):
        for uzunluk, adet in ((14, 9), (26, 5)):
            with self.subTest(uzunluk=uzunluk):
                self.p.birim("Y", birim_metni("Y", paragraf(adet, uzunluk)))
                self.tek_kirmizi("**Y:**", "ortalama cümle", f"{uzunluk}.0", "15–25")

    def test_kisaltma_cumleyi_bolmez(self):
        """Kısaltmalı 36 kelimelik cümle tek cümle sayılırsa uzun çıkar; noktadan bölünürse çıkmaz."""
        for kis in ("Dr. Ek vb. kelime bkz. s. 12", "e.g. x i.e. y et al. z"):
            with self.subTest(kis=kis):
                c = " ".join([cumle(17)[:-1], "[@ornek2020]", kis, cumle(36 - 17 - len(kis.split()))])
                self.p.birim("Y", birim_metni("Y", c + " " + paragraf(5, 15, "")))
                self.tek_kirmizi("**Y:**", "1 cümle 35 kelimeyi aşıyor")

    def test_ana_metinde_uzun_cumle(self):
        self.p.ana_metin(cumle(36, "[@ornek2020]") + " " + paragraf(5, 15, ""))
        self.tek_kirmizi("**Giriş:**", "35 kelimeyi aşıyor")


class PDegeri(SurecTesti):
    def test_p_degeri_cumleyi_kisaltmaz(self):
        uzun = "Fark anlamlıydı (p<0,05) " + "kelime " * 45 + "ve örneklem büyüktü (n>100)."
        self.p.birim("Y", birim_metni("Y", paragraf() + "\n\n" + uzun))
        self.p.ayar(hacim={k: [100, 300, 3] for k in "GYBT"}, cumle={"ort_alt": 10, "ort_ust": 60, "uzun": 35})
        self.tek_kirmizi("**Y:**", "35 kelimeyi aşıyor")


class YerTutucu(SurecTesti):
    def test_uc_yerde_de_bulunur(self):
        for yol in ("bolumler/Y_yontem.md", "Ana metin.md", "_yonetim/proje_tanimi.md"):
            with self.subTest(yol=yol):
                eski = self.p.oku(yol) if (self.p.ck / yol).exists() else ""
                self.p.yaz(yol, eski + "\nÖrnek {{BASLIK}} satırı\n")
                if yol.startswith("bolumler"):
                    self.p.birim("Y", self.p.oku(yol))
                self.tek_kirmizi("doldurulmamış yer tutucu", f"{yol}:{len(eski.splitlines()) + 2}")
                self.p.yaz(yol, eski)
                if yol.startswith("bolumler"):
                    self.p.birim("Y", eski)

    def test_yorumdaki_yer_tutucu_alarm_vermez(self):
        self.p.yaz("_yonetim/proje_tanimi.md", "# Örnek\n\n<!-- örnek:\n{{BASLIK}} -->\n")
        self.yesil()


class KararDefteri(SurecTesti):
    def test_yinelenen_numara(self):
        self.p.kararlar.append("### K-002 — Başka karar")
        self.p.yonetim_yaz()
        self.tek_kirmizi("aynı karar numarası", "K-002")

    def test_ek_kayit_yinelenme_sayilmaz(self):
        self.p.kararlar.append("### K-002 eki: örnek")
        self.p.yonetim_yaz()
        self.yesil()

    def test_kabul_kaydi_yok(self):
        self.p.kararlar.pop()
        self.p.yonetim_yaz()
        self.tek_kirmizi("**Y:**", "Y kabul", "bulunamadı")

    def test_yorumdaki_kabul_kaydi_sayilmaz(self):
        self.p.kararlar[-1] = "<!-- ### K-003 — Y kabul: örnek -->"
        self.p.yonetim_yaz()
        self.tek_kirmizi("**Y:**", "bulunamadı")

    def test_baska_kodun_kabulu_sayilmaz(self):
        # "HY kabul" kaydı Y birimi için geçerli değildir.
        self.p.kararlar[-1] = "### K-003 — HY kabul: başka birim"
        self.p.yonetim_yaz()
        self.tek_kirmizi("**Y:**", "bulunamadı")

    def test_kabul_edilmedi_kaydi_kabul_sayilmaz(self):
        for kayit in ("Y kabul edilmedi: iki kritik bulgu açık", "Y kabul edilemez"):
            with self.subTest(kayit):
                self.p.kararlar[-1] = f"### K-003 — {kayit}"
                self.p.yonetim_yaz()
                self.tek_kirmizi("**Y:**", "bulunamadı")

    def test_kabuluyle_yazilan_kayit(self):
        # Gerçek bir defterdeki yazım: karar, birimin kabulüyle birlikte kaydedilmiş.
        for kayit in ("Örneklem — Y kabulüyle", "Örneklem (Y kabulüyle; öneri benimsendi)"):
            with self.subTest(kayit):
                self.p.kararlar[-1] = f"### K-003 — {kayit}"
                self.p.yonetim_yaz()
                self.yesil()

    def test_reddedilen_kabul_sayilmaz(self):
        for kayit in ("Y kabulü reddedildi", "Y kabulüne itiraz", "Y kabulüyle ilgili itiraz"):
            with self.subTest(kayit):
                self.p.kararlar[-1] = f"### K-003 — {kayit}"
                self.p.yonetim_yaz()
                self.tek_kirmizi("**Y:**", "bulunamadı")
        self.p.kararlar[-1] = "### K-003 — Y'nin durumu\n\nY kabul edilsin mi diye soruldu."     # başlık dışında anılması kabul değildir
        self.p.yonetim_yaz()
        self.tek_kirmizi("**Y:**", "bulunamadı")


class Raporlar(SurecTesti):
    def test_kabul_edilende_rapor_eksik(self):
        (self.p.den / "Y_alan_tur1.md").unlink()
        self.tek_kirmizi("**Y:**", "denetim raporu eksik", "Y_alan_tur*.md: 0")

    def test_yarim_rapor(self):
        self.p.raporla("Y", 1, ("alan",), son="yarıda kaldı")
        self.tek_kirmizi("**Y:**", "rapor yarım", "Y_alan_tur1.md")

    def test_isaret_son_satirda_olmali(self):
        self.p.raporla("Y", 1, ("alan",), son=BITIS + "\nardından metin")
        self.tek_kirmizi("rapor yarım")
        self.p.raporla("Y", 1, ("alan",), son=BITIS + "\n\n  \n")      # sondaki boş satırlar sorun değil
        self.yesil()

    def revizyon(self, kayit="## Y, tur 2 (02.01.2026 10:00)\n1. Örnek.\n"):
        self.p.durum_ver("Y", "revizyonda (tur 2)")
        self.p.raporla("Y", 2)
        self.p.yaz("_yonetim/denetim/revizyon_kararlari.md", "# Orkestratörün revizyon kararları\n\n" + kayit)

    def test_revizyonda_temiz(self):
        self.revizyon()
        self.yesil()

    def test_revizyonda_o_turun_raporu_yok(self):
        self.revizyon()
        (self.p.den / "Y_kaynak_tur2.md").unlink()          # tur 1 raporu duruyor; yetmez
        self.tek_kirmizi("**Y:**", "Y_kaynak_tur2.md")

    def test_revizyonda_yarim_rapor(self):
        self.revizyon()
        self.p.raporla("Y", 2, ("kaynak",), son="yarıda")
        self.tek_kirmizi("rapor yarım", "Y_kaynak_tur2.md")

    def test_revizyon_mesaji_kayitsiz(self):
        for kayit in ("", "## Y, tur 1\n", "## Y, tur 20\n", "## G, tur 2\n", "## Y1, tur 2\n", "<!--\n## Y, tur 2\n-->\n"):
            with self.subTest(kayit=kayit):
                self.revizyon(kayit)
                self.tek_kirmizi("**Y:**", "revizyon mesajı kayıtsız")

    def test_denetimde_eksik_rapor_yalniz_not(self):
        self.p.durum_ver("Y", "denetimde (tur 2)")
        self.p.raporla("Y", 2, ("kaynak",))
        self.assertIn("Y_alan_tur2.md", self.yesil().notlar)


class DurumIzleri(SurecTesti):
    def test_teslimden_sonra_devam_ediyor(self):
        self.p.durum_ver("Y", "teslim edildi")
        self.yesil()
        self.p.birim("Y", "<!-- DEVAM EDİYOR -->\n" + birim_metni("Y"))
        self.tek_kirmizi("**Y:**", "DEVAM EDİYOR")

    def test_yazimda_devam_ediyor_alarm_vermez(self):
        self.p.durum_ver("Y", "yazımda")
        self.p.birim("Y", "<!-- DEVAM EDİYOR -->\n" + birim_metni("Y"))
        self.assertNotIn("teslim edilmiş görünüyor", self.yesil().notlar)

    def test_teslimde_devir_notu_yok(self):
        self.p.durum_ver("Y", "teslim edildi")
        self.p.birim("Y", birim_metni("Y", devir=False))
        self.tek_kirmizi("**Y:**", "devir notu kısmı yok")

    def test_teslim_edilmis_gorunen_birim_not(self):
        self.p.durum_ver("Y", "yazımda")
        self.assertIn("Y: teslim edilmiş görünüyor", self.yesil().notlar)

    def test_yazimi_suren_birimin_olculeri_kirmizi_degil_not(self):
        # Yarım birimin hacmi ve atıfları doğal olarak eksiktir; kırmızı olsaydı devralmayı durdururdu.
        yarim = "<!-- yazar: Y-yazar-1 · 01.01.2026 -->\n<!-- DEVAM EDİYOR -->\n\nKısa bir başlangıç [@olmayan2020].\n"
        self.p.durum_ver("Y", "yazımda")
        self.p.birim("Y", yarim, arsiv=False)
        s = self.yesil()
        for soz in ("Y: yazım sürüyor", "hacim", "atıf eşleşmesi", "ortalama cümle"):
            self.assertIn(soz, s.notlar)
        self.p.birim("Y", yarim.replace("<!-- DEVAM EDİYOR -->\n", ""), arsiv=False)
        self.assertIn("hacim", "".join(self.p.calistir().kirmizi))      # not yoksa ölçüler yine kırmızı
        self.p.birim("Y", "<!-- yazar: Y-yazar-2 · 02.01.2026 -->\n" + yarim, arsiv=False)
        self.tek_kirmizi("iki sürüm izi", "2 yazar işareti")

    def test_teslim_edilen_birimin_olculeri_kirmizi_kalir(self):
        self.p.durum_ver("Y", "yazımda")
        self.p.birim("Y", birim_metni("Y", govde="Kısa metin [@a2020].", kaynakca="- [@a2020] Örnek künye. [özet]"), arsiv=False)
        self.assertIn("hacim", "".join(self.p.calistir().kirmizi))

    def test_yazimi_suren_birimde_kural_ihlali_kirmizi_kalir(self):
        # Yalnız eksiklikler nota döner; yanlış atıf türü, iç yönetim dili ve üst sınır aşımı yazım sürerken de kırmızıdır.
        self.p.durum_ver("Y", "yazımda")
        bas = "<!-- yazar: Y-yazar-1 · 01.01.2026 -->\n<!-- DEVAM EDİYOR -->\n\n"
        for govde, soz in (("Kısa metin [@ornek2020] [^g-1].\n", "dipnot işareti"), ("Kısa metin K-012.\n", "iç yönetim dili"),
                           (paragraf(adet=30) + "\n", "hacim")):
            with self.subTest(soz):
                self.p.birim("Y", bas + govde, arsiv=False)
                self.tek_kirmizi("**Y:**", soz)

    def test_iskeleti_yazilmis_yarim_birim_yesil(self):
        # Argüman iskeleti devir notundadır; içindeki birim kodu ve karar numarası devralmayı durdurmamalı.
        self.p.durum_ver("Y", "yazımda")
        self.p.birim("Y", "<!-- yazar: Y-yazar-1 · 01.01.2026 -->\n<!-- DEVAM EDİYOR -->\n\n### I. Başlık\n\nİlk cümle yazıldı [@ornek2020].\n\n"
                     "### II. Başlık <!-- DEVAM EDİYOR: K-012'ye göre daraltılacak -->\n\n### Orkestratöre devir notu (Y)\n\n"
                     "#### Argüman iskeleti\n\n- II: iddia → K-012, asıl yer G → karşı görüş → sonuç\n", arsiv=False)
        self.assertNotIn("teslim edilmiş görünüyor", self.yesil().notlar)

    def test_basharf_noktasi_cumle_bolmez(self):
        self.p.birim("Y", birim_metni("Y", govde=paragraf() + " Bu görüşü ilk kez É. Örnekoğlu ayrıntılı biçimde savunmuştur."))
        self.yesil()

    def test_metindeki_devam_ediyor_sozu_not_sayilmaz(self):
        self.p.durum_ver("Y", "yazımda")
        self.p.birim("Y", birim_metni("Y", govde="Afişte DEVAM EDİYOR yazıyordu [@ornek2020]."), arsiv=False)
        self.assertIn("hacim", "".join(self.p.calistir().kirmizi))

    def test_bos_devir_notu_teslim_sayilmaz(self):
        bos = birim_metni("Y", devir=False) + "\n### Orkestratöre devir notu (Y)\n\n<!-- doldurulacak -->\n"
        self.p.birim("Y", bos)
        self.p.durum_ver("Y", "yazımda")
        self.assertNotIn("teslim edilmiş görünüyor", self.yesil().notlar)
        self.p.durum_ver("Y", "teslim edildi")
        self.tek_kirmizi("**Y:**", "devir notu kısmı yok")

    def test_ozet_dosyasi_devir_notu_istemez(self):
        self.p.ayar(birimler={"G": "G_giris.md", "Y": "Oz_abstract.md"}, hacim={"G": [100, 200, 3], "Y": [0, 400, 0]})
        self.p.durum = {"G": ("birleştirildi", "✔"), "Y": ("teslim edildi", "—")}
        self.p.yonetim_yaz()
        oz = "<!-- yazar: Oz-yazar-1 · 01.01.2026 -->\n## Özet\n\n%s\n\n## Anahtar Kelimeler\n\nbir, iki\n"
        self.p.birim("Y", oz % paragraf(ek=""), arsiv=False)
        self.yesil()
        self.p.birim("Y", oz % "", arsiv=False)
        self.assertIn("başlığı boş", "".join(self.p.calistir().kirmizi))

    def test_ozet_dosyasindaki_cevap_tablosu_sayilmaz(self):
        birimler = json.loads(self.p.oku("_araclar/surec_ayarlari.json"))["birimler"]
        self.p.ayar(birimler=dict(birimler, OZ="Oz_abstract.md"), hacim=dict({k: [100, 200, 3] for k in "GYBT"}, OZ=[0, 200, 0]))
        oz = "## Özet\n\n" + paragraf(ek="") + "\n\n## Anahtar Kelimeler\n\nbir, iki\n"
        self.p.birim("OZ", oz, arsiv=False)
        self.p.durum_ver("OZ", "teslim edildi")
        n = self.yesil().kelime("OZ")
        self.p.birim("OZ", oz + "\n#### Denetim cevapları (tur 1)\n\n| Kod | Karar |\n|---|---|\n| KD-1 | " + cumle(150) + " |\n", arsiv=False)
        self.assertEqual(self.yesil().kelime("OZ"), n)

    def test_iki_surum_izi(self):
        t = birim_metni("Y")
        for ad, metin, soz in (("yazar", "<!-- yazar: baska · 02.01.2026 -->\n" + t, "2 yazar işareti"),
                               ("devir", t + "\n### Devir notu (Y)\n\nÖrnek.\n", "2 devir notu başlığı"),
                               ("başlık", t.replace("### Birim", "### I. Örnek başlık\n\n### Birim"), "yinelenen başlık")):
            with self.subTest(ad=ad):
                self.p.birim("Y", metin)
                self.tek_kirmizi("**Y:**", "iki sürüm izi", soz)

    def test_kabulden_sonra_degisen_dosya(self):
        self.p.birim("Y", birim_metni("Y") + "\nek\n", arsiv=False)
        self.tek_kirmizi("**Y:**", "kabulden sonra değişmiş", "Y_kabul_2026-01-02.md")

    def test_en_yeni_arsivle_karsilastirilir(self):
        self.p.yaz("bolumler/_arsiv/Y_kabul_2025-12-30.md", "eski sürüm")
        self.yesil()
        self.p.yaz("bolumler/_arsiv/Y_kabul_2026-01-10.md", "yeni sürüm")
        self.tek_kirmizi("Y_kabul_2026-01-10.md")


class Ilerleme(SurecTesti):
    def test_giris_satiri_yok(self):
        del self.p.durum["G"]
        self.p.yonetim_yaz()
        s = self.p.calistir()
        self.assertEqual(s.kod, 1)
        self.assertTrue(any("Giriş satırı yok" in k for k in s.kirmizi), s.kirmizi)

    def test_planlanmamis_birim_not(self):
        del self.p.durum["T"]
        self.p.yonetim_yaz()
        self.assertRegex(self.yesil().notlar, r"Planlanmamış birimler.*: T")

    def test_dosya_var_satir_yok(self):
        del self.p.durum["T"]
        self.p.yonetim_yaz()
        self.p.yaz(self.p.dosya("T"), birim_metni("T"))
        self.tek_kirmizi("**T:**", "satır yok")

    def test_teslim_edildi_ama_dosya_yok(self):
        self.p.durum_ver("B", "teslim edildi")
        self.tek_kirmizi("**B:**", "dosya yok")

    def test_bekliyor_ama_dosya_var(self):
        self.p.yaz(self.p.dosya("T"), birim_metni("T"))
        self.tek_kirmizi("**T:**", "'bekliyor' ama dosya var")

    def test_kabul_sutunu_isaretsiz(self):
        self.p.durum_ver("Y", "kabul edildi", "—")
        self.tek_kirmizi("**Y:**", "kabul sütunu işaretsiz")

    def test_yazilan_kelime_ve_atif_sayisi(self):
        n = self.yesil().kelime("Y")
        pay = int(n * 0.03)
        self.p.durum_ver("Y", f"kabul edildi — {n + pay} kelime, 1 kaynak", "✔")
        self.yesil()
        self.p.durum_ver("Y", f"kabul edildi — {n + pay + 1} kelime, 1 kaynak", "✔")
        self.tek_kirmizi("**Y:**", f"ilerleme {n + pay + 1}, dosya {n}")
        self.p.durum_ver("Y", f"kabul edildi — {n} kelime, 2 kaynak", "✔")
        self.tek_kirmizi("**Y:**", "atıf: ilerleme 2, dosya 1")

    def test_sutun_eksik(self):
        self.p.degistir("_yonetim/ilerleme.md", "| T | Örnek | bekliyor | — | `calisma/bolumler/T.md` | 1 | — | 02.01.2026 |", "| T | Örnek | bekliyor |")
        self.tek_kirmizi("**T:**", "sütun sayısı")

    def test_birim_tablosu_basligi_yok(self):
        self.p.degistir("_yonetim/ilerleme.md", "## 1. İş birimleri", "## 1. Birimler")
        s = self.tek_kirmizi("**ilerleme.md:**", "başlığı yok")
        self.assertIn("durum denetimleri yapılmadı", s.atlanan)


class AnaMetin(SurecTesti):
    def test_baslangic_basligi_yok(self):
        self.p.degistir("Ana metin.md", "## Giriş", "## Girişim")
        self.tek_kirmizi("**Ana metin:**", '"## Giriş" başlığı yok')

    def test_bitis_basligi_yok(self):
        self.p.degistir("Ana metin.md", "## Kaynaklar", "## Kaynaklarımız")
        s = self.p.calistir()
        self.assertEqual(s.kod, 1)
        self.assertTrue(any('"## Kaynaklar" başlığı yok' in k for k in s.kirmizi), s.kirmizi)
        self.assertIn("atıf eşleşmesi denetlenmedi", s.atlanan)

    def test_dosya_yok(self):
        (self.p.ck / "Ana metin.md").unlink()
        self.tek_kirmizi("**Ana metin:**", "birleştirilmiş")
        self.p.durum_ver("G", "kabul edildi", "✔")
        self.assertIn("Ana metin: dosya bulunamadı", self.yesil().notlar)

    def test_birlestirilmis_bolumun_surec_raporu(self):
        self.p.ayar(surec_raporu={"Giriş": "Giris", "Yöntem": "Yontem"})     # Yöntem henüz ana metinde yok
        self.tek_kirmizi("**Giriş:**", "surec_denetimi_Giris.md yok")
        self.p.yaz("_yonetim/denetim/surec_denetimi_Giris.md", "# Örnek\n\n" + BITIS + "\n")
        self.yesil()

    def test_on_eki_ayni_olan_bolumler_karismaz(self):
        # "## Bölüm 10 …" başlığı "Bölüm 1" sayılmamalı.
        self.p.ayar(bolumler={"Giriş": ["G"], "Bölüm 1": ["Y"], "Bölüm 10": ["B"]}, surec_raporu={"Bölüm 10": "B10"})
        self.p.ana_metin(paragraf(), f"## Bölüm 10 — Örnek\n\n{paragraf()}\n\n")
        self.tek_kirmizi("**Bölüm 10:**", "surec_denetimi_B10.md yok")


class DevirNotu(SurecTesti):
    def devir(self, tarih="02.01.2026 10:00", karar="K-003"):
        self.p.yaz("_yonetim/devir_notu.md", f"# Devir notu\n\n**Dayandığı `ilerleme.md` güncellemesi:** {tarih}. Örnek.\n\n"
                                             f"- Son karar: {karar}. Açık işler: yok\n")

    def test_guncel(self):
        self.devir()
        self.assertNotIn("Devir notu", self.yesil().notlar)

    def test_eskiyse_not(self):
        for tarih in ("02.01.2026 09:59", "2026-01-01 23:00"):
            with self.subTest(tarih=tarih):
                self.devir(tarih)
                self.assertIn("Devir notu eski", self.yesil().notlar)

    def test_son_karar_farkli(self):
        self.devir(karar="K-002")
        self.tek_kirmizi("**Devir notu:**", "K-002", "K-003")


class CerceveNotu(SurecTesti):
    def setUp(self):
        super().setUp()
        self.p.yaz("_yonetim/cerceve_notu.md", "# Çerçeve notu\n\nÖrnek kavramsal çerçeve.\n")

    def test_rapor_yok_yalniz_not(self):
        self.assertIn("Çerçeve notu dolu, denetim raporu henüz yok", self.yesil().notlar)

    def test_onaya_sunulmus(self):
        self.p.yonetim_yaz(onay="Giriş ve çerçeve notu onayı bekleniyor.")
        self.tek_kirmizi("**Çerçeve notu:**", "onaya sunulmuş")
        self.p.raporla("CN", 1)
        self.yesil()

    def test_yarim_rapor_yok_sayilir(self):
        self.p.yonetim_yaz(onay="Çerçeve notu onayı bekleniyor.")
        self.p.raporla("CN", 1, son="yarıda kaldı")
        self.tek_kirmizi("**Çerçeve notu:**", "yarım", "CN_alan_tur1.md")

    def test_onaya_ikinci_paragrafta_sunulmus(self):
        # §3'ün bütünü okunur; onay satırı boş satırdan sonraki listede de olabilir.
        self.p.yonetim_yaz(onay="02.01.2026: onay istendi.\n\n- Giriş\n- Çerçeve notu")
        self.tek_kirmizi("**Çerçeve notu:**", "onaya sunulmuş")

    def test_onaylanmis(self):
        self.p.kararlar.append("### K-004 — Çerçeve notu onaylandı")
        self.p.yonetim_yaz()
        self.tek_kirmizi("**Çerçeve notu:**", "onaylandı")

    def test_yalniz_baslik_bos_sayilir(self):
        self.p.yaz("_yonetim/cerceve_notu.md", "# Çerçeve notu\n\n> Plan onayından sonra doldurulur.\n\n<!-- örnek -->\n")
        self.assertNotIn("Çerçeve notu", self.yesil().notlar)


class IskeletUyumu(SurecTesti):
    """references/iskeletler dosyaları kopyalanıp doldurulunca betik onları okuyabiliyor mu?"""

    DEGERLER = {"TARIH_SAAT": "02.01.2026 10:00", "ILERLEME_SAATI": "02.01.2026 10:00", "SON_KARAR": "003", "CK": "calisma",
                "GIRIS_HACIM": "100–200", "GIRIS_ATIF": "3"}

    def setUp(self):
        super().setUp()
        shutil.rmtree(str(self.p.ck / "_yonetim"))
        self.p.den.mkdir(parents=True)
        self.p.ayar(hacim=None)

    def iskelet(self, ad, hedef=None, doldur=True, **ek):
        t = (ISKELETLER / ad).read_text(encoding="utf-8")
        if doldur:
            d = dict(self.DEGERLER, **ek)
            t = re.sub(r"\{\{([^{}]+)\}\}", lambda m: d.get(m.group(1), "örnek"), t)
        self.p.yaz("_yonetim/" + (hedef or ad), t)

    def kur(self, **ek):
        for ad in ("proje_tanimi.md", "yazim_kilavuzu.md", "ilerleme.md", "karar_defteri.md", "kaynak_kaydi.md", "orkestrator_promptu.md"):
            self.iskelet(ad, **ek)
        self.iskelet("revizyon_kararlari.md", "denetim/revizyon_kararlari.md")

    def birimsiz(self):
        for ad in ("bolumler", "Ana metin.md"):
            y = self.p.ck / ad
            shutil.rmtree(str(y)) if y.is_dir() else y.unlink()

    def satir_ekle(self, kod, **degerler):
        """İş birimleri tablosuna, sütunları iskeletin kendi başlık satırından bularak satır yazar."""
        t = self.p.oku("_yonetim/ilerleme.md")
        baslik = re.search(r"^\| Birim \|.*Durum.*$", t, re.M).group(0)
        sutun = [x.strip() for x in baslik.strip("|").split("|")]
        self.assertLessEqual(set(degerler), set(sutun))
        satir = "| " + " | ".join(kod if s == "Birim" else degerler.get(s, "—") for s in sutun) + " |\n"
        t = re.sub(rf"^\| {kod} \|.*\n", "", t, flags=re.M)
        ayrac = re.search(r"^\| Birim \|.*\n\|[-|]+\|\n", t, re.M)
        self.p.yaz("_yonetim/ilerleme.md", t[:ayrac.end()] + satir + t[ayrac.end():])

    def test_kurulum_ani(self):
        self.birimsiz()
        self.kur()
        self.p.ayar(birimler={}, bolumler={})
        s = self.yesil()
        self.assertIn("Ayarda birim yok", s.notlar)
        self.assertIn("- Bekleyen onay noktası: Yok.", s.rapor)

    def test_plandan_onceki_hacim_satiri_hata_sayilmaz(self):
        # SKILL.md adım 4: plana bağlı alanlarda "plan onayından sonra" notu kalır.
        self.birimsiz()
        self.kur()
        self.p.degistir("_yonetim/yazim_kilavuzu.md", "| Giriş | 100–200 kelime | 3 |", "| Giriş | plan onayından sonra | plan onayından sonra |")
        self.p.ayar(birimler={}, bolumler={})
        self.yesil()

    def test_plan_onayindan_sonra(self):
        self.birimsiz()
        self.kur()
        s = self.yesil()
        self.assertIn("- Hacim sınırı okunan birim sayısı: 1", s.rapor)
        self.assertRegex(s.notlar, r"Planlanmamış birimler.*: Y, B, T")

    def test_doldurulmamis_iskelet_kirmizi(self):
        self.birimsiz()
        for ad in ("proje_tanimi.md", "ilerleme.md", "devir_notu.md", "kaynak_kaydi.md", "orkestrator_promptu.md", "yazim_kilavuzu.md"):
            with self.subTest(ad=ad):
                self.kur()
                self.iskelet(ad, doldur=False)
                s = self.p.calistir()
                self.assertEqual(s.kod, 1)
                self.assertTrue(any("yer tutucu" in k and ad in k for k in s.kirmizi), s.kirmizi)
                (self.p.ck / "_yonetim" / ad).unlink()

    def kabul_edilmis(self):
        self.kur()
        for kod in "GY":
            self.p.raporla(kod, 1)
        self.p.degistir("_yonetim/yazim_kilavuzu.md", "| Giriş | 100–200 kelime | 3 |", "| Giriş, Y | 100–200 kelime | 3 |")
        self.satir_ekle("G", Durum="birleştirildi", Kabul="✔")
        self.satir_ekle("Y", Durum="kabul edildi", Kabul="✔")

    def test_kabul_kaydi_iskelet_ornegi_sayilmaz(self):
        self.kabul_edilmis()
        s = self.p.calistir()
        self.assertEqual((s.kod, len(s.kirmizi)), (1, 2), s.kirmizi)
        self.assertTrue(all("karar defterinde" in k for k in s.kirmizi), s.kirmizi)

    def test_dolu_proje_temiz(self):
        self.kabul_edilmis()
        t = self.p.oku("_yonetim/karar_defteri.md")
        self.p.yaz("_yonetim/karar_defteri.md", t.replace("## D. ", "### K-002 — G kabul: örnek\n- **Karar:** örnek\n\n"
                                                                    "### K-003 — Y kabul: örnek\n- **Karar:** örnek\n\n## D. ", 1))
        self.iskelet("devir_notu.md")
        s = self.yesil()
        self.assertIn("- Son karar numarası: K-003", s.rapor)
        self.assertNotIn("Devir notu", s.notlar)

    def test_devir_notu_iskeleti_okunur(self):
        self.birimsiz()
        self.kur()
        self.iskelet("devir_notu.md", ILERLEME_SAATI="01.01.2026 09:00")
        self.assertIn("Devir notu eski", self.yesil().notlar)
        t = self.p.oku("_yonetim/karar_defteri.md")
        self.p.yaz("_yonetim/karar_defteri.md", t + "\n### K-004 — Örnek\n")
        self.tek_kirmizi("**Devir notu:**", "K-003", "K-004")

    def test_revizyon_kaydi_iskeletin_biciminde(self):
        self.kabul_edilmis()
        self.satir_ekle("Y", Durum="revizyonda (tur 1)")
        self.p.degistir("_yonetim/karar_defteri.md", "## D. ", "### K-002 — G kabul: örnek\n\n## D. ")
        self.tek_kirmizi("**Y:**", "revizyon mesajı kayıtsız")          # iskeletteki örnek yorumdadır
        t = self.p.oku("_yonetim/denetim/revizyon_kararlari.md")
        self.p.yaz("_yonetim/denetim/revizyon_kararlari.md", t + "\n## Y, tur 1 (02.01.2026 10:00)\n1. Kritikler: hepsi.\n")
        self.yesil()

    def test_protokolden_aynen_kopyalanan_kisimlar_alarm_vermez(self):
        # orkestrator_promptu.md ve yazim_kilavuzu.md § 1, protokolden aynen kopyalanarak doldurulur.
        self.birimsiz()
        self.kur()
        t = PROTOKOL.read_text(encoding="utf-8")
        self.p.yaz("_yonetim/orkestrator_promptu.md", self.p.oku("_yonetim/orkestrator_promptu.md") + t)
        a = re.search(r"^## § A\. .*?(?=^## § D\. )", t, re.M | re.S).group(0)      # § A–§ C
        self.p.degistir("_yonetim/yazim_kilavuzu.md", "## 2. Birim", a + "\n## 2. Birim")
        self.yesil()

    def test_politikalar_proje_taniminda_alarm_vermez(self):
        # Aşama 0 prompta alınmaz; politikalar proje tanımına aynen kopyalanır.
        self.birimsiz()
        self.kur()
        t = PROTOKOL.read_text(encoding="utf-8")
        politika = t.split("**Varsayılan politikalar**", 1)[1].split("\n\n", 1)[0].split("\n", 1)[1]
        self.p.yaz("_yonetim/proje_tanimi.md", self.p.oku("_yonetim/proje_tanimi.md") + "\n" + politika + "\n")
        self.yesil()

    def test_kilavuzun_baska_tablosu_hacim_tablosu_sanilmaz(self):
        # İskeletin 3. satırı "### 6.2 Hacim hedefleri" sözünü taşır; tablo yalnız o adlı başlığın altında aranmalı.
        self.birimsiz()
        self.kur(DOSYA_ADLARI="\n\n| Birim | Dosya |\n|---|---|\n| G | `G_giris.md` |\n")
        self.yesil()



class RaporYazimi(SurecTesti):
    def test_sembolik_bagin_hedefi_degismez(self):
        ana = self.p.oku("Ana metin.md")
        for kod, boz in ((0, lambda: None), (2, lambda: (self.p.araclar / "surec_ayarlari.json").write_text("{", encoding="utf-8"))):
            with self.subTest(kod=kod):
                r = self.p.den / "surec_durumu.md"
                if r.exists() or r.is_symlink():
                    r.unlink()
                r.symlink_to(self.p.ck / "Ana metin.md")
                boz()
                self.assertEqual(self.p.calistir().kod, kod)
                self.assertEqual(self.p.oku("Ana metin.md"), ana)
                self.assertFalse(r.is_symlink())


if __name__ == "__main__":
    unittest.main()
