#!/usr/bin/env python3
"""uret.sh, ara_surum_uret.js ve dogrula.js testleri (Microsoft Word açılmaz).

Üç örnek ayar dosyasıyla küçük, kurgusal metinlerden .docx üretilir. docx ve jszip paketleri hazır değilse üretim
testleri atlanır; paketler internetten kurulmaz. Her çalıştırmada PATH'in başına sahte osascript, pgrep ve npm konur:
araç Word'e veya internete uzanırsa gerçek programa değil bunlara çarpar.

TEZ_DOCX_ORTAM paketlerin klasörünü, HAKEMLI_ARACLAR sınanacak araç klasörünü değiştirir.
"""
import html
import json
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
import zlib
import zipfile

sys.dont_write_bytecode = True
# Bu dosyanın kendi .pyc'si yukarıdaki satırdan önce yazılmış olabilir; depoda kalmasın.
shutil.rmtree(str(pathlib.Path(__file__).resolve().parent / "__pycache__"), ignore_errors=True)

DEPO = pathlib.Path(os.environ.get("HAKEMLI_DEPO") or pathlib.Path(__file__).resolve().parent.parent / "hakemli").resolve()
ARACLAR = pathlib.Path(os.environ.get("HAKEMLI_ARACLAR") or DEPO / "assets" / "araclar").resolve()
# uret.sh ile aynı varsayılan yer
ORTAM = pathlib.Path(os.environ.get("TEZ_DOCX_ORTAM") or
                     pathlib.Path(os.environ.get("XDG_CACHE_HOME") or pathlib.Path.home() / ".cache") / "hakemli" / "node_env")
PAKET_VAR = bool(shutil.which("node")) and all((ORTAM / "node_modules" / p / "package.json").is_file() for p in ("docx", "jszip"))
paketli = unittest.skipUnless(PAKET_VAR, f"Node.js veya docx/jszip paketleri yok ({ORTAM}); üretim testi atlandı")

METIN = "Bu cümle yalnız sınama için yazılmış kurgusal bir metindir"
DEVIR = "Orkestratöre bırakılan bu gizli satır çıktıda hiç görünmemelidir."

NUMARALI = {
    "Ana metin.md": f"""# Kurgusal makale başlığı

## Giriş

{METIN} [@ornek2020]. {METIN} [@deneme2019; @ornek2020]. {METIN} [@ornek2020, s. 12; @deneme2019].

{METIN} [@ornek2020; @deneme2019; @kurmaca2018]. Örnekoğlu [-@ornek2020] kurgusaldır.

## Bulgular — Bulgular

### Alt başlık

{METIN} [@kurmaca2018].

## Kaynaklar

- [@ornek2020] Örnekoğlu A. Birinci kurgusal başlık. Örnek Dergi. 2020;1(1):1-9. [tam metin]
- [@deneme2019] Deneme B. İkinci kurgusal başlık. Örnek Dergi. 2019;1(1):1-9. [özet]
- [@kurmaca2018] Kurmaca C. Üçüncü kurgusal başlık. Örnek Dergi. 2018;1(1):1-9.
""",
    "bolumler/Y_yontem.md": f"""<!-- yazar: ornek · 01.01.2026 -->
### Tasarım

{METIN} [@deneme2019].

### Birim kaynakçası (Y)

- [@deneme2019] Deneme B. İkinci kurgusal başlık. Örnek Dergi. 2019;1(1):1-9. [özet]

### Kaynak kontrolü (Y)

Çalışma notu basılmaz.

### Araştırma notu (Y)

Çalışma notu basılmaz.

### Orkestratöre devir notu (Y)

{DEVIR}
""",
    "bolumler/Oz_abstract.md": "## Özet\n\nKurgusal özet.\n\n## Anahtar Kelimeler\n\nbir, iki, üç\n\n"
                               "## Abstract\n\nFictional abstract.\n\n## Keywords\n\none, two, three\n",
}

