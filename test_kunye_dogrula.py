#!/usr/bin/env python3
"""kunye_dogrula.py testleri. Ağa çıkmaz: Crossref ve PubMed yanıtları taklit edilir, gerçek bağlantı denemesi testi düşürür.

Bütün künyeler, adlar ve kimlikler kurgusaldır: DOI'ler örnek öneki 10.5555 ile, PMID'ler
kullanılmayan bir aralıktan (99900000x) yazılır.
Ölçü assets/araclar/README.md'deki "Künye doğrulama" bölümüdür. HAKEMLI_ARACLAR başka bir araç klasörünü sınatır.
"""
import contextlib
import datetime
import importlib.util
import io
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.error
import urllib.parse
import urllib.request
from unittest import mock

sys.dont_write_bytecode = True
# Bu dosyanın kendi .pyc'si yukarıdaki satırdan önce yazılmış olabilir; depoda kalmasın.
shutil.rmtree(str(pathlib.Path(__file__).resolve().parent / "__pycache__"), ignore_errors=True)

DEPO = pathlib.Path(os.environ.get("HAKEMLI_DEPO") or pathlib.Path(__file__).resolve().parent.parent / "hakemli").resolve()
ARACLAR = pathlib.Path(os.environ.get("HAKEMLI_ARACLAR") or DEPO / "assets" / "araclar").resolve()
DOI, PMID = "10.5555/ornek.1", "999000001"
BASLIK = "Kurgusal araçların sınanması ve ölçüm güvenilirliği üzerine deneme"
KUNYE = f"Örnekoğlu A, Deneme B. {BASLIK}. Örnek Dergi. 2020;1(1):1-9."


def crossref(yil=2020, baslik=BASLIK, yazar="Örnekoğlu", **ek):
    return dict({"author": [{"sequence": "first", "family": yazar, "given": "Ada"},
                            {"sequence": "additional", "family": "Deneme", "given": "Baha"}],
                 "title": [baslik], "container-title": ["Örnek Dergi"], "issued": {"date-parts": [[yil, 3]]}}, **ek)


def pubmed(doi=DOI, **ek):
    return dict({"authors": [{"name": "Örnekoğlu A", "authtype": "Author"}], "title": BASLIK, "pubdate": "2020 Mar",
                 "fulljournalname": "Örnek Dergi", "source": "Ornek Derg", "pubtype": ["Journal Article"], "references": [],
                 "articleids": [{"idtype": "doi", "value": doi}]}, **ek)


