"""Protokolde ve iskeletlerde orkestratöre verilen kabuk komutlarını sınar: okuma damgası ve aynen kopyalama.

Komutlar belgelerden okunur; belge değişince test de yeni komutu dener.
"""
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
KOK = pathlib.Path(os.environ.get("HAKEMLI_DEPO") or pathlib.Path(__file__).resolve().parent.parent / "hakemli").resolve()
REF = KOK / "references"
PROTOKOL = (REF / "protokol.md").read_text(encoding="utf-8")
PROMPT = (REF / "iskeletler" / "orkestrator_promptu.md").read_text(encoding="utf-8")
PROJE = (REF / "iskeletler" / "proje_tanimi.md").read_text(encoding="utf-8")
SKILL = (KOK / "SKILL.md").read_text(encoding="utf-8")
KABUKLAR = [k for k in ("zsh", "bash") if shutil.which(k)]


def kabukta(kabuk, komut, cwd):
    return subprocess.run([kabuk, "-c", komut], cwd=cwd, capture_output=True, encoding="utf-8",
                          env={"PATH": os.environ["PATH"], "LANG": "en_US.UTF-8"})


def aynen(metin, kalip):
    """Belgedeki komut olduğu gibi, yalnız <skill> yerine boşluklu bir yol konarak çalışır."""
    komut = re.search(kalip, metin).group(0)
    with tempfile.TemporaryDirectory() as g:
        yol = pathlib.Path(g) / "boşluklu klasör" / "hakemli"
        shutil.copytree(REF, yol / "references")
        ciktilar = [kabukta(k, komut.replace("<skill>", str(yol)), g) for k in KABUKLAR]
    assert all(c.returncode == 0 and c.stdout == ciktilar[0].stdout for c in ciktilar), [c.stderr for c in ciktilar]
    return ciktilar[0].stdout


class OkumaDamgasi(unittest.TestCase):
    KOMUT = re.search(r"`(\(cd \"<çıktı klasörü>/_yonetim\".*?\))`", PROTOKOL).group(1)

    def dene(self, islem):
        for kabuk in KABUKLAR:
            with self.subTest(kabuk=kabuk), tempfile.TemporaryDirectory() as g:
                y = pathlib.Path(g) / "çalışma klasörü" / "_yonetim"
                (y / "denetim").mkdir(parents=True)
                for ad in ("ilerleme.md", "karar_defteri.md", "denetim/G kaynak_tur1.md"):
                    (y / ad).write_text("ilk\n", encoding="utf-8")
                komut = self.KOMUT.replace("<çıktı klasörü>", "çalışma klasörü")

                def calistir():
                    s = kabukta(kabuk, komut, g)
                    return sorted(re.findall(r"^([<>]) \d+ \d+ (.+)$", s.stdout, re.M)), s.stderr
                islem(y, calistir)
                self.assertFalse((y / ".yeni").exists())

    def test_damga_yoksa_hata_verir_ve_damgayi_koyar(self):
        def islem(y, calistir):
            liste, hata = calistir()
            self.assertEqual(liste, [])
            self.assertIn(".son_okuma", hata)
            self.assertEqual(calistir(), ([], ""))
        self.dene(islem)

    def test_yalniz_degisenler_listelenir(self):
        def islem(y, calistir):
            calistir()
            (y / "karar_defteri.md").write_text("yeni karar\n", encoding="utf-8")
            (y / "denetim" / "G_alan_tur1.md").write_text("rapor\n", encoding="utf-8")
            self.assertEqual(calistir()[0], [("<", "./karar_defteri.md"), (">", "./denetim/G_alan_tur1.md"), (">", "./karar_defteri.md")])
            self.assertEqual(calistir(), ([], ""))
        self.dene(islem)

    def test_eski_tarihli_kopya_ve_silinen_dosya_gorulur(self):
        def islem(y, calistir):
            calistir()
            (y / "karar_defteri.md").write_text("eski yedek\n", encoding="utf-8")
            os.utime(y / "karar_defteri.md", (1, 1))
            self.assertIn((">", "./karar_defteri.md"), calistir()[0])
            (y / "karar_defteri.md").unlink()
            self.assertEqual(calistir()[0], [("<", "./karar_defteri.md")])
        self.dene(islem)

    def test_klasor_yoksa_hicbir_sey_degismez(self):
        for kabuk in KABUKLAR:
            with self.subTest(kabuk=kabuk), tempfile.TemporaryDirectory() as g:
                for ad in (".son_okuma", ".yeni"):
                    (pathlib.Path(g) / ad).write_text(ad, encoding="utf-8")
                s = kabukta(kabuk, self.KOMUT.replace("<çıktı klasörü>", "yok"), g)
                self.assertNotEqual(s.returncode, 0)
                self.assertEqual({p.name: p.read_text(encoding="utf-8") for p in pathlib.Path(g).iterdir()}, {a: a for a in (".son_okuma", ".yeni")})