APA = {
    "Ana metin.md": """# A fictional manuscript title

## Introduction

This is invented text [@sampleton2020]. More invented text [@sampleton2020; @fictwell2019]. A located claim [@fictwell2019, p. 12].

Sampleton [-@sampleton2020] is fictional. Three authors are shortened [@mockley2021].

## Methods — Methods

Two works from one year [@testov2018x; @testov2018y].

## Results — Results

Invented results.

## Discussion — Discussion

Invented discussion.

## References

- [@sampleton2020] Sampleton, A. B. (2020). A fictional first title. *Journal of Examples, 1*(1), 1–9. [full text]
- [@fictwell2019] Fictwell, É., & Mockley, D. (2019). A fictional second title. *Journal of Examples, 1*(1), 1–9.
- [@mockley2021] Mockley, D., Fictwell, C., & Testov, E. (2021). A fictional third title. *Journal of Examples, 1*(1), 1–9.
- [@testov2018x] Testov, E. (2018). Beta title. *Journal of Examples, 1*(1), 1–9.
- [@testov2018y] Testov, E. (2018). Alpha title. *Journal of Examples, 1*(1), 1–9.
""",
    "bolumler/Oz_abstract.md": "## Abstract\n\nFictional abstract.\n\n## Keywords\n\none, two, three\n",
}

TEZ = {
    "Ana metin.md": f"""# Kurgusal tez başlığı

## Kurgusal alt başlık

**Hukuki durum tarihi:** 1 Ocak 2026

## İçindekiler

**Birinci Bölüm — Kurgusal temeller**

- I. Kavram
- III. Tarihçe

## Kısaltmalar

| Kısaltma | Açılım |
|---|---|
| ÖK | Örnek Kısaltma |

## Giriş

### I. Konu

{METIN}.[^g-1] {METIN}.[^g-2] {METIN}.[^g-1]

[^g-1]: Örnekoğlu, *Kurgusal Kitap*, s. 1. [tam metin]
[^g-2]: Deneme, *Kurgusal Makale*, s. 2.

## Kaynakça

### Kitaplar, tezler ve makaleler

- Örnekoğlu, A., *Kurgusal Kitap*, Örnek Yayınevi, 2020.
""",
    "bolumler/B1a_kavram.md": f"""### I. Kavram

#### A. Tanım

{METIN}.[^b1a-1]

### II. Unsurlar

{METIN}.

[^b1a-1]: Kurmaca, *Kurgusal Eser*, s. 3.

### Birim kaynakçası (B1a)

#### Kitaplar, tezler ve makaleler

- Kurmaca, C., *Kurgusal Eser*, Örnek Yayınevi, 2019.

### Kaynak kontrolü (B1a)

Örnek not.

### Araştırma notu (B1a)

Örnek not.

### Orkestratöre devir notu (B1a)

{DEVIR}
""",
}