class KunyeTesti(unittest.TestCase):
    def setUp(self):
        self.kok = pathlib.Path(os.path.realpath(tempfile.mkdtemp(prefix="hakemli_kunye_")))
        self.addCleanup(shutil.rmtree, str(self.kok), ignore_errors=True)
        (self.kok / "_araclar").mkdir()
        (self.kok / "_yonetim").mkdir()
        self.betik = self.kok / "_araclar" / "kunye_dogrula.py"
        shutil.copy(str(ARACLAR / "kunye_dogrula.py"), str(self.betik))
        self.birim = self.kok / "bolumler" / "B1a_ornek.md"
        self.birim.parent.mkdir()
        # Modül kopyadan yüklenir; varsayılan rapor yolu böylece geçici projedir.
        tanim = importlib.util.spec_from_file_location("kunye_dogrula_testte", str(self.betik))
        self.m = importlib.util.module_from_spec(tanim)
        sys.modules[tanim.name] = self.m
        self.addCleanup(sys.modules.pop, tanim.name, None)
        tanim.loader.exec_module(self.m)
        self.kayitlar, self.cagrilar = {}, []
        for hedef in ("socket.socket.connect", "socket.create_connection", "socket.getaddrinfo"):
            y = mock.patch(hedef, side_effect=AssertionError("test ağa çıkmaya çalıştı"))
            y.start()
            self.addCleanup(y.stop)

    # --- taklit
    def al(self, istemci, url):
        """Istemci.al yerine: self.kayitlar[kimlik] = kayıt | AgHatasi | (kod, gövde); yoksa "kayıt yok"."""
        istemci.istek += 1
        u = urllib.parse.urlsplit(url)
        if u.hostname == "api.crossref.org":
            doi = urllib.parse.unquote(u.path[len("/works/"):])
            self.cagrilar.append(doi)
            v = self.kayitlar.get(doi)
            govde = {"status": "ok", "message": v}
        else:
            idler = urllib.parse.parse_qs(u.query)["id"][0].split(",")
            self.cagrilar += idler
            v = next((self.kayitlar[i] for i in idler if isinstance(self.kayitlar.get(i), (Exception, tuple))), True)
            govde = {"result": {i: self.kayitlar.get(i) or {"uid": i, "error": "cannot get document summary"} for i in idler}}
        if isinstance(v, Exception):
            raise v
        if isinstance(v, tuple):
            return v
        return (200, json.dumps(govde).encode()) if v else (404, b"")

    def yaz(self, *satirlar):
        self.birim.write_text("### Örnek birim\n\nÖrnek metin [@a].\n\n" + "\n".join(satirlar) + "\n", encoding="utf-8")

    def calistir(self, *arg, taklit=True):
        arg = [str(a) for a in arg] or [str(self.birim)]
        cikti, hata = io.StringIO(), io.StringIO()
        yama = mock.patch.object(self.m.Istemci, "al", lambda i, url: self.al(i, url)) if taklit else contextlib.nullcontext()
        with yama, contextlib.redirect_stdout(cikti), contextlib.redirect_stderr(hata):
            kod = self.m.main(arg)
        self.cikti, self.hata = cikti.getvalue(), hata.getvalue()
        self.assertNotIn("Traceback", self.hata)
        self.assertNotIn("beklenmeyen hata", self.hata)
        self.rapor_yolu = self.kok / "_yonetim/denetim/kunye_dogrulama_B1a_ornek.md"
        self.rapor = self.rapor_yolu.read_text(encoding="utf-8") if self.rapor_yolu.exists() else ""
        return kod

    def satir(self, etiket="[@a]"):
        """Künye tablosunun satırı: sütun adı → değer."""
        t = [s for s in self.rapor.splitlines() if s.startswith("| ")]
        bas = next(s for s in t if s.startswith("| # |"))
        s = next(s for s in t if f"| {etiket} |" in s)
        return dict(zip([x.strip() for x in bas.strip("|").split("|")], [x.strip() for x in s.strip("|").split("|")]))

    def bekle(self, kod, durum, aciklama="", etiket="[@a]"):
        self.assertEqual(self.calistir(), kod, self.cikti + self.hata)
        s = self.satir(etiket)
        self.assertEqual(s["Durum"].strip("*"), durum, s)
        self.assertIn(aciklama, s["Açıklama"])
        return s


