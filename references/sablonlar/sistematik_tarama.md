# Şablon: Sistematik tarama (protokol § J)

## Ne zaman, kim

- Sistematik derleme ve meta-analizde; tezde "literatürde boşluk var" iddiasının dayanağı olan taramada. Anlatısal derlemede gerekmez (SANRA yeterlidir).
- Aşama 1'deki serbest akışlar kapsamı belirler; bu akış Aşama 2'den önce başlar, Yöntem ve Bulgular birimleri bu dosyalara dayanır.
- Bütün dosyalar `research_notes/sistematik/` altındadır. Sayılar dosyalardan betikle üretilir; hiçbir sayı bellekten yazılmaz.
- Her eleme ve veri çıkarma adımını iki bağımsız ajan yapar (temiz bağlam, `effort: max`, birbirinin çıktısını görmeden). Uyuşmazlığı üçüncü bir ajan veya kullanıcı çözer. Ajan elemesinin insan örneklemiyle sınanması ve Yöntem'de nasıl anlatılacağı protokol § J madde 4'tedir.

| Adım | Kim | Çıktı |
|---|---|---|
| 1. Protokol | Ajan taslak yazar, kullanıcı onaylar | `protokol.md` (PRISMA-P maddeleriyle) |
| 2. Arama | Ajan; ücretli veri tabanında kullanıcı | `arama_gunlugu.md`, `ham/<veritabanı>.ris` veya `.csv` (betik `.nbib`, `.enw`, `.bib` ile Web of Science düz metnini de sayar) |
| 3. Tekilleştirme | Betik | `kayitlar.csv` (tekil), `tekillestirme.md` (kaç kayıt düştü, hangi kurala göre), varsa `tarama_oncesi_cikarilan.csv` |
| 4. Başlık–özet elemesi | İki ajan, sonra uzlaşma; kullanıcı rastgele bir örneklemi ayrıca eler | `eleme_baslik_ozet.csv` |
| 5. Tam metinleri bulma | Ajan; ücretli erişimde kullanıcı | `tam_metin/<kayit_id>.pdf` |
| 6. Tam metin elemesi | İki ajan, sonra uzlaşma; son karar kullanıcının | `eleme_tam_metin.csv` (dışlama gerekçeli) |
| 7. Veri çıkarma ve yanlılık riski | İki ajan, sonra uzlaşma | `veri_cikarma.csv`, `yanlilik_riski.csv` |
| 8. Sayılar | Betik | `prisma_sayilari.md` |
| 9. Sentez | Yazar; meta-analizde kod ve veri | `analiz/` (kod, veri, çıktı), yöntem denetçisi yeniden çalıştırır |

## Doldurulacaklar

| Yer tutucu | Ne yazılır |
|---|---|
| `{{SORU}}` | PICO/PECO biçiminde soru. |
| `{{OLCUTLER}}` | Dahil etme ve dışlama ölçütleri (çalışma türü, popülasyon, maruziyet, sonlanım, dil, yıl). |
| `{{VERITABANLARI}}` | PubMed/MEDLINE, Embase, Web of Science, Scopus, Cochrane, TR Dizin … ve erişim yolu. |
| `{{ARAC}}` | Yanlılık riski aracı: RoB 2, ROBINS-I, Newcastle–Ottawa, JBI. |
| `{{A_VEYA_B}}` | `A` veya `B`; iki ajan birbirinin harfini ve dosyasını bilmez. |
| `{{ASAMA}}`, `{{ASAMA_TALIMATI}}` | `baslik_ozet` veya `tam_metin`; talimat metinleri eleme brifinin altındadır. |

## Arama brifi

