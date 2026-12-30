"""Şablonların içindeki Python betiklerini (kayıtları bölme, eleme birleştirme, PRISMA sayımı, örneklem seçimi) örnek veriyle sınar.

Betikler ayrı dosya değildir; testler onları şablonun kod bloklarından okur. Çalıştırma: python3 -m unittest discover testler
"""
import csv
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
KOK = pathlib.Path(os.environ.get("HAKEMLI_DEPO") or pathlib.Path(__file__).resolve().parent.parent / "hakemli").resolve()
SABLON = KOK / "references" / "sablonlar"


def bloklar(ad):
    return re.findall(r"(?ms)^```python\n(.*?)^```", (SABLON / ad).read_text(encoding="utf-8"))


# Betik, ilk satırındaki çalıştırma komutunda geçen adla bulunur.
_TARAMA = {re.search(r"-I (\w+)\.py", b).group(1): b for b in bloklar("sistematik_tarama.md")}
UZLASTIR, PRISMA = _TARAMA["uzlastir"], _TARAMA["prisma_say"]
PARCALA = _TARAMA.get("parcala", "raise SystemExit('parcala.py şablonda yok')")
(SECIM,) = bloklar("orneklem_denetcisi.md")


class Ortam(unittest.TestCase):
    def setUp(self):
        self._gecici = tempfile.TemporaryDirectory()
        self.addCleanup(self._gecici.cleanup)
        self.k = pathlib.Path(self._gecici.name)

    def calistir(self, kod, *arg):
        betik = self.k / "_betik.py"
        betik.write_text(kod, encoding="utf-8")
        s = subprocess.run([sys.executable, "-I", "-B", str(betik), *arg], cwd=self.k, capture_output=True, encoding="utf-8")
        self.assertNotIn("Traceback", s.stderr)
        return s.returncode, s.stdout + s.stderr

    def yaz(self, ad, baslik, satirlar):
        with open(self.k / ad, "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows([baslik, *satirlar])

    def oku(self, ad):
        with open(self.k / ad, encoding="utf-8", newline="") as f:
            return {s["kayit_id"]: s for s in csv.DictReader(f)}


class Uzlastir(Ortam):
    BAS = ["kayit_id", "karar", "gerekce"]

    def iki(self, asama, a, b):
        self.yaz(f"eleme_{asama}_A.csv", self.BAS, [(k, v, "") for k, v in a.items()])
        self.yaz(f"eleme_{asama}_B.csv", self.BAS, [(k, v, "") for k, v in b.items()])

    def test_uyusanlar_gecer_uyusmayan_sorulur(self):
        self.iki("baslik_ozet", {"1": "dahil", "2": "dışla", "3": "dahil", "4": "dışla"},
                 {"1": "dahil", "2": "dışla", "3": "dışla", "4": "dışla"})
        kod, cikti = self.calistir(UZLASTIR, "baslik_ozet")
        self.assertEqual(kod, 1)
        self.assertIn("Karara bağlanacak 1 kayıt: 3", cikti)
        self.assertIn("uyuşma: %75.0", cikti)
        self.assertIn("kappa: 0.50", cikti)  # po = 0,75; pe = 0,5·0,25 + 0,5·0,75 = 0,5
        self.assertEqual({k: s["uzlasma"] for k, s in self.oku("eleme_baslik_ozet.csv").items()},
                         {"1": "dahil", "2": "dışla", "3": "", "4": "dışla"})
        self.yaz("eleme_baslik_ozet_uzlasma.csv", self.BAS, [("3", "dahil", "tasarım uygun")])
        kod, cikti = self.calistir(UZLASTIR, "baslik_ozet")
        self.assertEqual(kod, 0, cikti)
        self.assertEqual(self.oku("eleme_baslik_ozet.csv")["3"]["uzlasma"], "dahil")

    def test_guncel_uyusma_eski_uzlasmayi_gecersiz_kilar(self):
        self.iki("baslik_ozet", {"1": "dahil", "2": "dahil"}, {"1": "dahil", "2": "dışla"})
        self.yaz("eleme_baslik_ozet_uzlasma.csv", self.BAS, [("1", "dışla", "önceki tur"), ("2", "dahil", "")])
        kod, cikti = self.calistir(UZLASTIR, "baslik_ozet")
        self.assertEqual(kod, 1)
        self.assertIn("HATA: 1 kaydında iki ajan uyuşuyor", cikti)
        self.assertFalse((self.k / "eleme_baslik_ozet.csv").exists())

    def test_yinelenen_kayit_durdurur(self):
        self.iki("baslik_ozet", {"1": "dahil"}, {"1": "dahil"})
        self.yaz("eleme_baslik_ozet_A.csv", self.BAS, [("1", "dahil", ""), ("1", "dışla", "")])
        kod, cikti = self.calistir(UZLASTIR, "baslik_ozet")
        self.assertEqual((kod, "birden çok satır" in cikti), (1, True), cikti)

    def test_kullanici_orneklemi_duyarliligi_verir_ve_karari_belirler(self):
        a = {"1": "dahil", "2": "dışla", "3": "dışla", "4": "belirsiz"}
        self.iki("baslik_ozet", a, a)
        kod, cikti = self.calistir(UZLASTIR, "baslik_ozet")
        self.assertEqual(kod, 0, cikti)
        self.assertIn("kullanıcı örneklemi yok", cikti)
        self.yaz("eleme_baslik_ozet_kullanici.csv", self.BAS, [("1", "dahil", ""), ("2", "dahil", "ölçütü karşılıyor"), ("3", "dışla", "tasarım")])
        kod, cikti = self.calistir(UZLASTIR, "baslik_ozet")
        self.assertEqual(kod, 0, cikti)
        self.assertIn("Kullanıcı örneklemi: 3 kayıt · ajanların duyarlılığı: 1/2 (%50.0)", cikti)
        self.assertEqual([(s["uzlasma"], s["karar_veren"]) for s in self.oku("eleme_baslik_ozet.csv").values()],
                         [("dahil", "kullanıcı"), ("dahil", "kullanıcı"), ("dışla", "kullanıcı"), ("belirsiz", "ajan")])

    def test_sonradan_verilen_kullanici_karari_duyarliliga_girmez(self):
        self.iki("baslik_ozet", {"1": "dahil", "2": "dahil", "3": "dahil"}, {"1": "dahil", "2": "dahil", "3": "dışla"})
        self.yaz("eleme_baslik_ozet_uzlasma.csv", self.BAS, [("3", "dışla", "tasarım")])
        bas = [*self.BAS, "orneklem"]
        satir = [("1", "dahil", "", "evet"), ("2", "dahil", "", ""), ("3", "dahil", "ajan kararını gördü", "hayır")]
        self.yaz("eleme_baslik_ozet_kullanici.csv", bas, satir)
        kod, cikti = self.calistir(UZLASTIR, "baslik_ozet")
        self.assertEqual(kod, 0, cikti)
        self.assertIn("Kullanıcı örneklemi: 2 kayıt · ajanların duyarlılığı: 2/2 (%100.0)", cikti)
        self.assertEqual(self.oku("eleme_baslik_ozet.csv")["3"]["uzlasma"], "dahil")
        self.yaz("eleme_baslik_ozet_kullanici.csv", bas, satir[2:])
        self.assertIn("kullanıcı örneklemi yok", self.calistir(UZLASTIR, "baslik_ozet")[1])
        self.yaz("eleme_baslik_ozet_kullanici.csv", bas, [("1", "dahil", "", "belki")])
        kod, cikti = self.calistir(UZLASTIR, "baslik_ozet")
        self.assertEqual((kod, "orneklem" in cikti), (1, True), cikti)

    def test_tam_metinde_son_karar_kullanicinin(self):
        a = {"1": "dahil", "2": "dışla"}
        self.iki("tam_metin", a, a)
        kod, cikti = self.calistir(UZLASTIR, "tam_metin")
        self.assertEqual((kod, "kullanıcının son kararını bekleyen 2 kayıt: 1, 2" in cikti), (0, True), cikti)
        self.yaz("eleme_tam_metin_kullanici.csv", self.BAS, [("1", "dahil", ""), ("2", "dahil", "")])
        kod, cikti = self.calistir(UZLASTIR, "tam_metin")
        self.assertEqual((kod, "ajanlardan farklı: 1" in cikti, "UYARI" in cikti, "duyarlılığı" in cikti), (0, True, False, False), cikti)
        self.assertEqual(self.oku("eleme_tam_metin.csv")["2"]["uzlasma"], "dahil")

    def test_atlanan_kayit_durdurur(self):
        self.iki("baslik_ozet", {"1": "dahil", "2": "dahil"}, {"1": "dahil"})
        kod, cikti = self.calistir(UZLASTIR, "baslik_ozet")
        self.assertEqual(kod, 1)
        self.assertIn("kayıtlar farklı: ['2']", cikti)

    def test_belirsiz_yalniz_tam_metinde_acik_kalir(self):
        karar = {"1": "belirsiz", "2": "dahil"}
        self.iki("baslik_ozet", karar, karar)
        self.assertEqual(self.calistir(UZLASTIR, "baslik_ozet")[0], 0)
        self.iki("tam_metin", karar, karar)
        kod, cikti = self.calistir(UZLASTIR, "tam_metin")
        self.assertEqual(kod, 1)
        self.assertIn("Karara bağlanacak 1 kayıt: 1", cikti)

    def test_gecersiz_karar(self):
        self.iki("baslik_ozet", {"1": "ulaşılamadı"}, {"1": "ulaşılamadı"})
        self.assertIn("geçersiz karar", self.calistir(UZLASTIR, "baslik_ozet")[1])


class Parcala(Ortam):
    BAS = ["kayit_id", "başlık", "özet"]

    def test_boler_ve_parcalar_birlestirilir(self):
        ozet = 'Amaç: "örnek", virgüllü\niki satırlı özet'
        self.yaz("kayitlar.csv", self.BAS, [(str(i), f"Başlık {i}", ozet) for i in range(1, 8)])
        kod, cikti = self.calistir(PARCALA, "3")
        self.assertEqual(kod, 0, cikti)
        self.assertIn("7 kayıt · 3 parça", cikti)
        parcalar = sorted(p.name for p in (self.k / "parca").iterdir())
        self.assertEqual(parcalar, ["kayitlar_001.csv", "kayitlar_002.csv", "kayitlar_003.csv"])
        for n, ad in enumerate(parcalar, 1):
            kayitlar = self.oku("parca/" + ad)
            self.assertEqual({s["özet"] for s in kayitlar.values()}, {ozet})
            for harf in "AB":
                self.yaz(f"eleme_baslik_ozet_{harf}_{n:03d}.csv", ["kayit_id", "karar", "gerekce"], [(k, "dahil", "") for k in kayitlar])
        kod, cikti = self.calistir(UZLASTIR, "baslik_ozet")
        self.assertEqual((kod, "Kayıt: 7 " in cikti), (0, True), cikti)
        self.assertEqual(len(self.oku("eleme_baslik_ozet.csv")), 7)

    def test_eski_parcalarin_ustune_yazmaz(self):
        self.yaz("kayitlar.csv", self.BAS, [("1", "x", ""), ("2", "y", "")])
        self.assertEqual(self.calistir(PARCALA, "1")[0], 0)
        kod, cikti = self.calistir(PARCALA, "2")
        self.assertEqual((kod, "HATA" in cikti), (1, True), cikti)
        self.assertEqual(len(self.oku("parca/kayitlar_001.csv")), 1)

    def test_bos_dosya_ve_gecersiz_boy(self):
        self.yaz("kayitlar.csv", self.BAS, [])
        self.assertIn("HATA", self.calistir(PARCALA)[1])
        self.yaz("kayitlar.csv", self.BAS, [("1", "x", "")])
        for boy in ("0", "-5", "çok"):
            with self.subTest(boy):
                self.assertIn("HATA", self.calistir(PARCALA, boy)[1])


class ParcaliEleme(Ortam):
    BAS = ["kayit_id", "karar", "gerekce"]

    def parca(self, harf, no, kayitlar, asama="baslik_ozet"):
        self.yaz(f"eleme_{asama}_{harf}{no}.csv", self.BAS, [(k, "dahil", "") for k in kayitlar])

    def test_iki_ajanda_da_eksik_parca_durdurur(self):
        self.yaz("kayitlar.csv", ["kayit_id"], [("1",), ("2",), ("3",)])
        for harf in "AB":
            self.parca(harf, "_001", "12")
        kod, cikti = self.calistir(UZLASTIR, "baslik_ozet")
        self.assertEqual((kod, "HATA" in cikti, "kayitlar.csv" in cikti, "3" in cikti), (1, True, True, True), cikti)
        self.assertFalse((self.k / "eleme_baslik_ozet.csv").exists())

    def test_iki_parcada_ayni_kayit_durdurur(self):
        for harf in "AB":
            self.parca(harf, "_001", "12")
        self.parca("A", "_002", "23")
        self.parca("B", "_002", "3")
        kod, cikti = self.calistir(UZLASTIR, "baslik_ozet")
        self.assertEqual((kod, "birden çok" in cikti, "2" in cikti), (1, True, True), cikti)

    def test_eski_butun_dosya_parcalarla_karismaz(self):
        for harf in "AB":
            self.parca(harf, "", "12")
            self.parca(harf, "_001", "12")
        self.assertIn("HATA", self.calistir(UZLASTIR, "baslik_ozet")[1])

    def test_sonradan_eklenen_kayitlar_ana_dosyaya_eklenir(self):
        for harf in "AB":
            self.parca(harf, "", "12", "tam_metin")
            self.parca(harf, "_ek1", ["D1"], "tam_metin")
        kod, cikti = self.calistir(UZLASTIR, "tam_metin")
        self.assertEqual(kod, 0, cikti)
        self.assertEqual(set(self.oku("eleme_tam_metin.csv")), {"1", "2", "D1"})

    def test_ajan_dosyasi_yoksa_soylenir(self):
        self.parca("A", "", "1")
        kod, cikti = self.calistir(UZLASTIR, "baslik_ozet")
        self.assertEqual((kod, "HATA: eleme_baslik_ozet_B.csv" in cikti), (1, True), cikti)


class Prisma(Ortam):
    def setUp(self):
        super().setUp()
        (self.k / "ham").mkdir()
        (self.k / "ham" / "a.ris").write_text("TY  - JOUR\nER  -\n" * 4, encoding="utf-8")
        (self.k / "ham" / "b.nbib").write_bytes("PMID- 1\nTI  - çalışma\n".encode("latin-1", "replace") + b"\xfe\nPMID- 2\n")
        self.yaz("ham/c.csv", ["title"], [("x",), ("y",)])
        (self.k / "ham" / ".DS_Store").write_bytes(b"\x00\x01\xff\xfe")
        self.yaz("kayitlar.csv", ["kayit_id"], [(str(i),) for i in range(1, 7)])
        self.bo = {"1": "dahil", "2": "dahil", "3": "belirsiz", "4": "dahil", "5": "dışla", "6": "dışla"}
        self.tm = {"1": ("dahil", ""), "2": ("dahil", ""), "3": ("ulaşılamadı", ""), "4": ("dışla", "sonlanım")}

    def sayim(self):
        self.yaz("eleme_baslik_ozet.csv", ["kayit_id", "uzlasma", "gerekce", "karar_veren"],
                 [(k, v, "", "kullanıcı" if k == "5" else "ajan") for k, v in self.bo.items()])
        self.yaz("eleme_tam_metin.csv", ["kayit_id", "uzlasma", "gerekce", "karar_veren"], [(k, *v, "kullanıcı") for k, v in self.tm.items()])
        return self.calistir(PRISMA)

    def test_sayilar(self):
        self.yaz("veri_cikarma.csv", ["kayit_id", "calisma_id"], [("1", "c1"), ("2", "c1")])
        kod, cikti = self.sayim()
        self.assertEqual(kod, 0, cikti)
        for satir in ("Bulunan kayıt: 8 (a.ris: 4, b.nbib: 2, c.csv: 2)", "Kaldırılan yinelenen kayıt: 2", "Taranan (tekil) kayıt: 6",
                      "Başlık–özette dışlanan: 2 (kullanıcı: 1, ajan: 1)", "Tam metni aranan rapor: 4", "Ulaşılamayan rapor: 1",
                      "Tam metni değerlendirilen rapor: 3", "Tam metinde dışlanan rapor: 1", "  - sonlanım: 1",
                      "Dahil edilen rapor: 2", "Dahil edilen çalışma: 1"):
            self.assertIn(satir, cikti.splitlines())

    def ham(self, ad, metin):
        for p in (self.k / "ham").iterdir():
            p.unlink()
        (self.k / "ham" / ad).write_text(metin, encoding="utf-8")
        return self.sayim()

    def test_veri_tabanlarinin_disa_aktarma_bicimleri(self):
        for ad, metin in (("wos.txt", "FN Clarivate Analytics Web of Science\nVR 1.0\n" + "PT J\nAU Örnek, A\nTI x\nER\n\n" * 8 + "EF\n"),
                          ("wos.ciw", "FN x\n" + "PT J\nER\n\n" * 8), ("endnote.enw", "%0 Journal Article\n%T x\n\n" * 8),
                          ("scopus.bib", "Scopus\n@comment{x}\n" + "@ARTICLE{a1,\n  title = {x},\n  note = {a@b.org}\n}\n\n" * 8),
                          ("pubmed.txt", "PMID- 1\nTI  - x\nPT  - Journal Article\nPT  - Review\n\n" * 8)):
            with self.subTest(ad):
                kod, cikti = self.ham(ad, metin)
                self.assertEqual(kod, 0, cikti)
                self.assertIn(f"Bulunan kayıt: 8 ({ad}: 8)", cikti)

    def test_kaydi_taninmayan_dosya_adiyla_durdurur(self):
        kod, cikti = self.ham("cochrane.txt", "Record #1 of 8\nID: x\n")
        self.assertEqual((kod, "HATA: ham/cochrane.txt" in cikti), (1, True), cikti)
        self.yaz("ham/ek.csv", ["title"], [("x",)] * 8)
        (self.k / "ham" / "cochrane.txt").write_text("\n", encoding="utf-8")     # sonuçsuz arama
        kod, cikti = self.sayim()
        self.assertEqual((kod, "cochrane.txt: 0" in cikti), (0, True), cikti)

    def test_karar_veren_sutunu_olmayan_eski_dosya_sayimi_durdurmaz(self):
        self.sayim()
        for ad in ("eleme_baslik_ozet.csv", "eleme_tam_metin.csv"):
            y = self.k / ad
            y.write_text("".join(",".join(s.split(",")[:3]).rstrip() + "\n" for s in y.read_text(encoding="utf-8").splitlines()), encoding="utf-8")
        kod, cikti = self.calistir(PRISMA)
        self.assertEqual(kod, 0, cikti)
        self.assertIn("karar vereni kayıtsız: 2", cikti)
        self.assertIn("Dahil edilen rapor: 2", cikti.splitlines())
        self.assertIn("kayıtlı olmayan rapor: 3", cikti)

    def test_baska_nedenle_cikarilan_yinelenen_sayilmaz(self):
        self.yaz("tarama_oncesi_cikarilan.csv", ["kayit", "neden"], [("PMID 9", "dil")])
        kod, cikti = self.sayim()
        self.assertEqual(kod, 0, cikti)
        self.assertIn("Kaldırılan yinelenen kayıt: 1", cikti.splitlines())
        self.assertIn("Tarama öncesi başka nedenle çıkarılan kayıt: 1 (dil: 1)", cikti.splitlines())
        self.yaz("tarama_oncesi_cikarilan.csv", ["kayit", "neden"], [(str(i), "dil") for i in range(3)])
        self.assertIn("HATA", self.sayim()[1])

    DIGER = ["kayit_id", "yol", "başlık", "yıl", "DOI", "PMID"]

    def test_diger_yontemlerle_bulunanlar_ayri_sutunda(self):
        self.yaz("diger_kayitlar.csv", self.DIGER, [("D1", "kaynakça taraması", "x", "2020", "10.1/a", ""), ("D2", "kaynakça taraması", "y", "", "", ""),
                                                     ("D3", "web sitesi", "z", "", "", "77")])
        self.tm.update({"D1": ("dahil", ""), "D2": ("dışla", "tasarım"), "D3": ("ulaşılamadı", "")})
        self.yaz("veri_cikarma.csv", ["kayit_id", "calisma_id"], [("1", "c1"), ("2", "c1"), ("D1", "c2")])
        kod, cikti = self.sayim()
        self.assertEqual(kod, 0, cikti)
        for satir in ("Bulunan kayıt: 8 (a.ris: 4, b.nbib: 2, c.csv: 2)", "Kaldırılan yinelenen kayıt: 2", "Taranan (tekil) kayıt: 6",
                      "Tam metni aranan rapor: 4", "Ulaşılamayan rapor: 1", "Tam metni değerlendirilen rapor: 3", "Tam metinde dışlanan rapor: 1",
                      "Diğer yöntemlerle bulunan kayıt: 3 (kaynakça taraması: 2, web sitesi: 1)", "Diğer yöntemler · Tam metni aranan rapor: 3",
                      "Diğer yöntemler · Ulaşılamayan rapor: 1", "Diğer yöntemler · Tam metni değerlendirilen rapor: 2",
                      "Diğer yöntemler · Tam metinde dışlanan rapor: 1", "  - sonlanım: 1", "  - tasarım: 1",
                      "Dahil edilen rapor: 3 (veri tabanları: 2, diğer yöntemler: 1)", "Dahil edilen çalışma: 2"):
            self.assertIn(satir, cikti.splitlines())

    def test_kimliksiz_ayni_eser_uyari_verir(self):
        self.yaz("kayitlar.csv", ["kayit_id", "başlık", "yıl"], [("1", "Vardiya ve Tükenmişlik: Bir Çalışma", "2020"), *((str(i), f"Başlık {i}", "2021") for i in range(2, 7))])
        self.yaz("diger_kayitlar.csv", self.DIGER, [("D1", "kurum", "vardiya ve tükenmişlik – bir çalışma.", "2020", "", ""), ("D2", "kurum", "Başlık 2", "1999", "", ""),
                                                     ("D3", "kurum", "", "", "", ""), ("D4", "kurum", "", "", "", "")])
        self.tm.update({k: ("dahil", "") for k in ("D1", "D2", "D3", "D4")})
        kod, cikti = self.sayim()
        self.assertEqual(kod, 0, cikti)
        uyari = [s for s in cikti.splitlines() if "başlığı ve yılı" in s]
        self.assertEqual(len(uyari), 1, cikti)
        self.assertRegex(uyari[0], r"^UYARI: .*D1 \(1\)")
        self.assertNotRegex(uyari[0], r"D[234]")

    def test_diger_yontem_kaydi_yanlissa_durur(self):
        self.yaz("kayitlar.csv", ["kayit_id", "DOI", "PMID"], [("1", "https://doi.org/10.1/ABC", ""), ("2", "", "55"), *((str(i), "", "") for i in range(3, 7))])
        for ad, satirlar, aranan in (("aynı DOI", [("D1", "web sitesi", "", "", "10.1/abc", "")], "D1"),
                                     ("aynı PMID", [("D1", "web sitesi", "", "", "", "55")], "D1"),
                                     ("kendi içinde aynı DOI", [("D1", "kurum", "", "", "10.2/x", ""), ("D2", "kurum", "", "", "doi: 10.2/X", "")], "D2"),
                                     ("aynı kimlik", [("1", "web sitesi", "", "", "", "")], "1"),
                                     ("yolu boş", [("D1", " ", "", "", "", "")], "yol")):
            with self.subTest(ad):
                self.yaz("diger_kayitlar.csv", self.DIGER, satirlar)
                tm = dict(self.tm)
                self.tm.update({s[0]: ("dahil", "") for s in satirlar})
                kod, cikti = self.sayim()
                self.tm = tm
                self.assertEqual((kod, "HATA" in cikti, "diger_kayitlar.csv" in cikti, aranan in cikti), (1, True, True, True), cikti)
        self.yaz("diger_kayitlar.csv", self.DIGER, [("D1", "uzman önerisi", "", "", "", "")])       # tam metin elemesinde atlanmış
        kod, cikti = self.sayim()
        self.assertEqual((kod, "['D1']" in cikti), (1, True), cikti)

    def test_kimlikler_uzlasmazsa_durur(self):
        for ad, satirlar in (("başka raporlar", [("3", "c1"), ("4", "c2"), ("99", "c3")]), ("eksik rapor", [("1", "c1")]),
                             ("boş çalışma", [("1", "c1"), ("2", "")])):
            with self.subTest(ad):
                self.yaz("veri_cikarma.csv", ["kayit_id", "calisma_id"], satirlar)
                kod, cikti = self.sayim()
                self.assertEqual((kod, "HATA" in cikti), (1, True), cikti)
        self.yaz("veri_cikarma.csv", ["kayit_id", "calisma_id"], [("1", "c1"), ("1", "c1"), ("2", "c2")])   # bir raporda iki sonlanım
        self.assertIn("Dahil edilen çalışma: 2", self.sayim()[1])
        with open(self.k / "eleme_tam_metin.csv", "a", encoding="utf-8") as f:
            f.write("4,dışla,popülasyon,kullanıcı\n")
        kod, cikti = self.calistir(PRISMA)
        self.assertEqual((kod, "birden çok satır" in cikti), (1, True), cikti)

    def test_tutarsizlikta_sayi_uretmez(self):
        for ad, boz in (("elemede atlanan kayıt", lambda: self.bo.pop("6")),
                        ("boş uzlaşma", lambda: self.bo.update({"5": ""})),
                        ("tam metinde belirsiz", lambda: self.tm.update({"4": ("belirsiz", "")})),
                        ("tam metinde eksik kayıt", lambda: self.tm.pop("3"))):
            with self.subTest(ad):
                bo, tm = dict(self.bo), dict(self.tm)
                boz()
                kod, cikti = self.sayim()
                self.bo, self.tm = bo, tm
                self.assertEqual(kod, 1)
                self.assertIn("HATA", cikti)
                self.assertNotIn("Dahil edilen", cikti)


class Secim(Ortam):
    def secim(self, metin, *arg):
        (self.k / "ana.md").write_text(metin, encoding="utf-8")
        return self.calistir(SECIM, "ana.md", *arg)

    def test_atif_sayisi_ve_baslik(self):
        metin = "## Bulgular\n\n### A\n\n5 çalışma [@a; @b, s. 3] ve [-@c] ile [^x-1].\n\n## Tartışma\n\nBaşka [@z].\n"
        kod, cikti = self.secim(metin, "## Bulgular", "--n", "4")
        self.assertEqual(kod, 0, cikti)
        self.assertEqual(set(re.findall(r"'([^']+)'", cikti)), {"a", "b", "c", "x-1"})
        self.assertIn("Sonraki başlık", self.secim(metin, "## Bulgular", "5")[1])

    def test_giris_paragrafi_da_secilebilir(self):
        kod, cikti = self.secim("## Bulgular\n\nGiriş cümlesi [@g].\n\n### A\n\nAtıfsız.\n", "## Bulgular")
        self.assertEqual(kod, 0, cikti)
        self.assertIn("'g'", cikti)

    def test_alt_baslik_yoksa_paragraf(self):
        kod, cikti = self.secim("## Bulgular\n\nBir [@a].\n\nİki.\n", "## Bulgular")
        self.assertEqual(kod, 0, cikti)
        self.assertIn("Parça türü: paragraf · 2 parça, 1 tanesinde atıf var", cikti)

    def test_atif_yoksa_durur(self):
        self.assertEqual(self.secim("## Bulgular\n\nAtıfsız.\n", "## Bulgular")[0], 1)


class SabitBrif(unittest.TestCase):
    def test_sabit_brifte_birime_ozgu_yer_tutucu_yok(self):
        """Denetçi brifi bir kez yazılır; birime özgü bilgi çağrı mesajındadır."""
        for ad in ("kaynak_denetcisi.md", "alan_denetcisi.md", "yontem_denetcisi.md"):
            with self.subTest(ad):
                metin = (SABLON / ad).read_text(encoding="utf-8")
                brif = re.search(r"(?ms)^## Brif \(sabit\)\n+```markdown\n(.*?)^```", metin).group(1)
                birim = {"BIRIM", "BOLUM_ADI", "KISIMLAR", "DOSYA", "KESISEN_BIRIMLER", "OZEL_KONTROLLER", "KAYITLAR", "HACIM", "N", "ARSIV"}
                self.assertEqual(set(re.findall(r"\{\{(\w+)\}\}", brif)) & birim, set())


if __name__ == "__main__":
    unittest.main()