class Durumlar(KunyeTesti):
    def test_dogru_doi(self):
        self.yaz(f"- [@a] {KUNYE} doi:{DOI}")
        self.kayitlar[DOI] = crossref()
        s = self.bekle(0, "doğru")
        self.assertEqual((s["İlk yazar"], s["Yıl"], s["Başlık"], s["Dergi (bilgi)"]), ("doğru", "doğru", "doğru (%100)", "uyuşuyor"))
        self.assertIn("Bildirilecek sınır yok.", self.rapor)
        self.assertEqual(self.rapor.rstrip().splitlines()[-1], "<!-- RAPOR SONU -->")

    def test_dogru_doi_ve_pmid_ayni_eser(self):
        self.yaz(f"- [@a] {KUNYE} doi:{DOI}. PMID: {PMID}")
        self.kayitlar.update({DOI: crossref(), PMID: pubmed()})
        self.bekle(0, "doğru")

    def test_uyari(self):
        for ad, kunye, kayit, neden in (
                ("yıl 1 fark", KUNYE, crossref(2021), "yıl 2020, kayıtta 2021"),
                ("yazar sırası", KUNYE, crossref(yazar="Deneme"), "ilk sırada görünmüyor"),
                ("başlık %50–80", KUNYE, crossref(baslik=BASLIK + " ek bambaşka sözler"), "başlık örtüşmesi"),
                ("yıl yok", f"Örnekoğlu A. {BASLIK}. Örnek Dergi.", crossref(), "yıl bulunamadı")):
            with self.subTest(ad=ad):
                self.yaz(f"- [@a] {kunye} doi:{DOI}")
                self.kayitlar[DOI] = kayit
                self.bekle(0, "uyarı", neden)

    def test_uyusmaz(self):
        for ad, kayit, neden in (("yazar yok", crossref(yazar="Başkası"), "künyede yok"),
                                 ("yıl 2 fark", crossref(2022), "yıl 2020, kayıtta 2022"),
                                 ("başka başlık", crossref(baslik="Bütünüyle farklı konuda yazılmış makale"), "başlık örtüşmesi")):
            with self.subTest(ad=ad):
                self.yaz(f"- [@a] {KUNYE} doi:{DOI}")
                self.kayitlar[DOI] = kayit
                self.bekle(1, "uyuşmaz", neden)

    def test_pmid_kaydindaki_doi_farkli(self):
        self.yaz(f"- [@a] {KUNYE} doi:{DOI}. PMID: {PMID}")
        self.kayitlar.update({DOI: crossref(), PMID: pubmed(doi="10.5555/baska.2")})
        self.bekle(1, "uyuşmaz", "10.5555/baska.2")

    def test_bulunamadi(self):
        for kimlik in (f"doi:{DOI}", f"PMID: {PMID}"):
            with self.subTest(kimlik=kimlik):
                self.yaz(f"- [@a] {KUNYE} {kimlik}")
                self.bekle(1, "Crossref/PubMed'de bulunamadı", "kanıtı değil")

    def test_kimliksiz(self):
        self.yaz(f"- [@a] {KUNYE}")
        self.bekle(3, "kimliksiz", "elle doğrulanmalı")
        self.assertEqual(self.cagrilar, [])
        self.assertIn("Kimliksiz künye (1)", self.cikti)

    def test_kritik_kismiden_onceliklidir(self):
        self.yaz(f"- [@a] {KUNYE} doi:{DOI}", f"- [@b] {KUNYE}")
        self.assertEqual(self.calistir(), 1)

    def test_kurum_yazari_kisaltmasi_uyusmaz_sayilmaz(self):
        self.yaz(f"- [@a] ÖAK. {BASLIK}. 2020. doi:{DOI}")
        self.kayitlar[DOI] = crossref(author=[{"sequence": "first", "name": "Örnek Araştırma Kurumu"}])
        self.assertEqual(self.calistir(), 0)
        self.assertNotIn("uyuşmaz", self.satir()["Durum"])