```markdown
Sen "{{BASLIK}}" çalışmasının arama ajanısın. Soru: {{SORU}}. Ölçütler: {{OLCUTLER}}. Veri tabanları: {{VERITABANLARI}}.

1. Her veri tabanı için arama dizisini yaz (kontrollü sözcükler, ör. MeSH, ve serbest sözcükler; alan etiketleri). Diziyi `research_notes/sistematik/arama_gunlugu.md`'ye tam metniyle, tarih, filtre ve sonuç sayısıyla yaz.
2. Erişebildiğin veri tabanında aramayı çalıştır, sonuçları `ham/` altına RIS veya CSV olarak kaydet. PubMed eklentisi yoksa E-utilities (esearch, efetch) kullanılabilir. Ücretli veri tabanı için diziyi hazırla, aramayı kullanıcının yapacağını ve dosyayı nereye koyacağını yaz.
3. Sonuç sayısını uydurma; çalıştıramadığın aramaya sayı yazma.
Son yanıtın en fazla 100 kelime: veri tabanı başına sayı ve kullanıcıdan beklenenler.
```

## Eleme brifi (iki ajana ayrı ayrı)

```markdown
Sen bağımsız bir eleme değerlendiricisisin (değerlendirici {{A_VEYA_B}}). Öbür değerlendiricinin kararlarını görmüyorsun ve aramaman gerekiyor.

Ölçütler: {{OLCUTLER}}.
{{ASAMA_TALIMATI}}
Dışla kararının gerekçesi tektir: ölçütleri sırayla sına, takıldığı ilk ölçütü yaz.
Çıktı: `research_notes/sistematik/eleme_{{ASAMA}}_{{A_VEYA_B}}.csv` (kayit_id, karar, gerekce). Kayıt başına bir satır; başka satır ekleme. Başka dosyaya yazma.
Son yanıtın en fazla 60 kelime: toplam kayıt ve her karardan kaç tane.
```

Aşama talimatları:
- **`baslik_ozet`:** "Kayıtlar: `research_notes/sistematik/kayitlar.csv` (kayit_id, başlık, özet, yıl, DOI, PMID). Her kayıt için karar ver: dahil / dışla / belirsiz. Emin olmadığını dışlama, `belirsiz` yaz; tam metin aşamasında bakılır."
- **`tam_metin`:** "Kayıtlar: `eleme_baslik_ozet.csv`'de `uzlasma` değeri dahil veya belirsiz olanlar. Her birinin metni `research_notes/sistematik/tam_metin/<kayit_id>.pdf`. Metnin kendisini oku, özetten karar verme. Karar: dahil / dışla; karar veremiyorsan `belirsiz` yaz ve nedenini belirt. Metni klasörde yoksa `ulaşılamadı` yaz; bu bir dışlama değildir."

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
A, B = oku(f"eleme_{asama}_A.csv"), oku(f"eleme_{asama}_B.csv")
if set(A) != set(B):
    sys.exit(f"HATA: iki dosyadaki kayıtlar farklı: {sorted(set(A) ^ set(B))}")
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
tekil = set(tek(oku("kayitlar.csv"), "kayitlar.csv"))
ozet = tek(oku("eleme_baslik_ozet.csv"), "eleme_baslik_ozet.csv")
tam = tek(oku("eleme_tam_metin.csv"), "eleme_tam_metin.csv")
bo, tm = ({k: s["uzlasma"] for k, s in x.items()} for x in (ozet, tam))
once = Counter(s["neden"].strip() or "NEDEN YOK" for s in oku("tarama_oncesi_cikarilan.csv")) if pathlib.Path("tarama_oncesi_cikarilan.csv").exists() else Counter()
dur(set(bo) == tekil, f"başlık–özet dosyası kayitlar.csv ile uyuşmuyor: {sorted(set(bo) ^ tekil)}")
dur(set(bo.values()) <= {"dahil", "dışla", "belirsiz"}, "başlık–özet dosyasında uzlasma sütunu boş veya geçersiz satır var")
aranan = {k for k, v in bo.items() if v != "dışla"}
dur(set(tm) == aranan, f"tam metin dosyası başlık–özetten geçenlerle uyuşmuyor: {sorted(set(tm) ^ aranan)}")
dur(set(tm.values()) <= {"dahil", "dışla", "ulaşılamadı"}, "tam metin dosyasında karara bağlanmamış satır var")
b, t = Counter(bo.values()), Counter(tm.values())
yinelenen = sum(ham.values()) - len(tekil) - sum(once.values())
dur(yinelenen >= 0, "tekil ve tarama öncesi çıkarılan kayıtların toplamı ham kayıttan fazla; ham/ klasörü veya tarama_oncesi_cikarilan.csv eksik ya da yanlış")
veri = oku("veri_cikarma.csv") if pathlib.Path("veri_cikarma.csv").exists() else None   # bir raporun birden çok satırı olabilir
if veri is not None:
    dahil = {k for k, v in tm.items() if v == "dahil"}
    fark = sorted({s["kayit_id"].strip() for s in veri} ^ dahil)
    dur(not fark, f"veri_cikarma.csv dahil edilen raporlarla uyuşmuyor: {fark}")
    dur(all(s["calisma_id"].strip() for s in veri), "veri_cikarma.csv içinde calisma_id değeri boş satır var")