class UretimTesti(unittest.TestCase):
    ortam = ORTAM

    def setUp(self):
        if not shutil.which("bash"):
            self.skipTest("bash yok")
        self.kok = pathlib.Path(os.path.realpath(tempfile.mkdtemp(prefix="hakemli_word_")))
        self.addCleanup(shutil.rmtree, str(self.kok), ignore_errors=True)
        self.ck = self.kok / "calisma"
        self.araclar = self.ck / "_araclar"
        shutil.copytree(str(ARACLAR), str(self.araclar), ignore=shutil.ignore_patterns("__pycache__"))
        self.sahte = self.kok / "sahte_bin"
        self.sahte.mkdir()
        self.iz = self.kok / "sahte_cagrilar.txt"
        self.komut("osascript", "echo 'sahte osascript'; exit 1")
        self.komut("pgrep", "exit 1")
        self.komut("npm", "exit 1")

    def komut(self, ad, govde):
        y = self.sahte / ad
        y.write_text(f"#!/bin/sh\necho {ad} >> '{self.iz}'\n{govde}\n", encoding="utf-8")
        y.chmod(0o755)

    def cagrilan(self):
        return set(self.iz.read_text(encoding="utf-8").split()) if self.iz.exists() else set()

    def kur(self, ornek, dosyalar, **ayar):
        a = json.loads((self.araclar / ornek).read_text(encoding="utf-8"))
        a.update(ayar)
        (self.araclar / "ayarlar.json").write_text(json.dumps(a, ensure_ascii=False), encoding="utf-8")
        for ad, metin in dosyalar.items():
            y = self.ck / ad
            y.parent.mkdir(parents=True, exist_ok=True)
            y.write_text(metin, encoding="utf-8")

    def uret(self, *arg, yol=None):
        env = dict({k: os.environ[k] for k in ("LANG", "TMPDIR", "TEZ_WORD_SURE") if k in os.environ},
                   HOME=str(self.kok / "ev"), TEZ_DOCX_ORTAM=str(self.ortam), PATH=f"{self.sahte}{os.pathsep}{yol or os.environ['PATH']}")
        # Güvence: Word'ü yöneten komut sahte olmalı.
        self.assertEqual(shutil.which("osascript", path=env["PATH"]), str(self.sahte / "osascript"))
        s = subprocess.run(["/bin/bash" if os.path.exists("/bin/bash") else "bash", str(self.araclar / "uret.sh"), *arg],
                           cwd=str(self.kok), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8")
        self.cikti, self.hata = s.stdout, s.stderr
        return s.returncode

    def dosya(self, uzanti):
        bulunan = [y for y in (self.ck / "cikti").rglob("*" + uzanti)] if (self.ck / "cikti").exists() else []
        self.assertEqual(len(bulunan), 1, bulunan)
        return bulunan[0]

    def paragraflar(self, parca="word/document.xml"):
        with zipfile.ZipFile(str(self.dosya(".docx"))) as z:
            x = z.read(parca).decode("utf-8")
        return [html.unescape("".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", p))) for p in re.findall(r"<w:p[ >].*?</w:p>", x, re.S)]

    def denetim_gecti(self, ertelenen=0):
        """'N/M denetim geçti' satırı: ertelenenler dışında hepsi geçmiş, KALDI yok."""
        m = re.search(r"^(\d+)/(\d+) denetim geçti(?:; (\d+) ertelendi)?", self.cikti, re.M)
        self.assertIsNotNone(m, self.cikti + self.hata)
        n, toplam, ert = int(m.group(1)), int(m.group(2)), int(m.group(3) or 0)
        self.assertNotRegex(self.cikti, r"(?m)^KALDI")
        self.assertEqual((n + ert, ert), (toplam, ertelenen))
        self.assertGreater(n, 20)

    def temiz_uretim(self, ertelenen=0):
        once = {y: y.read_bytes() for y in self.ck.rglob("*") if y.is_file()}
        self.assertEqual(self.uret("--word-yok", "--tarih", "2026-01-02"), 0, self.cikti + self.hata)
        self.denetim_gecti(ertelenen)
        self.assertEqual(self.cagrilan(), set())                    # Word'e ve npm'e uzanılmadı
        self.assertEqual({y: y.read_bytes() for y in once}, once)   # kaynaklar değişmedi
        self.assertIn("2026-01-02", self.dosya(".docx").name)
        self.assertEqual(self.cikti.count("KULLANICIYA BİLDİRİLECEKLER"), 1)
        self.assertIn("KULLANICIYA BİLDİRİLECEKLER", self.dosya("_dogrulama.txt").read_text(encoding="utf-8"))
        self.dosya("_rapor.txt")
        self.dosya("_beklenen.json")
        self.assertEqual(list(self.ck.rglob("*.pdf")), [])
        metin = "\n".join(self.paragraflar())
        self.assertNotIn(DEVIR, metin)
        self.assertNotIn("[@", metin)
        return metin


@paketli
class OrnekAyarlar(UretimTesti):
    def test_numarali_makale(self):
        self.kur("ayarlar.ornek_makale.json", NUMARALI)
        m = self.temiz_uretim()
        for x in ("metindir [1].", "metindir [1,2].", "metindir [1, s. 12; 2].", "metindir [1–3].", "Örnekoğlu [1] kurgusaldır",
                  "1. Örnekoğlu A.", "2. Deneme B.", "3. Kurmaca C.", "Kurgusal özet.", "Fictional abstract.", "TASLAK (2 Ocak 2026)",
                  "[Bu bölüm henüz yazılmamıştır.]"):         # Tartışma'nın dosyası yok
            self.assertIn(x, m)
        for x in ("[tam metin]", "[özet]", "Çalışma notu basılmaz"):
            self.assertNotIn(x, m)

    def test_apa_ingilizce_makale(self):
        self.kur("ayarlar.ornek_makale_apa_en.json", APA)
        m = self.temiz_uretim()
        for x in ("(Sampleton, 2020)", "(Fictwell & Mockley, 2019; Sampleton, 2020)", "(Fictwell & Mockley, 2019, p. 12)",
                  "Sampleton (2020) is fictional", "(Mockley et al., 2021)", "(Testov, 2018a, 2018b)", "DRAFT (January 2, 2026)"):
            self.assertIn(x, m)
        kaynakca = [p for p in self.paragraflar() if "Journal of Examples" in p]
        self.assertEqual([p.split(",")[0] for p in kaynakca], ["Fictwell", "Mockley", "Sampleton", "Testov", "Testov"])
        self.assertIn("(2018a). Alpha title", kaynakca[3])
        self.assertIn("(2018b). Beta title", kaynakca[4])

    def test_dipnotlu_tez(self):
        self.kur("ayarlar.ornek_marmara_tez.json", TEZ)
        m = self.temiz_uretim(ertelenen=1)                          # içindekiler sayfa numaralarını Word doldurur
        self.assertIn("ERTELENDİ İçindekiler", self.cikti)
        for x in ("GİRİŞ", "KAYNAKÇA", "Örnek Kısaltma", "[Bu kısım (III–IV) henüz yazılmamıştır.]", "[henüz yazılmadı]"):
            self.assertIn(x, m)
        dipnot = [p.strip() for p in self.paragraflar("word/footnotes.xml") if p.strip()]
        self.assertEqual([d.split(",")[0] for d in dipnot], ["Örnekoğlu", "Deneme", "Kurmaca"])
        self.assertIn("[tam metin]", dipnot[0])                     # dipnotlu sistemde etiket dipnotta kalır


@paketli
class Kodlar(UretimTesti):
    def setUp(self):
        super().setUp()
        self.kur("ayarlar.ornek_makale.json", NUMARALI)

    def test_karsiliksiz_anahtar_kaldi(self):
        self.kur("ayarlar.ornek_makale.json", dict(NUMARALI, **{"Ana metin.md": NUMARALI["Ana metin.md"].replace("[-@ornek2020]", "[@yok2020]")}))
        self.assertEqual(self.uret("--word-yok"), 1)
        self.assertRegex(self.cikti, r"(?m)^KALDI +Kaynakçada karşılığı olmayan atıf anahtarı yok — @yok2020")
        self.assertIn("[?yok2020]", "\n".join(self.paragraflar()))
        self.assertIn("[@yok2020]", self.cikti.split("KULLANICIYA BİLDİRİLECEKLER")[1])

    def test_ayar_hatasi_alani_soyler(self):
        tam = json.loads((self.araclar / "ayarlar.json").read_text(encoding="utf-8"))
        durumlar = [(k, {i: v for i, v in tam.items() if i != k}) for k in ("ana_metin", "birim_klasoru", "cikti_klasoru", "cikti_adi", "kayit_klasoru", "bolumler")]
        durumlar.append(("bicim.metin.punto", dict(tam, bicim=dict(tam["bicim"], metin=dict(tam["bicim"]["metin"], punto="12")))))
        durumlar.append(("bicim.atif.tur", dict(tam, bicim=dict(tam["bicim"], atif={"tur": "vancouver"}))))
        durumlar.append(("2026-02-30", dict(tam, tarih="2026-02-30")))
        for alan, ayar in durumlar:
            with self.subTest(alan=alan):
                (self.araclar / "ayarlar.json").write_text(json.dumps(ayar), encoding="utf-8")
                self.assertEqual(self.uret("--word-yok"), 2)
                self.assertIn(alan, self.hata)
        (self.araclar / "ayarlar.json").write_text('{"ana_metin": ', encoding="utf-8")
        self.assertEqual(self.uret("--word-yok"), 2)
        self.assertEqual(list(self.ck.rglob("*.docx")), [])

    def test_eski_pdf_silinir(self):
        pdf = self.ck / "cikti" / "Makale_taslak_2026-01-01.pdf"
        pdf.parent.mkdir()
        pdf.write_bytes(b"eski")
        self.assertEqual(self.uret("--word-yok"), 0)
        self.assertFalse(pdf.exists())

    def test_word_adimi_yapilamazsa_kismi(self):
        """Word yerine sahte osascript: izin yok, zaman aşımı, Word hatası, PDF oluşmadı. (Word kurulu değilse de sonuç 3'tür.)"""
        kurulu = os.path.isdir("/Applications/Microsoft Word.app")
        for govde, soz in (("echo 'hata (-1743)'; exit 1", "Otomasyon izni"), ("echo 'hata (-1712)'; exit 1", "süre sınırında"),
                           ("echo 'örnek hata'; exit 1", "Word otomasyonu hata verdi"), ("exit 0", "PDF dosyası oluşmadı")):
            with self.subTest(soz=soz):
                self.komut("osascript", govde)
                self.assertEqual(self.uret(), 3, self.cikti + self.hata)
                self.denetim_gecti()
                self.assertIn(soz if kurulu else "Microsoft Word bulunamadı", self.cikti.split("KULLANICIYA BİLDİRİLECEKLER")[1])

    def test_word_sure_siniri_betige_iletilir(self):
        if not os.path.isdir("/Applications/Microsoft Word.app"):
            self.skipTest("Microsoft Word kurulu değil")
        self.komut("osascript", f"for a in \"$@\"; do echo \"arg=$a\" >> '{self.kok}/arg.txt'; done; exit 0")
        with unittest.mock.patch.dict(os.environ, TEZ_WORD_SURE="7200"):
            self.uret()
        self.assertIn("arg=7200", (self.kok / "arg.txt").read_text(encoding="utf-8"))

    def test_kaldi_kismiden_onceliklidir(self):
        self.kur("ayarlar.ornek_makale.json", dict(NUMARALI, **{"Ana metin.md": NUMARALI["Ana metin.md"].replace("[-@ornek2020]", "[@yok2020]")}))
        self.komut("osascript", "echo 'hata (-1743)'; exit 1")
        self.assertEqual(self.uret(), 1)


class PaketsizKodlar(UretimTesti):
    """docx/jszip gerekmez: araç üretime başlamadan durur. Node ortamı olarak boş bir klasör gösterilir."""

    def setUp(self):
        super().setUp()
        self.ortam = self.kok / "bos_ortam"

    def test_secenek_hatasi(self):
        for arg in (("--word-yok", "--bilinmeyen"), ("--word-yok", "--tarih"), ("--word-yok", "--ayar", "--pdf-yok")):
            with self.subTest(arg=arg):
                self.assertEqual(self.uret(*arg), 2)
        self.assertEqual(self.cagrilan(), set())

    def test_secenek_hatasinda_bildirim_blogu(self):
        self.assertEqual(self.uret("--word-yok", "--tarih"), 2)
        self.assertIn("KULLANICIYA BİLDİRİLECEKLER", self.cikti + self.hata)

    def test_paket_kurulamazsa(self):
        self.komut("node", "echo 20")
        self.assertEqual(self.uret("--word-yok"), 2)
        self.assertEqual(self.cagrilan(), {"node", "npm"})
        self.assertIn("npm kurulumu başarısız", self.cikti.split("KULLANICIYA BİLDİRİLECEKLER")[1])

    def test_eski_node(self):
        self.komut("node", "echo 16")
        self.assertEqual(self.uret("--word-yok"), 2)
        self.assertIn("en az 18", self.cikti)
        self.assertNotIn("npm", self.cagrilan())

    def test_node_yok(self):
        if shutil.which("node", path="/usr/bin:/bin"):
            self.skipTest("node sistem klasöründe; yokluğu taklit edilemiyor")
        self.assertEqual(self.uret("--word-yok", yol="/usr/bin:/bin"), 2)
        self.assertIn("Node.js bulunamadı", self.cikti)



def png(w, h):
    def parca(tur, veri):
        return struct.pack(">I", len(veri)) + tur + veri + struct.pack(">I", zlib.crc32(tur + veri))
    return (b"\x89PNG\r\n\x1a\n" + parca(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0))
            + parca(b"IDAT", zlib.compress((b"\0" + b"\x80" * w) * h)) + parca(b"IEND", b""))


@paketli
class IcerikKaybi(UretimTesti):
    """Ana metindeki hiçbir içerik belgeden sessizce düşmemeli."""

    def hazirla(self, eski="", yeni="", oz=None):
        ana = NUMARALI["Ana metin.md"]
        self.assertIn(eski, ana)
        self.kur("ayarlar.ornek_makale.json", dict(NUMARALI, **{"Ana metin.md": ana.replace(eski, yeni, 1) if eski else ana},
                                                   **({"bolumler/Oz_abstract.md": oz} if oz else {})))
        shutil.rmtree(str(self.ck / "cikti"), ignore_errors=True)   # aynı testte ikinci üretim
        (self.ck / "sekiller").mkdir(exist_ok=True)
        (self.ck / "sekiller" / "s.png").write_bytes(png(2000, 1000))

    def kaldi(self, *sozler):
        self.assertEqual(self.uret("--word-yok"), 1, self.cikti + self.hata)
        satir = "\n".join(re.findall(r"(?m)^KALDI.*$", self.cikti))
        for s in sozler:
            self.assertIn(s, satir)

    def test_sekil_belgeye_girer(self):
        self.hazirla("### Alt başlık\n", "### Alt başlık\n\n![Şekil 1. Akış [@ornek2020]](sekiller/s.png)\n")
        metin = self.temiz_uretim()
        self.assertRegex(metin, r"Şekil 1\. Akış \[\d\]")
        self.assertNotIn("sekiller/s.png", metin)
        with zipfile.ZipFile(str(self.dosya(".docx"))) as z:
            self.assertEqual(len([a for a in z.namelist() if a.endswith(".png")]), 1)
            en, boy = map(int, re.search(r'<wp:extent cx="(\d+)" cy="(\d+)"', z.read("word/document.xml").decode("utf-8")).groups())
        self.assertAlmostEqual(en / boy, 2, places=2)
        self.assertLess(en, 21 * 360000)  # A4'ten dar

    def test_sekil_yoksa_kaldi(self):
        self.hazirla("### Alt başlık\n", "### Alt başlık\n\n![Şekil 1. Akış](sekiller/yok.png)\n")
        self.kaldi("Şekiller belgede", "sekiller/yok.png (dosya yok)")

    def test_cumle_icindeki_sekil_kaldi(self):
        self.hazirla("### Alt başlık\n", "### Alt başlık\n\nCümle içinde ![x](sekiller/s.png) şekil.\n")
        self.kaldi("satırda tek başına durmalı")

    def test_ayarda_olmayan_bolum_kaldi(self):
        self.hazirla("## Kaynaklar\n", "## Teşekkür\n\nKurgusal teşekkür.\n\n## Kaynaklar\n")
        self.kaldi('"## Teşekkür"')
        self.assertIn('bölüm belgeye alınmadı: "## Teşekkür"', self.cikti.split("KULLANICIYA BİLDİRİLECEKLER")[1])

    def test_giristen_onceki_bolumun_metni_dusmez(self):
        self.hazirla("## Giriş\n", "## Etik kurul\n\nKurgusal etik onay cümlesi.\n\n## Giriş\n")
        self.kaldi('"## Etik kurul"')

    def test_ayardakinden_uzun_tarih_etiketi_alinir(self):
        # Eski bir ayar dosyasında etiket seçeneği yok: metindeki "Hukuki durum tarihi", varsayılan "Durum tarihi" ile biter.
        self.hazirla("## Giriş\n", "## Kurgusal alt başlık\n\n**Hukuki durum tarihi:** 1 Ocak 2026\n\n> Kurgusal okuma notu.\n\n## Giriş\n")
        a = json.loads((self.araclar / "ayarlar.json").read_text(encoding="utf-8"))
        a["bicim"].pop("durum_tarihi_etiketi", None)
        a["bicim"]["on_kisim"] = [*[x for x in a["bicim"].get("on_kisim", []) if x != "okuma_notu"], "okuma_notu"]
        (self.araclar / "ayarlar.json").write_text(json.dumps(a, ensure_ascii=False), encoding="utf-8")
        metin = self.temiz_uretim()
        self.assertIn("Kurgusal alt başlık", metin)
        self.assertIn("Hukuki durum tarihi: 1 Ocak 2026", metin)

    def test_taninmayan_kapak_satiri_adiyla_bildirilir(self):
        self.hazirla("## Giriş\n", "## Kurgusal alt başlık\n\n**Danışma günü:** 1 Ocak 2026\n\n## Giriş\n")
        self.kaldi('"## Kurgusal alt başlık"')
        self.assertIn("Danışma günü: 1 Ocak 2026", self.cikti.split("KULLANICIYA BİLDİRİLECEKLER")[1])

    def test_ayni_kunyenin_farkli_yazimi_uretimi_durdurmaz(self):
        self.hazirla()
        y = self.ck / "bolumler" / "Y_yontem.md"
        t = y.read_text(encoding="utf-8")
        eski = "Örnek Dergi. 2019;1(1):1-9. [özet]"
        self.assertIn(eski, t)
        y.write_text(t.replace(eski, "Örn Derg. 2019;1(1):1–9 doi:10.1234/abc.5 [tam metin]"), encoding="utf-8")
        self.temiz_uretim()

    def test_kapak_disi_ilk_bolum_ayarda_varsa_basilir(self):
        ek = "## Etik kurul\n\nKurgusal etik onay cümlesi.\n\n"
        self.hazirla("## Giriş\n", ek + "## Giriş\n")
        a = json.loads((self.araclar / "ayarlar.json").read_text(encoding="utf-8"))
        a["bolumler"].insert(0, {"etiket": None, "plan_adi": "Etik kurul", "baslik": "Etik kurul", "birimler": []})
        (self.araclar / "ayarlar.json").write_text(json.dumps(a, ensure_ascii=False), encoding="utf-8")
        self.assertIn("Kurgusal etik onay cümlesi.", self.temiz_uretim())

    def test_projeye_bag_uzerinden_ulasilinca_sekil_alinir(self):
        self.hazirla("### Alt başlık\n", "### Alt başlık\n\n![Şekil 1. A](sekiller/s.png)\n")
        g = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, str(g), ignore_errors=True)
        (g / "bag").symlink_to(self.kok, target_is_directory=True)
        self.araclar = g / "bag" / self.araclar.relative_to(self.kok)
        self.temiz_uretim()

    def test_ayni_anahtar_iki_kunye_kaldi(self):
        self.hazirla()
        y = self.ck / "bolumler" / "Y_yontem.md"
        eski = "- [@deneme2019] Deneme B. İkinci kurgusal başlık. Örnek Dergi. 2019;1(1):1-9."
        self.assertIn(eski, y.read_text(encoding="utf-8"))
        y.write_text(y.read_text(encoding="utf-8").replace(eski, "- [@deneme2019] Farklı X. Bambaşka bir eser. Başka Dergi. 2019;9(9):9-10."), encoding="utf-8")
        self.kaldi("tek künye", "@deneme2019")

    def test_proje_disindaki_sekil_alinmaz(self):
        dis = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, str(dis), ignore_errors=True)
        (dis / "ozel.png").write_bytes(png(20, 10))
        (self.kok / "proje.png").write_bytes(png(20, 10))
        self.hazirla("### Alt başlık\n", "### Alt başlık\n\n![Şekil 1. A](../proje.png)\n")
        self.temiz_uretim()                                         # proje kökündeki şekil serbest
        (self.ck / "sekiller" / "bag.png").symlink_to(dis / "ozel.png")
        for yol in (os.path.relpath(dis / "ozel.png", self.ck), str(dis / "ozel.png"), "sekiller/bag.png"):
            with self.subTest(yol):
                self.hazirla("### Alt başlık\n", f"### Alt başlık\n\n![Şekil 1. A]({yol})\n")
                self.kaldi("Şekiller belgede", "proje klasörünün dışında")

    def test_yildiz_yer_tutucuyu_gizlemez(self):
        self.hazirla("### Alt başlık\n", "### Alt başlık\n\nOran 1,45\\* ve {{N}} kişi.\n")
        self.kaldi("yer tutucu")

    def test_beyanlar_ornek_ayarda_var(self):
        self.hazirla("## Kaynaklar\n", "## Beyanlar\n\n### Yapay zekâ kullanımı\n\nKurgusal beyan.\n\n## Kaynaklar\n")
        self.assertIn("Kurgusal beyan.", self.temiz_uretim())

    def test_ana_metindeki_ozet_kaldi(self):
        self.hazirla("## Giriş\n", "## Özet\n\nEski özet.\n\n## Giriş\n")
        self.kaldi('"## Özet"')

    def test_ozet_dosyasindaki_devir_notu_basilmaz(self):
        self.hazirla(oz=NUMARALI["bolumler/Oz_abstract.md"] + f"\n### Orkestratöre devir notu (Oz)\n\n{DEVIR}\n")
        self.assertIn("one, two, three", self.temiz_uretim())

    def test_ozet_dosyasindaki_cevap_tablosu_basilmaz(self):
        self.hazirla(oz=NUMARALI["bolumler/Oz_abstract.md"] + f"\n#### Denetim cevapları (tur 1)\n\n| Kod | Karar |\n|---|---|\n| KD-1 | {DEVIR} |\n")
        self.assertNotIn("KD-1", self.temiz_uretim())

    def test_kose_parantezin_basinda_olmayan_anahtar_kaldi(self):
        """Araç "[bkz. @x]" ve "(bkz. @x)" yazımını atıf saymaz; ham anahtar belgeye sessizce girmemeli."""
        for yazim in ("[bkz. @ornek2020]", "(bkz. @ornek2020)", "[bkz. @yok2020]"):
            with self.subTest(yazim):
                self.hazirla("### Alt başlık\n", f"### Alt başlık\n\nKurgusal cümle {yazim}.\n")
                self.kaldi("ham atıf anahtarı")
        self.hazirla("### Alt başlık\n", "### Alt başlık\n\nKurgusal cümle; bkz. [@ornek2020]. İletişim: yazar@ornek2020.org [e-posta: a@b.org].\n")
        self.assertRegex(self.temiz_uretim(), r"bkz\. \[\d\]")

    def ikinci_anahtar(self, ilk, ikinci):
        self.hazirla("### Alt başlık\n", "### Alt başlık\n\nKurgusal cümle [@who-2020]. Başka cümle [@dso2020].\n")
        y = self.ck / "Ana metin.md"
        y.write_text(y.read_text(encoding="utf-8") + f"- [@who-2020] {ilk}\n- [@dso2020] {ikinci}\n", encoding="utf-8")

    def test_ayni_eser_iki_anahtarla_kaldi(self):
        ilk = "Kurmaca A, Örnek B. Kurgusal rapor başlığı. Örnek Dergi. 2020;4(2):10-19."
        for ad, a, b in (("aynı künye", ilk, ilk + " [özet]"),
                         ("aynı DOI", ilk + " doi:10.1000/XYZ.1", "Kurmaca A, Örnek B. Kurgusal rapor başlığı. Örnek Derg 2020;4:10–19. https://doi.org/10.1000/xyz.1."),
                         ("aynı PMID", ilk + " PMID: 123456", "Kurmaca, A. (2020). Kurgusal rapor. PMID:123456")):
            with self.subTest(ad):
                self.ikinci_anahtar(a, b)
                self.kaldi("tek anahtarı", "@who-2020", "@dso2020")

    def test_farkli_eserler_ayni_eser_sayilmaz(self):
        ilk = "Örnek Kurum. İş kazası istatistikleri 2020. Ankara: Örnek Kurum; 2021."
        self.ikinci_anahtar(ilk, ilk.replace("2020", "2019").replace("2021", "2020"))
        self.temiz_uretim()
        # Aynı kitabın iki bölümü kitabın DOI'sini taşıyabilir: üretim durmaz, bildirilir.
        self.ikinci_anahtar("Kurmaca A. Birinci konu üzerine uzun bir kurgusal bölüm. Örnek B, editör. Kitap. 2020. s. 1-20. doi:10.1000/kitap",
                            "Deneme C, Farklı D. Bambaşka ikinci meselenin ayrıntılı incelemesi. Örnek B, editör. Kitap. 2020. s. 21-40. doi:10.1000/kitap")
        self.temiz_uretim()
        self.assertRegex(self.cikti.split("KULLANICIYA BİLDİRİLECEKLER")[1], "DOI.*@who-2020.*@dso2020")

    def test_anlamlilik_yildizi(self):
        tablo = "### Alt başlık\n\n| Değişken | OR |\n|---|---|\n| Yaş | 1,45%s |\n\n\\* p<0,05\n"
        self.hazirla("### Alt başlık\n", tablo % "\\*")
        self.assertIn("1,45*", self.temiz_uretim())
        # PDF denetimi de aynı yıldızı kalıntı saymamalı (PDF metni Word olmadan elle verilir).
        pdf = self.kok / "pdf.txt"
        pdf.write_text("PAGES: 1\n=== PDF SAYFA 1 ===\nGiriş\nYaş 1,45**\nYaş 1,45*\n1\n", encoding="utf-8")
        for kacisli, sonuc in (([], "KALDI"), ([["1,45*", "1,45"], ["1,45**", "1,45"]], "GEÇTİ")):
            b = json.loads(self.dosya("_beklenen.json").read_text(encoding="utf-8"))
            self.assertIn(["1,45*", "1,45"], b["yildizli_metin"])
            b["yildizli_metin"] = kacisli
            (self.kok / "b.json").write_text(json.dumps(b), encoding="utf-8")
            s = subprocess.run(["node", str(self.araclar / "dogrula.js"), str(self.dosya(".docx")), str(self.kok / "b.json"), "--pdf-metin", str(pdf)],
                               env=dict(PATH=os.environ["PATH"], NODE_PATH=str(self.ortam / "node_modules")), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")
            self.assertRegex(s.stdout, rf"(?m)^{sonuc}\s+PDF: Markdown kalıntısı yok")
        self.hazirla("### Alt başlık\n", tablo % "*")
        self.kaldi("1,45*")


if __name__ == "__main__":
    unittest.main()