class GeriCekilme(KunyeTesti):
    def test_geri_cekilmis_yayin_kritik(self):
        bildirim = {"type": "retraction", "DOI": "10.5555/geri.9", "updated": {"date-parts": [[2021]]}}
        for ad, kimlik, kayit in (
                ("updated-by", DOI, crossref(**{"updated-by": [bildirim]})),
                ("relation", DOI, crossref(relation={"is-retracted-by": [{"id": "10.5555/geri.9"}]})),
                ("PubMed bağlantısı", PMID, pubmed(references=[{"reftype": "Retraction in", "refsource": "Örnek Derg. 2021", "pmid": "999000009"}])),
                ("PubMed türü", PMID, pubmed(pubtype=["Retracted Publication"]))):
            with self.subTest(ad=ad):
                self.yaz(f"- [@a] {KUNYE} " + (f"doi:{DOI}" if kimlik == DOI else f"PMID: {PMID}"))
                self.kayitlar = {kimlik: kayit}
                self.assertEqual(self.calistir(), 1)
                self.assertIn("GERİ ÇEKİLMİŞ", self.satir()["Durum"])
                self.assertIn("geri çekilmiş yayın 1", self.rapor)

    def test_bildirimin_kendisi_kritik_degil(self):
        self.yaz(f"- [@a] {KUNYE} doi:{DOI}")
        self.kayitlar[DOI] = crossref(**{"update-to": [{"type": "retraction", "DOI": "10.5555/asil.1"}]})
        self.assertIn("geri çekme bildirimi (yayının kendisi değil)", self.bekle(0, "doğru")["Yayın sonrası"])

    def test_duzeltme_ve_endise_yazilir(self):
        for tur, soz in (("erratum", "düzeltme"), ("expression_of_concern", "endişe bildirimi")):
            with self.subTest(tur=tur):
                self.yaz(f"- [@a] {KUNYE} doi:{DOI}")
                self.kayitlar[DOI] = crossref(**{"updated-by": [{"type": tur, "DOI": "10.5555/ek.1"}]})
                self.assertIn(soz, self.bekle(0, "doğru")["Yayın sonrası"])


class Okuma(KunyeTesti):
    def kimlikler(self, *satirlar):
        self.yaz(*satirlar)
        return [(k.etiket, [x.deger for x in k.kimlikler]) for k in self.m.kunyeleri_oku(self.birim)[0]]

    def test_dipnot_ve_girintili_devam(self):
        self.assertEqual(self.kimlikler("[^b1a-1]: Örnekoğlu A. Deneme.", f"    2020. doi:{DOI}", "", f"- [@a] {KUNYE}", f"  PMID: {PMID}"),
                         [("b1a-1", [DOI]), ("a", [PMID])])

    def test_yorum_ve_kod_blogu_okunmaz(self):
        self.assertEqual(self.kimlikler(f"<!--\n- [@x] doi:{DOI}\n-->", "```", f"- [@y] doi:{DOI}", "```", f"- [@a] doi:{DOI}"), [("a", [DOI])])

    def test_doi_temizligi(self):
        for yazim, doi in ((r"doi:10.5555/ornek\_1\(2\)", "10.5555/ornek_1(2)"), ("doi:10.5555/or\u00adnek\u200b.1.", DOI),
                           ("(https://doi.org/10.5555%2FOrnek.1)", DOI), ("<https://dx.doi.org/10.5555/ornek.1>.", DOI),
                           ("doi:10.5555/s0000-0000(20)30183-5.", "10.5555/s0000-0000(20)30183-5"), (f"**doi:{DOI}**", DOI)):
            with self.subTest(yazim=yazim):
                self.assertEqual(self.kimlikler(f"- [@a] {KUNYE} {yazim}"), [("a", [doi])])

    def test_acili_ayrac_tasiyan_eski_doi(self):
        # SICI biçimli eski DOI'ler "<…>" taşır; bağlantıda %3C diye yazılır.
        self.assertEqual(self.kimlikler("- [@a] https://doi.org/10.5555/(SICI)0000-0000(2020)1:1%3C1::AID-ORNEK1%3E3.0.CO;2-X"),
                         [("a", ["10.5555/(sici)0000-0000(2020)1:1<1::aid-ornek1>3.0.co;2-x"])])

    def test_bom_ve_windows_satir_sonu(self):
        self.yaz(f"- [@a] {KUNYE}", f"  doi:{DOI}")
        self.birim.write_bytes(b"\xef\xbb\xbf" + self.birim.read_bytes().replace(b"\n", b"\r\n"))
        self.kayitlar[DOI] = crossref()
        self.bekle(0, "doğru")

    def test_cok_eserli_dipnot(self):
        """Her kimlik kendi eseriyle karşılaştırılır; DOI ile PMID aynı eser varsayılmaz."""
        ikinci = "Kurmaca C. Başka konuda uydurulmuş ikinci örnek makale. Deneme Dergisi. 2015;2(1):3-8."
        kayit2 = pubmed(doi="10.5555/ornek.2", authors=[{"name": "Kurmaca C", "authtype": "Author"}], pubdate="2015",
                        title="Başka konuda uydurulmuş ikinci örnek makale")
        for ayrac in ("; ", ". Ayrıca bkz. "):
            with self.subTest(ayrac=ayrac):
                self.yaz(f"[^b1a-1]: {KUNYE} doi:{DOI}{ayrac}{ikinci} PMID: {PMID}")
                self.kayitlar.update({DOI: crossref(), PMID: kayit2})
                self.bekle(0, "doğru", etiket="[^b1a-1]")

    def test_basliktaki_parantezli_yil(self):
        # Vancouver künyesinde başlıktaki "(1918)" yayın yılı sayılmamalı.
        self.yaz(f"- [@a] {KUNYE.replace('deneme.', 'deneme (1918).')} doi:{DOI}")
        self.kayitlar[DOI] = crossref(baslik=BASLIK + " (1918)")
        self.bekle(0, "doğru")


