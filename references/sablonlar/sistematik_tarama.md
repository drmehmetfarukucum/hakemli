# Şablon: Sistematik tarama (protokol § J)

## Ne zaman, kim

- Sistematik derleme ve meta-analizde; tezde "literatürde boşluk var" iddiasının dayanağı olan taramada. Anlatısal derlemede gerekmez (SANRA yeterlidir).
- Aşama 1'deki serbest akışlar kapsamı belirler; bu akış Aşama 2'den önce başlar, Yöntem ve Bulgular birimleri bu dosyalara dayanır.
- Bütün dosyalar `research_notes/sistematik/` altındadır. Sayılar dosyalardan betikle üretilir; hiçbir sayı bellekten yazılmaz.
- Her eleme ve veri çıkarma adımını iki bağımsız ajan yapar (temiz bağlam, `effort: max`, birbirinin çıktısını görmeden). Uyuşmazlığı üçüncü bir ajan veya kullanıcı çözer. Ajan elemesinin insan örneklemiyle sınanması ve Yöntem'de nasıl anlatılacağı protokol § J madde 4'tedir.

| Adım | Kim | Çıktı |
|---|---|---|
| 1. Protokol | Ajan taslak yazar, kullanıcı onaylar | `protokol.md` (PRISMA-P maddeleriyle) |
| 2. Arama | Ajan; ücretli veri tabanında kullanıcı | `arama_gunlugu.md`, `ham/<veritabanı>.ris` veya `.csv` (betik `.nbib`, `.enw`, `.bib` ile Web of Science düz metnini de sayar); veri tabanı dışından bulunanlar `diger_kayitlar.csv` |
| 3. Tekilleştirme | Betik | `kayitlar.csv` (tekil), `tekillestirme.md` (kaç kayıt düştü, hangi kurala göre), varsa `tarama_oncesi_cikarilan.csv` |
| 4. Başlık–özet elemesi | İki ajan (200'den çok kayıtta her parçaya ayrı iki ajan), sonra uzlaşma; kullanıcı rastgele bir örneklemi ayrıca eler | `eleme_baslik_ozet.csv` |
| 5. Tam metinleri bulma | Ajan; ücretli erişimde kullanıcı | `tam_metin/<kayit_id>.pdf` |
| 6. Tam metin elemesi | İki ajan, sonra uzlaşma; son karar kullanıcının | `eleme_tam_metin.csv` (dışlama gerekçeli) |
| 7. Veri çıkarma ve yanlılık riski | İki ajan, sonra uzlaşma | `veri_cikarma.csv`, `yanlilik_riski.csv` |
| 8. Sayılar | Betik | `prisma_sayilari.md` |
| 9. Sentez | Yazar; meta-analizde kod ve veri | `analiz/` (kod, veri, çıktı); yöntem denetçisi yeniden çalıştırır ve ana sonuçları kendi koduyla hesaplar |

## Doldurulacaklar

| Yer tutucu | Ne yazılır |
|---|---|
| `{{SORU}}` | PICO/PECO biçiminde soru. |
| `{{OLCUTLER}}` | Dahil etme ve dışlama ölçütleri (çalışma türü, popülasyon, maruziyet, sonlanım, dil, yıl). |
| `{{VERITABANLARI}}` | PubMed/MEDLINE, Embase, Web of Science, Scopus, Cochrane, TR Dizin … ve erişim yolu. |
| `{{ARAC}}` | Yanlılık riski aracı: RoB 2, ROBINS-I, Newcastle–Ottawa, JBI. |
| `{{A_VEYA_B}}` | `A` veya `B`; iki ajan birbirinin harfini ve dosyasını bilmez. |
| `{{KAYIT_DOSYASI}}` | `kayitlar.csv`; kayıtlar bölündüyse ajanın parçası (`parca/kayitlar_001.csv`). |
| `{{PARCA}}` | Kayıtlar bölünmediyse boş; bölündüyse parçanın numarası (`_001`); sonradan eklenen kayıtlarda `_ek1`. |
| `{{ASAMA}}`, `{{ASAMA_TALIMATI}}` | `baslik_ozet` veya `tam_metin`; talimat metinleri eleme brifinin altındadır. |

## Arama brifi

```markdown
Sen "{{BASLIK}}" çalışmasının arama ajanısın. Soru: {{SORU}}. Ölçütler: {{OLCUTLER}}. Veri tabanları: {{VERITABANLARI}}.

1. Her veri tabanı için arama dizisini yaz (kontrollü sözcükler, ör. MeSH, ve serbest sözcükler; alan etiketleri). Diziyi `research_notes/sistematik/arama_gunlugu.md`'ye tam metniyle, tarih, filtre ve sonuç sayısıyla yaz.
2. Erişebildiğin veri tabanında aramayı çalıştır, sonuçları `ham/` altına RIS veya CSV olarak kaydet. PubMed eklentisi yoksa E-utilities (esearch, efetch) kullanılabilir. Ücretli veri tabanı için diziyi hazırla, aramayı kullanıcının yapacağını ve dosyayı nereye koyacağını yaz.
3. Sonuç sayısını uydurma; çalıştıramadığın aramaya sayı yazma.
4. Veri tabanı dışından bulduğun kayıtları (kaynakça taraması, web sitesi, kurum, uzman önerisi) `ham/` klasörüne ve `kayitlar.csv`'ye koyma; `diger_kayitlar.csv`'ye yaz (kayit_id, yol, başlık, yıl, DOI, PMID; kayit_id `D1`, `D2` …). `kayitlar.csv`'de zaten bulunan eseri yeniden yazma. Nereye, hangi tarihte baktığını arama günlüğüne ekle.
Son yanıtın en fazla 100 kelime: veri tabanı başına sayı ve kullanıcıdan beklenenler.
```

**Veri tabanı dışından bulunan kayıtlar** başlık–özet elemesine girmez; iki ajanın tam metin elemesine doğrudan girer ve PRISMA 2020 akış şemasında "diğer yöntemler" sütununda gösterilir. Kaynakça taraması, dahil edilen raporlar belli olunca yapılır; oradan gelen kayıtlar tam metin elemesine ek dosyayla girer (`eleme_tam_metin_A_ek1.csv` ve `_B_ek1.csv`). Aynı eser iki listede birden bulunmaz: DOI veya PMID aynıysa sayım betiği durur, yalnız başlık ve yıl aynıysa uyarır ve kayda elle bakılır. Sayı, veri tabanlarında çıkmamış kayıtları gösterir; Yöntem'de böyle anlatılır.

## Kayıtları bölme (200'den çok kayıtta)

Uzun bir listede ajanın bağlamı dolabilir ve son kayıtlar ilkler kadar dikkatli okunmayabilir. Kayıt sayısı 200'ü aşarsa `kayitlar.csv` 100–200 kayıtlık parçalara bölünür (öneri: 150; özetler uzunsa daha az). Her parçayı temiz bağlamlı iki yeni ajan eler ve kendi dosyasına yazar (`eleme_baslik_ozet_A_001.csv`). Birleştirme betiği parçaları toplar; eksik kalan veya iki parçada birden bulunan kayıtta durur. Parçalar dalgalar hâlinde başlatılır ve her dalgadan önce kotaya bakılır (protokol § 10).

```python
# research_notes/sistematik/ altında çalıştır: python3 -I parcala.py 150
import csv, pathlib, sys
boy = sys.argv[1] if len(sys.argv) > 1 else "150"
if not boy.isdecimal() or int(boy) < 1:
    sys.exit(f"HATA: parça büyüklüğü pozitif bir tam sayı olmalı: {boy!r}")
boy = int(boy)
with open("kayitlar.csv", encoding="utf-8-sig", newline="") as f:
    satirlar = [s for s in csv.reader(f) if any(s)]
baslik, kayitlar = satirlar[:1], satirlar[1:]
if not kayitlar:
    sys.exit("HATA: kayitlar.csv içinde kayıt yok")
klasor = pathlib.Path("parca")
klasor.mkdir(exist_ok=True)
if any(klasor.glob("kayitlar_*.csv")):
    sys.exit("HATA: parca/ klasöründe önceki bölmeden kalan dosyalar var; önce onları arşivleyin")
bolum = [kayitlar[i:i + boy] for i in range(0, len(kayitlar), boy)]
for n, parca in enumerate(bolum, 1):
    with open(klasor / f"kayitlar_{n:03d}.csv", "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(baslik + parca)
print(f"{len(kayitlar)} kayıt · {len(bolum)} parça")
```

## Eleme brifi (iki ajana ayrı ayrı)

```markdown
Sen bağımsız bir eleme değerlendiricisisin (değerlendirici {{A_VEYA_B}}). Öbür değerlendiricinin kararlarını görmüyorsun ve aramaman gerekiyor.

Ölçütler: {{OLCUTLER}}.
{{ASAMA_TALIMATI}}
Dışla kararının gerekçesi tektir: ölçütleri sırayla sına, takıldığı ilk ölçütü yaz.
Çıktı: `research_notes/sistematik/eleme_{{ASAMA}}_{{A_VEYA_B}}{{PARCA}}.csv` (kayit_id, karar, gerekce). Kayıt başına bir satır; başka satır ekleme. Başka dosyaya yazma.
Son yanıtın en fazla 60 kelime: toplam kayıt ve her karardan kaç tane.
```

Aşama talimatları:
- **`baslik_ozet`:** "Kayıtlar: `research_notes/sistematik/{{KAYIT_DOSYASI}}` (kayit_id, başlık, özet, yıl, DOI, PMID). Her kayıt için karar ver: dahil / dışla / belirsiz. Emin olmadığını dışlama, `belirsiz` yaz; tam metin aşamasında bakılır."
- **`tam_metin`:** "Kayıtlar: `eleme_baslik_ozet.csv`'de `uzlasma` değeri dahil veya belirsiz olanlar ve varsa `diger_kayitlar.csv`'dekilerin hepsi; orkestratör sana bir liste verdiyse yalnız o listedekiler. Her birinin metni `research_notes/sistematik/tam_metin/<kayit_id>.pdf`. Metnin kendisini oku, özetten karar verme. Karar: dahil / dışla; karar veremiyorsan `belirsiz` yaz ve nedenini belirt. Metni klasörde yoksa `ulaşılamadı` yaz; bu bir dışlama değildir."

**Uzlaşma:** Orkestratör iki dosyayı aşağıdaki betikle birleştirir. Uyuşan kararlar doğrudan geçer. Uyuşmayanları (ve tam metin aşamasında `belirsiz` kalanları) üçüncü bir ajan aynı brifle karara bağlar; sonuç `eleme_<aşama>_uzlasma.csv` dosyasına (kayit_id, karar, gerekce) yazılır ve betik yeniden çalıştırılır.

**Kullanıcının kararları** ayrı dosyadadır: `eleme_<aşama>_kullanici.csv` (kayit_id, karar, gerekce). Başlık–özet aşamasında bu dosyaya kullanıcının ajan kararlarını görmeden elediği rastgele örneklem girer; betik ajanların duyarlılığını bundan hesaplar. Tam metin aşamasında kullanıcının her kayıt için verdiği son karar girer. Kullanıcının kararı ajanlarınkinin önüne geçer ve orkestratör onun adına satır yazmaz; kullanıcı kararlarını sohbette söylediyse olduğu gibi aktarır. Kullanıcının örneklem dışında, ajan kararlarını gördükten sonra verdiği kararlar da (uyuşmayan veya sonradan değiştirdiği kayıt) bu dosyaya yazılır; dosyaya `orneklem` sütunu eklenir ve bu satırlara `hayır`, örneklem satırlarına `evet` yazılır. `hayır` satırları duyarlılık hesabına girmez; sütun yoksa bütün satırlar örneklem sayılır. Duyarlılık protokolde yazılı eşiğin altındaysa eleme durur: ölçütler netleştirilir, iki ajan elemeyi yeniden yapar, kullanıcı yeni bir örneklem eler.

```python
# research_notes/sistematik/ altında çalıştır: python3 -I uzlastir.py baslik_ozet   (sonra: tam_metin)
import csv, pathlib, sys
asama = sys.argv[1]
def oku(ad, zorunlu=True):
    if not zorunlu and not pathlib.Path(ad).exists():
        return {}
    with open(ad, encoding="utf-8-sig", newline="") as f:
        satirlar = list(csv.DictReader(f))
    sonuc = {s["kayit_id"].strip(): s for s in satirlar}
    if len(sonuc) != len(satirlar):
        sys.exit(f"HATA: {ad} dosyasında aynı kayıt için birden çok satır var")
    return sonuc
def ajan_kararlari(harf):   # tek dosya (…_A.csv), parçalar (…_A_001.csv) veya sonradan eklenenler (…_A_ek1.csv)
    ana = pathlib.Path(f"eleme_{asama}_{harf}.csv")
    dosyalar = ([ana] if ana.exists() else []) + sorted(pathlib.Path(".").glob(f"eleme_{asama}_{harf}_*.csv"))
    if not dosyalar:
        sys.exit(f"HATA: {ana} ve parçaları bulunamadı")
    sonuc = {}
    for p in dosyalar:
        parca = oku(p)
        ortak = sorted(set(parca) & set(sonuc))
        if ortak:
            sys.exit(f"HATA: {p} içindeki {len(ortak)} kayıt başka bir dosyada da var (birden çok karar): {ortak[:10]}")
        sonuc.update(parca)
    return sonuc
A, B = ajan_kararlari("A"), ajan_kararlari("B")
if set(A) != set(B):
    sys.exit(f"HATA: iki dosyadaki kayıtlar farklı: {sorted(set(A) ^ set(B))}")
if asama == "baslik_ozet" and pathlib.Path("kayitlar.csv").exists():   # iki ajanda da atlanan parça
    fark = sorted(set(oku("kayitlar.csv")) ^ set(A))
    if fark:
        sys.exit(f"HATA: elenen kayıtlar kayitlar.csv ile uyuşmuyor; {len(fark)} kayıt farklı: {fark[:10]}")
gecerli = {"dahil", "dışla", "belirsiz"} | ({"ulaşılamadı"} if asama == "tam_metin" else set())
U = oku(f"eleme_{asama}_uzlasma.csv", zorunlu=False)     # iki ajanın uyuşmadığı kayıtlar
K = oku(f"eleme_{asama}_kullanici.csv", zorunlu=False)   # kullanıcının kendi kararları; her zaman geçerlidir
fazla = sorted((set(U) | set(K)) - set(A))
if fazla:
    sys.exit(f"HATA: uzlaşma veya kullanıcı dosyasında, elemede olmayan kayıt var: {fazla}")
satirlar, acik, eski, ajan = [], [], [], {}
for k in A:
    a, b = A[k]["karar"].strip(), B[k]["karar"].strip()
    if not {a, b} <= gecerli:
        sys.exit(f"HATA: {k} kaydında geçersiz karar: {a!r}, {b!r}")
    for ad, X in (("uzlaşma", U), ("kullanıcı", K)):
        if k in X and X[k]["karar"].strip() not in gecerli:
            sys.exit(f"HATA: {k} kaydında geçersiz {ad} kararı: {X[k]['karar'].strip()!r}")
    kesin = a == b and not (asama == "tam_metin" and a == "belirsiz")
    if k in U and kesin and U[k]["karar"].strip() != a:
        eski.append(k)
    kaynak = U[k] if k in U and not kesin else A[k] if a == b else {"karar": "", "gerekce": ""}
    ajan[k] = kaynak["karar"].strip()
    son = K.get(k, kaynak)
    karar = son["karar"].strip()
    if not karar or (asama == "tam_metin" and karar == "belirsiz"):
        acik.append(k)
    satirlar.append([k, a, b, karar, son["gerekce"], "kullanıcı" if k in K else "ajan" if karar else ""])
if eski:
    sys.exit(f"HATA: {len(eski)} kaydında iki ajan uyuşuyor ama uzlaşma dosyası başka karar taşıyor: {', '.join(eski)}\n"
             "Satır önceki bir turdan kaldıysa silinir; karar kullanıcınınsa _kullanici.csv dosyasına taşınır.")
with open(f"eleme_{asama}.csv", "w", encoding="utf-8", newline="") as f:
    csv.writer(f).writerows([["kayit_id", "karar_A", "karar_B", "uzlasma", "gerekce", "karar_veren"], *satirlar])
n = len(satirlar)
po = sum(s[1] == s[2] for s in satirlar) / n
pe = sum(sum(s[1] == x for s in satirlar) * sum(s[2] == x for s in satirlar) for x in gecerli) / n**2
print(f"Kayıt: {n} · uyuşma: %{100 * po:.1f} · Cohen kappa: " + (f"{(po - pe) / (1 - pe):.2f}" if pe < 1 else "hesaplanamaz (tek kategori)"))
for k in K:
    if (K[k].get("orneklem") or "").strip() not in {"", "evet", "hayır"}:
        sys.exit(f"HATA: {k} kaydında orneklem değeri evet veya hayır olmalı")
ornek = [k for k in K if ajan[k] and (K[k].get("orneklem") or "").strip() != "hayır"]   # duyarlılığa yalnız ajan kararı görülmeden verilenler girer
if asama == "tam_metin":   # kullanıcı ajan kararlarını görmüş olabilir; duyarlılık hesaplanmaz
    print(f"Kullanıcının karar verdiği kayıt: {len(K)} · ajanlardan farklı: {sum(K[k]['karar'].strip() != ajan[k] for k in ornek)}")
    bekleyen = [s[0] for s in satirlar if s[5] != "kullanıcı" and s[3] != "ulaşılamadı"]
    if bekleyen:
        print(f"UYARI: kullanıcının son kararını bekleyen {len(bekleyen)} kayıt: {', '.join(bekleyen)}")
elif not ornek:
    print("UYARI: kullanıcı örneklemi yok; ajan elemesi insan kararıyla sınanmadı")
else:
    gecen = [k for k in ornek if K[k]["karar"].strip() != "dışla"]
    yakalanan = sum(ajan[k] != "dışla" for k in gecen)
    print(f"Kullanıcı örneklemi: {len(ornek)} kayıt · ajanların duyarlılığı: "
          + (f"{yakalanan}/{len(gecen)} (%{100 * yakalanan / len(gecen):.1f})" if gecen else "hesaplanamaz (kullanıcının geçirdiği kayıt yok)"))
if acik:
    sys.exit(f"Karara bağlanacak {len(acik)} kayıt: {', '.join(acik)}")
```

Uyuşma oranı, kappa ve duyarlılık `prisma_sayilari.md`'ye yazılır; ilk ikisi "iki yapay zekâ ajanı arasında" kaydını taşır ve insanlar arası uyum gibi sunulmaz.

## Veri çıkarma ve yanlılık riski

Form önceden yazılır (`kayit_id`, aynı araştırmanın raporlarında aynı olan `calisma_id`, ülke, tasarım, örneklem, maruziyet ve sonlanım tanımları, etki ölçüsü ve güven aralığı, düzeltilen karıştırıcılar). İki ajan aynı formu bağımsız doldurur; farklar tam metinden üçüncü bir ajanla çözülür. Yanlılık riski {{ARAC}} ile aynı biçimde değerlendirilir. Tam metnine ulaşılamayan rapor dışlananlara katılmaz; PRISMA 2020 akış şemasında "ulaşılamayan raporlar" kutusunda ayrı gösterilir ve özetinden veri çıkarılmaz.

## PRISMA sayıları (betik)

```python
# research_notes/sistematik/ altında çalıştır: python3 -I prisma_say.py
import csv, pathlib, re, sys
from collections import Counter
def oku(ad):
    with open(ad, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
def dur(kosul, mesaj):
    if not kosul:
        sys.exit(f"HATA: {mesaj}")
def tek(satirlar, ad):
    kimlik = [s["kayit_id"].strip() for s in satirlar]
    cift = sorted(k for k, n in Counter(kimlik).items() if n > 1)
    dur(not cift, f"{ad} dosyasında aynı kayıt için birden çok satır var: {cift}")
    return dict(zip(kimlik, satirlar))
# RIS · PubMed · Web of Science (düz metin) · EndNote · BibTeX: her kaydın ilk satırı
KAYIT = re.compile(r"TY  -|PMID-|PT [A-Z]\s*$|%0 |@(?!comment|string|preamble)[a-z]+\s*\{", re.I)
ham = {}
for p in sorted(pathlib.Path("ham").iterdir()):
    if p.name.startswith("."):
        continue
    if p.suffix.lower() == ".csv":
        ham[p.name] = len(oku(p))
    elif p.suffix.lower() in (".ris", ".nbib", ".txt", ".ciw", ".enw", ".bib"):
        metin = p.read_text(encoding="utf-8-sig", errors="replace")
        ham[p.name] = sum(bool(KAYIT.match(s)) for s in metin.splitlines())
        dur(ham[p.name] or not metin.strip(), f"ham/{p.name} dolu ama içinde tanınan kayıt yok; dosyayı RIS veya CSV olarak yeniden dışa aktarın")
    else:
        print(f"UYARI: ham/{p.name} sayılmadı (tanınmayan uzantı)")
kayitlar = tek(oku("kayitlar.csv"), "kayitlar.csv")
tekil = set(kayitlar)
# Veri tabanı dışından bulunanlar (varsa): başlık–özet elemesine girmez, akış şemasında ayrı sütundadır.
diger = tek(oku("diger_kayitlar.csv"), "diger_kayitlar.csv") if pathlib.Path("diger_kayitlar.csv").exists() else {}
def eser(s):
    deger = {a.strip().lower(): v.strip().lower() for a, v in s.items() if a and isinstance(v, str)}
    return {(a, re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", deger[a])) for a in ("doi", "pmid") if deger.get(a)}
def ad_yil(s):   # DOI ve PMID yoksa: harf ve rakam dışı işaretler atılmış başlık ile yıl
    deger = {a.strip().lower(): v for a, v in s.items() if a and isinstance(v, str)}
    ad = re.sub(r"[\W_]+", "", (deger.get("başlık") or deger.get("title") or "").lower())
    return (ad, (deger.get("yıl") or deger.get("year") or "").strip()) if ad else None
gorulen, adlar, benzer = {x for s in kayitlar.values() for x in eser(s)}, {ad_yil(s): k for k, s in kayitlar.items() if ad_yil(s)}, []
for k, s in diger.items():
    dur(k not in tekil and not eser(s) & gorulen, f"diger_kayitlar.csv içindeki {k} zaten kayıtlı (kayit_id, DOI veya PMID aynı); aynı eser iki kez sayılmaz")
    dur((s.get("yol") or "").strip(), f"diger_kayitlar.csv içindeki {k} kaydının yol sütunu boş")
    gorulen |= eser(s)
    if ad_yil(s) in adlar:
        benzer.append(f"{k} ({adlar[ad_yil(s)]})")
    elif ad_yil(s):
        adlar[ad_yil(s)] = k
ozet = tek(oku("eleme_baslik_ozet.csv"), "eleme_baslik_ozet.csv")
tam = tek(oku("eleme_tam_metin.csv"), "eleme_tam_metin.csv")
bo, tm = ({k: s["uzlasma"] for k, s in x.items()} for x in (ozet, tam))
once = Counter(s["neden"].strip() or "NEDEN YOK" for s in oku("tarama_oncesi_cikarilan.csv")) if pathlib.Path("tarama_oncesi_cikarilan.csv").exists() else Counter()
dur(set(bo) == tekil, f"başlık–özet dosyası kayitlar.csv ile uyuşmuyor: {sorted(set(bo) ^ tekil)}")
dur(set(bo.values()) <= {"dahil", "dışla", "belirsiz"}, "başlık–özet dosyasında uzlasma sütunu boş veya geçersiz satır var")
aranan = {k for k, v in bo.items() if v != "dışla"} | set(diger)
dur(set(tm) == aranan, "tam metin dosyası başlık–özetten geçenlerle" + (" ve diger_kayitlar.csv ile" if diger else "") + f" uyuşmuyor: {sorted(set(tm) ^ aranan)}")
dur(set(tm.values()) <= {"dahil", "dışla", "ulaşılamadı"}, "tam metin dosyasında karara bağlanmamış satır var")
b = Counter(bo.values())
yinelenen = sum(ham.values()) - len(tekil) - sum(once.values())
dur(yinelenen >= 0, "tekil ve tarama öncesi çıkarılan kayıtların toplamı ham kayıttan fazla; ham/ klasörü veya tarama_oncesi_cikarilan.csv eksik ya da yanlış")
veri = oku("veri_cikarma.csv") if pathlib.Path("veri_cikarma.csv").exists() else None   # bir raporun birden çok satırı olabilir
if veri is not None:
    dahil = {k for k, v in tm.items() if v == "dahil"}
    fark = sorted({s["kayit_id"].strip() for s in veri} ^ dahil)
    dur(not fark, f"veri_cikarma.csv dahil edilen raporlarla uyuşmuyor: {fark}")
    dur(all(s["calisma_id"].strip() for s in veri), "veri_cikarma.csv içinde calisma_id değeri boş satır var")
def raporlar(kume, on=""):
    t = Counter(tm[k] for k in kume)
    print(f"{on}Tam metni aranan rapor: {len(kume)}\n{on}Ulaşılamayan rapor: {t['ulaşılamadı']}\n"
          f"{on}Tam metni değerlendirilen rapor: {len(kume) - t['ulaşılamadı']}\n{on}Tam metinde dışlanan rapor: {t['dışla']}")
    for g, n in Counter(tam[k]["gerekce"].strip() or "GEREKÇE YOK" for k in kume if tm[k] == "dışla").most_common():
        print(f"  - {g}: {n}")
    return t["dahil"]
elemeci = Counter(s.get("karar_veren") or "kayıtsız" for s in ozet.values() if s["uzlasma"] == "dışla")
print("Bulunan kayıt: " + str(sum(ham.values())) + " (" + ", ".join(f"{k}: {v}" for k, v in ham.items()) + ")")
print(f"Kaldırılan yinelenen kayıt: {yinelenen}")
if once:
    print(f"Tarama öncesi başka nedenle çıkarılan kayıt: {sum(once.values())} (" + ", ".join(f"{k}: {v}" for k, v in once.items()) + ")")
print(f"Taranan (tekil) kayıt: {len(tekil)}\n"
      f"Başlık–özette dışlanan: {b['dışla']} (kullanıcı: {elemeci['kullanıcı']}, ajan: {elemeci['ajan']}"
      + (f", karar vereni kayıtsız: {elemeci['kayıtsız']}" if elemeci["kayıtsız"] else "") + ")")
dahil_vt = raporlar([k for k in tm if k not in diger])
if diger:
    print(f"Diğer yöntemlerle bulunan kayıt: {len(diger)} (" + ", ".join(f"{y}: {n}" for y, n in Counter(s["yol"].strip() for s in diger.values()).most_common()) + ")")
    dahil_dy = raporlar([k for k in tm if k in diger], "Diğer yöntemler · ")
print(f"Dahil edilen rapor: {dahil_vt + dahil_dy} (veri tabanları: {dahil_vt}, diğer yöntemler: {dahil_dy})" if diger else f"Dahil edilen rapor: {dahil_vt}")
if veri is not None:
    print(f"Dahil edilen çalışma: {len({s['calisma_id'].strip() for s in veri})}")
if benzer:
    print(f"UYARI: diger_kayitlar.csv içinde başlığı ve yılı başka bir kayıtla aynı olan kayıt var; aynı eserse satırı silip yeniden sayın: {', '.join(benzer)}")
bekleyen = sum(s.get("karar_veren") != "kullanıcı" and s["uzlasma"] != "ulaşılamadı" for s in tam.values())
if bekleyen:
    print(f"UYARI: tam metin aşamasında son kararı kullanıcının verdiği kayıtlı olmayan rapor: {bekleyen}")
```

Betik bir tutarsızlık bulursa veya `ham/` altındaki dolu bir dosyada kayıt tanıyamazsa sayı üretmeden durur; önce dosya düzeltilir. Tarama öncesinde yinelenme dışında bir nedenle çıkarılan her kayıt (ör. dil süzgeci) `tarama_oncesi_cikarilan.csv` dosyasına (kayit, neden) bir satır olarak yazılır; betik bunları yinelenenlerden ayrı sayar. Başlık–özette elemeyi yapay zekâ ajanları yaptıysa akış şemasında kullanıcının ve ajanların dışladığı kayıtlar ayrı gösterilir (betik ikisini ayrı verir). Çıktıyı `prisma_sayilari.md`'ye yaz; Yöntem ve Bulgular birimleri sayıları yalnız bu dosyadan alır.