class AynenKopya(unittest.TestCase):
    def test_cekirdek_kurallar(self):
        c = aynen(PROMPT, r"awk '/\^## 0\\\. /.*?protokol\.md\"?")
        self.assertEqual(re.findall(r"^## (\S+)", c, re.M), ["0.", "1."])

    def test_asamalar_asama_0_olmadan(self):
        c = aynen(PROMPT, r"awk '/\^## 3\\\. /.*?protokol\.md\"?")
        self.assertEqual(re.findall(r"^## (\S+)", c, re.M), ["3.", "4.", "5.", "6.", "7.", "8.", "9.", "9a.", "9b."])
        self.assertIn(OkumaDamgasi.KOMUT, c)
        self.assertRegex(PROMPT, r"(?m)^- § 2 \(Aşama 0")      # çıkarılan kısım listede yazılı olmalı

    def test_ortak_kurallar(self):
        c = aynen(SKILL, r"awk '/\^## § A.*?protokol\.md\"?")
        self.assertIn(c.strip(), PROTOKOL)
        self.assertGreater(len(c.splitlines()), 20)

    def test_varsayilan_politikalarin_hepsi(self):
        c = aynen(PROJE, r"awk '/\^\\\*\\\*Varsayılan politikalar.*?protokol\.md\"?")
        bolum = PROTOKOL.split("**Varsayılan politikalar**", 1)[1].split("\n\n", 1)[0]
        beklenen = [s for s in bolum.splitlines()[1:]]
        self.assertGreaterEqual(len(beklenen), 6)
        self.assertEqual([s[2:] for s in c.splitlines()], beklenen)
        self.assertIn("YÖK", c)


class ProtokolIciUyum(unittest.TestCase):
    def test_promptun_adini_verdigi_paragraflar_protokolde_var(self):
        """İskelet, § H'den kopyalanacak paragrafları adıyla söyler; ad değişirse orkestratör paragrafı bulamaz."""
        satir = re.search(r"(?m)^ +- Hafif modda veya ara düzende:.*$", PROMPT).group(0)
        adlar = re.findall(r'"([A-ZÇĞİÖŞÜ][^"]+)"', satir)
        self.assertGreaterEqual(len(adlar), 2)
        for ad in adlar:
            with self.subTest(ad):
                self.assertRegex(PROTOKOL, r"(?m)^\*\*" + re.escape(ad) + r":\*\*")

    def test_devam_et_ile_verilmeyen_onaylar_iki_yerde_ayni(self):
        """Varsayılan politikalar proje tanımına kopyalanır, § 9 prompta; ikisi ayrı onay kuralı taşımamalı."""
        listeler = [re.sub(r" \(§ \w+\)", "", s) for s in re.findall(r"Şunlar için açık onay gerekir: (.*?)\.(?= |$)", PROTOKOL, re.M)]
        self.assertEqual(len(listeler), 2)
        self.assertEqual(listeler[0], listeler[1])
        for s in ("çerçeve notu", "tarama protokolü", "analiz planı", "son metin"):
            self.assertIn(s, listeler[0])


if __name__ == "__main__":
    unittest.main()