class Kismi(KunyeTesti):
    def test_cevrimdisi(self):
        self.yaz(f"- [@a] {KUNYE} doi:{DOI}", f"- [@b] {KUNYE}")
        self.assertEqual(self.calistir(self.birim, "--cevrimdisi"), 3)
        self.assertEqual(self.cagrilar, [])
        self.assertEqual((self.satir("[@a]")["Kimlik"], self.satir("[@a]")["Durum"]), (f"DOI {DOI}", "çevrimdışı"))
        self.assertEqual(self.satir("[@b]")["Durum"], "kimliksiz")
        for metin in (self.cikti, self.rapor):
            self.assertIn("Çevrimdışı çalıştırıldı", metin)

    def test_hic_kunye_yok(self):
        self.yaz("Künyesiz metin.")
        self.assertEqual(self.calistir(), 3)
        self.assertIn("Künye bulunamadı", self.cikti)

    def test_kapanmamis_kod_citi(self):
        self.yaz("```", f"- [@a] {KUNYE} doi:{DOI}")
        self.assertEqual(self.calistir(), 3)
        self.assertIn("kapanmamış ``` kod çiti", self.cikti)

    def test_bildirim_blogu_ekranda_ve_raporda_ayni(self):
        self.yaz(f"- [@a] {KUNYE}")
        self.calistir()
        blok = self.cikti.split("KULLANICIYA BİLDİRİLECEKLER\n", 1)[1].strip()
        self.assertTrue(blok.startswith("- **Kimliksiz künye"))
        self.assertIn(blok, self.rapor.split("## KULLANICIYA BİLDİRİLECEKLER", 1)[1])


class Yanit:
    """urlopen yanıtı yerine geçer."""

    def __init__(self, govde):
        self.status, self.govde = 200, govde

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self):
        return self.govde


