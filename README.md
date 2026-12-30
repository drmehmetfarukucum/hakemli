# Araç testleri

[Hakemli](https://github.com/drmehmetfarukucum/hakemli) skill'inin `assets/araclar/` altındaki araçlarının testleri. Skill'i kullanmak için gerekmez, bu yüzden kurulan paketin dışında durur. Yalnız Python standart kütüphanesi gerekir (3.9 ve üstü). Bu klasörden, skill'in klasörünü göstererek:

```
HAKEMLI_DEPO=<hakemli klasörü> python3 -m unittest discover
```

`HAKEMLI_DEPO` verilmezse yandaki `hakemli/` klasörü sınanır. Tek dosya da çalışır: `python3 test_surec_denetimi.py`.

| Dosya | Neyi sınar |
|---|---|
| `test_surec_denetimi.py` | Süreç betiği: çıkış kodları, her denetim için kırmızı veren ve yanlış alarm vermeyen örnekler, `references/iskeletler/` dosyalarıyla uyum |
| `test_kunye_dogrula.py` | Künye aracı: durumlar, çıkış kodları, önbellek, rapor koruması. Crossref ve PubMed yanıtları taklittir; ağa çıkmaz |
| `test_word_uretimi.py` | Word üretimi: üç örnek ayardan `.docx`, şekil, eksik bölüm, çıkış kodları. Microsoft Word'ü açmaz |
| `test_sablon_betikleri.py` | `references/sablonlar/` içindeki kod blokları: kayıtları parçalara bölme, eleme birleştirme, PRISMA sayımı (veri tabanı dışından gelenler dahil), örneklem seçimi; ayrıca denetçi briflerinde birime özgü boş alan kalmaması |
| `test_yonetim_komutlari.py` | Protokolde ve iskeletlerde verilen kabuk komutları: son okumadan sonra değişen dosyaların listesi, prompta ve proje tanımına aynen kopyalama; ayrıca onay listesinin protokolün iki yerinde aynı kalması |

- Testler, araçların `assets/araclar/README.md`'de anlatıldığı gibi davranıp davranmadığına bakar. Metinler, künyeler ve kimlikler kurgusaldır.
- Her test kendi geçici klasöründe çalışır; depoya dosya bırakmaz.
- Word üretimi `docx` ve `jszip` paketlerini ister. Paketler `~/.cache/hakemli/node_env` altında (ya da `TEZ_DOCX_ORTAM` ile gösterilen klasörde) yoksa bu testler atlanır; testler internetten paket kurmaz. `uret.sh` bir kez çalıştırılınca paketler oraya kurulur.
- `HAKEMLI_ARACLAR=<klasör>` değişkeniyle başka bir araç klasörü sınanır. Testlerin hatayı gerçekten yakaladığını görmek isterseniz araçların bir kopyasını bozup testleri bu değişkenle çalıştırın.

Sınanmayanlar: gerçek Microsoft Word ile içindekiler ve PDF, gerçek Crossref ve PubMed sorgusu, çıktının Word'de görünüşü.
