# Docker + NGINX ile Yüksek Erişilebilirlik ve Hata Toleransı

## Problem
Tek bir Flask REST API container'ı durduğunda servis erişilemez. Aynı stateless API'nin üç örneğini NGINX arkasında çalıştırarak tek backend kaybında hizmet sunumunun sürüp sürmediğini gözlemleyeceğiz. Bu tek Docker Desktop host'unda, eğitim amaçlı bir demodur; gerçek host düzeyinde HA sağlamaz.

## Ön koşullar
Windows, VS Code, Docker Desktop (Linux containers, Compose v2; çalışır durumda), internet erişimi. Python'u yerel bilgisayara kurmak gerekmez. ZIP'i çıkarın, VS Code'da klasörü açın. Terminal > New Terminal (PowerShell).
```powershell
docker version
docker compose version
docker compose --profile single --profile ha config
```

## 1 - Tek container
```powershell
docker compose --profile single up -d --build single
Invoke-RestMethod http://localhost:8081/
docker compose --profile single stop single
Invoke-RestMethod http://localhost:8081/
docker compose --profile single down
```
İkinci istek bağlantı hatası vermelidir. Önce ilk isteğin başarıyla döndüğünden emin olun.

## 2 - Üç instance ve NGINX
```powershell
docker compose --profile ha up -d --build
docker compose --profile ha ps
1..9 | ForEach-Object { (Invoke-RestMethod http://localhost:8080/).instance }
```
İlk isteklerde bekleyin: 3 API healthy, NGINX running olmalıdır. Round-robin ile api1, api2, api3 yanıtları görülür (sıra değişebilir). API'ler dışarıya açılmaz.

## 3 - Kontrollü arıza (failure injection)
VS Code'da iki terminal açın. Terminal 1: `powershell -ExecutionPolicy Bypass -File .\observe.ps1 -Count 30`. Terminal 2:
```powershell
docker compose --profile ha stop api1
docker compose --profile ha ps -a
1..9 | ForEach-Object { (Invoke-RestMethod http://localhost:8080/).instance }
docker compose --profile ha start api1
```
İsteklerin api2/api3 üzerinden sürmesi beklenir; geçişte hata olabilir. Grafana'da düşüşü görmek için api1'i en az 15 saniye durmuş tutun. Bilinçli stop restart policy'yi tetiklemez.

## 4 - Process crash, recovery ve Healthcheck
api1 en az 10 saniye çalışırken:
```powershell
docker compose --profile ha exec -T api1 python -c "import os,signal; os.kill(1, signal.SIGKILL)"
docker compose --profile ha ps
docker inspect --format '{{.RestartCount}}' (docker compose --profile ha ps -q api1)
docker inspect --format '{{.State.Health.Status}}' (docker compose --profile ha ps -q api1)
docker compose --profile ha logs --tail 20 api1
```
Crash komutunun hata koduyla sonlanması normaldir. RestartCount artışı ve tekrar healthy olması beklenir. Birkaç saniye bekleyip kontrolleri tekrarlayın. Healthcheck yalnızca durum bildirir; on-failure restart policy process hata ile sona erdiğinde devreye girer.

## 5 - İzleme
Prometheus: http://localhost:9090 (query: `probe_success`). Grafana: http://localhost:3000 (admin / demo-admin, sadece local lab); menü Dashboards > HA Lab > HA & Fault Tolerance Lab. Gerekirse 30 saniye bekleyin ve sayfayı yenileyin. Probe ölçümü 5 saniyede bir; backend probe 0 olduğunda NGINX probe 1 kalabilir. `100 * avg_over_time(probe_success{instance="http://nginx/"}[5m])` son 5 dakika örneklerinin başarı yüzdesidir; tüm gerçek istekler veya garantili SLA değildir. Kısa kesintiler örnekleme aralığında görünmeyebilir.

## 6 - Git/GitHub Actions
VS Code'da terminalde, yeni ve boş GitHub repository oluşturduktan sonra:
```powershell
git init
git add .
git commit -m "Add HA and fault tolerance lab"
git branch -M main
git remote add origin https://github.com/KULLANICI/REPO.git
git push -u origin main
```
Git kimliği ayarlı değilse önce git config user.name ve user.email yapılandırın. GitHub > Actions > HA lab CI, testleri doğrular. Workflow tek API, üç API ve bir backend durduğunda NGINX erişimi için smoke test yapar. Bu bir üretim dağıtımı değildir.

## 7 - Sonuç ve temizlik
Kaydedin: tek container durduğunda istek; HA çalışırken hangi instance'lar yanıt verdi; api1 durduğunda proxy isteği ve probe; process crash sonrası RestartCount/Health; gözlenen hata ve süre. Sonuçlar beklenen davranışlardır; kendi ölçümlerinizi yazın.
```powershell
docker compose --profile single --profile ha down -v
```
Tek host ve tek NGINX hâlâ SPOF. Veri tabanı yok; stateful hizmetlerde ayrı veri tutarlılığı ve replikasyon gerekir.

## Referanslar
- Docker Compose services: https://docs.docker.com/reference/compose-file/services/
- Docker restart: https://docs.docker.com/engine/containers/start-containers-automatically/
- NGINX upstream: https://nginx.org/en/docs/http/ngx_http_upstream_module.html
- Google SRE Ch. 4: https://sre.google/sre-book/service-level-objectives/
- Prometheus multi-target exporter: https://prometheus.io/docs/guides/multi-target-exporter/
- Grafana provisioning: https://grafana.com/docs/grafana/latest/administration/provisioning/
- GitHub Actions Python: https://docs.github.com/en/actions/tutorials/build-and-test-code/python
