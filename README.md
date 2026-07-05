# VoltGuard

Windows laptoplar için pil izleme ve koruma aracı. Pilin bildirdiği voltaj, watt, amper, doluluk, kapasite ve sağlık verilerini yerelde gösterir; şarj limiti hatırlatmasıyla pil ömrünü korur. İnternet bağlantısı gerektirmez, veri toplamaz, bağımlılıksızdır (saf Python + Windows API).

## Özellikler

- **Canlı izleme** — voltaj, güç (W), akım (A), doluluk, kalan kapasite; sürücü anlık watt vermiyorsa kapasite değişiminden tahmin eder.
- **Şarj limiti asistanı** — seçilen yüzdeye (varsayılan %80) gelince "fişi çek" bildirimi; fiş takılı kaldıkça 5 dakikada bir tekrarlar.
- **Sistem tepsisi** — pencere kapatılınca tepsiye küçülür, ölçüme devam eder. Simgede canlı pil yüzdesi yazar: prizde mavi, pilde turuncu.
- **Bildirimler** — pil doldu, pil düşük (%20) ve şarj limiti uyarıları.
- **Tam dolma / kalan süre** — şarjda dolma tahmini, pildeyken kalan kullanım süresi.
- **Grafik** — 1 saat / 24 saat / 1 hafta aralıkları, şarj mavi / deşarj turuncu, 0 W referans çizgisi, fareyle gezince saat + watt değeri.
- **Sağlık trendi** — günlük tam dolu kapasitenin zaman içindeki değişimi ve yıpranma yüzdesi.
- **İstatistik** — gün bazında tüketilen/şarj edilen enerji (Wh), pilde geçen süre, tepe tüketim; son 7 günün dökümü.
- **Pil sağlığı** — Windows ilk referansına veya kendi gözlemlenen maksimuma göre sağlık yüzdesi ve şarj döngü sayısı.
- **6 dil** — Türkçe, English, Deutsch, Français, Español, Русский. İlk açılışta Windows diline göre seçilir.
- **Açık/koyu tema**
- **CSV kayıt** — tüm ölçümler `olcumler.csv` dosyasına yazılır, Excel ile açılabilir.

## Kurulum

Kurulum sihirbazı (6 dil, masaüstü kısayolu ve başlangıçta çalıştırma seçenekleriyle):

```
installer_output\VoltGuardSetup.exe
```

Yönetici izni istemez; `%LocalAppData%\Programs\VoltGuard` altına kurulur ve Ayarlar > Uygulamalar'dan kaldırılabilir.

Taşınabilir kullanım: `dist\VoltGuard.exe` doğrudan çalıştırılabilir; verilerini bulunduğu klasöre yazar.

## Kaynaktan çalıştırma

Python 3.10+ yeterlidir, ek paket gerekmez:

```powershell
python app.py
```

Exe üretmek için: `python -m PyInstaller VoltGuard.spec`
Kurulum paketi için: `ISCC.exe installer.iss` (Inno Setup 6 gerekir)

## Teknik notlar

- Pil yüzdesi ve AC durumu her 2 saniyede `GetSystemPowerStatus` API'sinden okunur; ayrıntılı WMI/PowerShell sorgusu (voltaj, kapasite, döngü, USB) 30 saniyede bir çalışır. Uygulamanın kendi güç tüketimi düşüktür.
- Watt ve amper, üreticinin `ChargeRate`/`DischargeRate` bildirmesine bağlıdır; bildirmeyen makinelerde kapasite değişiminden hesaplanır. Amper = W / V.
- Döngü sayısı ve anlık watt bazı laptoplarda üretici firmware'i bildirmediği için gösterilemez; uygulama bunu açıkça belirtir.
- İlk referans kapasite `powercfg /batteryreport` çıktısından alınır ve `pil_raporu.json` dosyasında izlenir.
- CSV sütunları değişirse eski dosya `olcumler_eski_TARIH.csv` adıyla otomatik yedeklenir; veri kaybolmaz.
- Ayarlar (dil, tema, bildirimler, şarj limiti) `ayarlar.json` dosyasında tutulur.
- Şarjı fiziksel olarak kesmek Windows API'siyle mümkün değildir (üretici firmware'i gerektirir); VoltGuard bunun yerine hatırlatma yaklaşımını kullanır.