class Ag(KunyeTesti):
    """Istemci'nin kendisi: bağlantı katmanı ve saat taklit edilir."""

    def calistir_ag(self, *olaylar):
        """olaylar: her istekte sırayla döner (son olay yinelenir): Exception ya da bayt gövde."""
        self.istekler, saat = [], [0.0]
        olaylar = list(olaylar)

        class Acici:
            def open(_, istek, timeout=None):
                self.istekler.append((istek.full_url, timeout, saat[0]))
                o = olaylar.pop(0) if len(olaylar) > 1 else olaylar[0]
                if isinstance(o, Exception):
                    raise o
                return Yanit(o)

        def uyu(sn):
            saat[0] += sn
        with mock.patch.object(self.m.urllib.request, "build_opener", lambda *a: Acici()), \
                mock.patch.object(self.m.time, "sleep", uyu), mock.patch.object(self.m.time, "monotonic", lambda: saat[0]):
            return self.calistir(self.birim, taklit=False)

    def http(self, kod):
        e = urllib.error.HTTPError("https://api.crossref.org/", kod, "örnek", {}, io.BytesIO())
        self.addCleanup(e.close)
        return e

    def test_ag_yoksa_cokmez_ve_uc_hatadan_sonra_durur(self):
        self.yaz(*(f"- [@a{i}] {KUNYE} doi:10.5555/ornek.{i}" for i in range(5)))
        self.assertEqual(self.calistir_ag(urllib.error.URLError("bağlantı yok")), 3)
        self.assertEqual(len(self.istekler), 6)                     # üç DOI, her biri bir tekrarla
        self.assertEqual({t for _, t, _ in self.istekler}, {20})
        self.assertIn("| ağ hatası | 5 |", self.rapor)
        self.assertIn("bağlantı yok", self.cikti)
        zamanlar = [z for _, _, z in self.istekler]
        self.assertTrue(all(b - a >= 0.5 for a, b in zip(zamanlar, zamanlar[1:])), zamanlar)

    def test_gecici_hatadan_sonra_tekrar(self):
        self.yaz(f"- [@a] {KUNYE} doi:{DOI}")
        self.assertEqual(self.calistir_ag(self.http(503), json.dumps({"message": crossref()}).encode()), 0)
        self.assertEqual(len(self.istekler), 2)

    def test_istekler_arasi_en_az_yarim_saniye(self):
        self.yaz(*(f"- [@a{i}] {KUNYE} doi:10.5555/ornek.{i}" for i in range(3)))
        self.assertEqual(self.calistir_ag(json.dumps({"message": crossref()}).encode()), 0)
        zamanlar = [z for _, _, z in self.istekler]
        self.assertEqual(len(zamanlar), 3)
        self.assertTrue(all(b - a >= 0.5 for a, b in zip(zamanlar, zamanlar[1:])), zamanlar)

    def test_404_bulunamadi_tekrarsiz(self):
        self.yaz(f"- [@a] {KUNYE} doi:{DOI}")
        self.assertEqual(self.calistir_ag(self.http(404)), 1)
        self.assertEqual(len(self.istekler), 1)
        self.assertIn("bulunamadı", self.satir()["Durum"])

    def test_yalniz_kimlik_gonderilir(self):
        self.yaz(f"- [@a] {KUNYE} doi:{DOI} PMID: {PMID}")
        self.calistir_ag(json.dumps({"message": crossref(), "result": {PMID: pubmed()}}).encode())
        adresler = [u for u, _, _ in self.istekler]
        self.assertEqual([urllib.parse.urlsplit(u).hostname for u in adresler], ["api.crossref.org", "eutils.ncbi.nlm.nih.gov"])
        self.assertTrue(adresler[0].endswith("/works/" + urllib.parse.quote(DOI, safe="")))
        self.assertEqual(urllib.parse.parse_qs(urllib.parse.urlsplit(adresler[1]).query), {"db": ["pubmed"], "id": [PMID], "retmode": ["json"]})

    def test_beklenmedik_yanit_ag_hatasidir(self):
        self.yaz(f"- [@a] {KUNYE} doi:{DOI}")
        for govde in (b"<html>", b"[]", b'{"message": []}', b'{"message": {"author": "x"}}'):
            with self.subTest(govde=govde):
                self.assertEqual(self.calistir_ag(govde), 3)
                self.assertEqual(self.satir()["Durum"], "ağ hatası")

    def test_baska_makineye_yonlendirme_reddedilir(self):
        istek = urllib.request.Request("https://api.crossref.org/works/x")
        y = self.m.AyniMakine()
        for hedef in ("https://ornek.invalid/x", "http://api.crossref.org/x"):
            with self.subTest(hedef=hedef), self.assertRaises(urllib.error.URLError):
                y.redirect_request(istek, None, 302, "", {}, hedef)
        self.assertIsNotNone(y.redirect_request(istek, None, 302, "", {}, "https://api.crossref.org/works/y"))