elemeci = Counter(s.get("karar_veren") or "kayıtsız" for s in ozet.values() if s["uzlasma"] == "dışla")
print("Bulunan kayıt: " + str(sum(ham.values())) + " (" + ", ".join(f"{k}: {v}" for k, v in ham.items()) + ")")
print(f"Kaldırılan yinelenen kayıt: {yinelenen}")
if once:
    print(f"Tarama öncesi başka nedenle çıkarılan kayıt: {sum(once.values())} (" + ", ".join(f"{k}: {v}" for k, v in once.items()) + ")")
print(f"Taranan (tekil) kayıt: {len(tekil)}\n"
      f"Başlık–özette dışlanan: {b['dışla']} (kullanıcı: {elemeci['kullanıcı']}, ajan: {elemeci['ajan']}"
      + (f", karar vereni kayıtsız: {elemeci['kayıtsız']}" if elemeci["kayıtsız"] else "") + f")\nTam metni aranan rapor: {len(tm)}\nUlaşılamayan rapor: {t['ulaşılamadı']}\n"
      f"Tam metni değerlendirilen rapor: {len(tm) - t['ulaşılamadı']}\nTam metinde dışlanan rapor: {t['dışla']}")
for g, n in Counter(s["gerekce"].strip() or "GEREKÇE YOK" for s in tam.values() if s["uzlasma"] == "dışla").most_common():
    print(f"  - {g}: {n}")
print(f"Dahil edilen rapor: {t['dahil']}")
if veri is not None:
    print(f"Dahil edilen çalışma: {len({s['calisma_id'].strip() for s in veri})}")
bekleyen = sum(s.get("karar_veren") != "kullanıcı" and s["uzlasma"] != "ulaşılamadı" for s in tam.values())
if bekleyen:
    print(f"UYARI: tam metin aşamasında son kararı kullanıcının verdiği kayıtlı olmayan rapor: {bekleyen}")
```

Betik bir tutarsızlık bulursa veya `ham/` altındaki dolu bir dosyada kayıt tanıyamazsa sayı üretmeden durur; önce dosya düzeltilir. Tarama öncesinde yinelenme dışında bir nedenle çıkarılan her kayıt (ör. dil süzgeci) `tarama_oncesi_cikarilan.csv` dosyasına (kayit, neden) bir satır olarak yazılır; betik bunları yinelenenlerden ayrı sayar. Başlık–özette elemeyi yapay zekâ ajanları yaptıysa akış şemasında kullanıcının ve ajanların dışladığı kayıtlar ayrı gösterilir (betik ikisini ayrı verir). Çıktıyı `prisma_sayilari.md`'ye yaz; Yöntem ve Bulgular birimleri sayıları yalnız bu dosyadan alır.