class GirdiHatasi(KunyeTesti):
    def cikis_2(self, soz, *arg):
        self.assertEqual(self.calistir(*arg), 2, self.cikti)
        self.assertIn(soz, self.hata)

    def test_okunamayan_dosya(self):
        for ad, icerik, soz in (("yok", None, "dosya yok"), ("bos", b" \n", "dosya boş"), ("utf8", "şğı".encode("cp1254"), "UTF-8"),
                                ("ikili", b"a\x00b", "ikili")):
            with self.subTest(ad=ad):
                if icerik is not None:
                    self.birim.write_bytes(icerik)
                self.cikis_2(soz)
                self.assertIn("**Betik hata verdi:**", self.rapor)
                self.assertEqual(self.rapor.rstrip().splitlines()[-1], "<!-- RAPOR SONU -->")

    def test_eski_rapor_gecersiz_kilinir(self):
        self.yaz(f"- [@a] {KUNYE} doi:{DOI}")
        self.kayitlar[DOI] = crossref()
        self.assertEqual(self.calistir(), 0)
        self.birim.unlink()
        self.cikis_2("dosya yok")
        self.assertNotIn("Kritik bulgu yok", self.rapor)

    def test_varsayilan_rapor_yeri_yok(self):
        self.yaz(f"- [@a] {KUNYE}")
        (self.kok / "_yonetim").rmdir()
        self.cikis_2("varsayılan rapor yeri yok")


class RaporYolu(KunyeTesti):
    def setUp(self):
        super().setUp()
        self.yaz(f"- [@a] {KUNYE} doi:{DOI}")
        self.kayitlar[DOI] = crossref()

    def korunur(self, rapor, korunan, *arg, neden="girdi veya önbellek"):
        once = korunan.read_bytes()
        self.assertEqual(self.calistir(self.birim, "--rapor", rapor, *arg), 2, self.cikti)
        self.assertIn(neden, self.hata)
        self.assertEqual(korunan.read_bytes(), once)

    def test_girdinin_uzerine_yazilmaz(self):
        self.korunur(self.birim, self.birim)

    def test_baglantiyla_da_yazilmaz(self):
        # İlk satırı rapor başlığına benzeyen girdi bile korunur.
        self.birim.write_text("# Künye doğrulama notlarım\n\n" + self.birim.read_text(encoding="utf-8"), encoding="utf-8")
        for ad, bagla in (("sembolik.md", os.symlink), ("sabit.md", os.link)):
            with self.subTest(ad=ad):
                bagla(str(self.birim), str(self.kok / ad))
                self.korunur(self.kok / ad, self.birim)

    def test_onbellegin_uzerine_yazilmaz(self):
        o = self.kok / "onbellek.json"
        self.assertEqual(self.calistir(self.birim, "--onbellek", o), 0)
        self.korunur(o, o, "--onbellek", o)

    def test_baska_dosyanin_uzerine_yazilmaz(self):
        baska = self.kok / "notlar.md"
        baska.write_text("# Notlarım\n", encoding="utf-8")
        self.korunur(baska, baska, neden="raporu olmayan")

    def test_kendi_eski_raporu_yenilenir(self):
        eski = self.kok / "eski.md"
        eski.write_text("# Künye doğrulama — eski\n\neski içerik\n", encoding="utf-8")
        self.assertEqual(self.calistir(self.birim, "--rapor", eski), 0)
        self.assertNotIn("eski içerik", eski.read_text(encoding="utf-8"))

    def test_rapor_adi(self):
        ikinci = self.birim.with_name("B1b_ornek.md")
        shutil.copy(str(self.birim), str(ikinci))
        for arg, ad in (((self.birim,), "B1a_ornek"), ((self.birim, ikinci), "toplu"), ((self.birim, "--kapsam", "B1a"), "B1a")):
            with self.subTest(ad=ad):
                self.assertEqual(self.calistir(*arg), 0)
                self.assertTrue((self.kok / f"_yonetim/denetim/kunye_dogrulama_{ad}.md").exists())

    def test_metin_dosyasi_degismez(self):
        once = self.birim.read_bytes()
        self.calistir()
        self.assertEqual(self.birim.read_bytes(), once)


class Onbellek(KunyeTesti):
    def setUp(self):
        super().setUp()
        self.yaz(f"- [@a] {KUNYE} doi:{DOI}")
        self.onbellek = self.kok / "_araclar/kunye_onbellek.json"

    def sorgu_sayisi(self):
        self.cagrilar.clear()
        self.kod = self.calistir(self.birim, "--onbellek", self.onbellek)
        return len(self.cagrilar)

    def yaslandir(self, gun):
        v = json.loads(self.onbellek.read_text(encoding="utf-8"))
        v["DOI"][DOI]["tarih"] = (datetime.date.today() - datetime.timedelta(days=gun)).isoformat()
        self.onbellek.write_text(json.dumps(v), encoding="utf-8")

    def test_bulunan_30_gun_bulunamayan_7_gun_saklanir(self):
        for kayit, sinir, kod in ((crossref(), 30, 0), (None, 7, 1)):
            with self.subTest(sinir=sinir):
                self.kayitlar[DOI] = kayit
                if self.onbellek.exists():
                    self.onbellek.unlink()
                self.assertEqual((self.sorgu_sayisi(), self.kod), (1, kod))
                for gun, sorgu in ((0, 0), (sinir, 0), (sinir + 1, 1), (-1, 1)):       # -1: gelecek tarihli kayıt
                    self.yaslandir(gun)
                    self.assertEqual((self.sorgu_sayisi(), self.kod), (sorgu, kod), f"{gun} gün")

    def test_bozuk_kayit_yeniden_sorgulanir(self):
        self.kayitlar[DOI] = crossref()
        self.sorgu_sayisi()
        v = json.loads(self.onbellek.read_text(encoding="utf-8"))
        v["DOI"][DOI]["ozet"] = {"yazar": 5}
        self.onbellek.write_text(json.dumps(v), encoding="utf-8")
        self.assertEqual((self.sorgu_sayisi(), self.kod), (1, 0))
        self.assertIn("1 bozuk kayıt yok sayıldı", self.rapor)

    def test_ag_hatasi_saklanmaz(self):
        self.kayitlar[DOI] = self.m.AgHatasi("örnek hata")
        self.assertEqual((self.sorgu_sayisi(), self.kod), (1, 3))
        self.kayitlar[DOI] = crossref()
        self.assertEqual((self.sorgu_sayisi(), self.kod), (1, 0))

    def test_baska_json_dosyasi_korunur(self):
        self.onbellek.write_text('{"onemli": 1}', encoding="utf-8")
        self.sorgu_sayisi()
        self.assertEqual((self.kod, self.onbellek.read_text(encoding="utf-8")), (2, '{"onemli": 1}'))


class KomutSatiri(KunyeTesti):
    def test_surec_cikis_kodlari(self):
        """Gerçek süreç olarak, ağa çıkmayan yollarla."""
        self.yaz(f"- [@a] {KUNYE} doi:{DOI}")
        for arg, kod in (((str(self.birim), "--cevrimdisi"), 3), ((str(self.kok / "yok.md"), "--cevrimdisi"), 2), ((), 2)):
            with self.subTest(arg=arg):
                s = subprocess.run([sys.executable, "-B", str(self.betik), *arg], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   encoding="utf-8", env={"PATH": os.environ["PATH"], "PYTHONIOENCODING": "utf-8"})
                self.assertEqual(s.returncode, kod, s.stderr)


if __name__ == "__main__":
    unittest.main()
