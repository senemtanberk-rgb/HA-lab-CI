param([string]$Url = "http://localhost:8080/", [int]$Count = 30)
$ok = 0
for ($i=1; $i -le $Count; $i++) {
    try {
        $r = Invoke-RestMethod -Uri $Url -TimeoutSec 4 -ErrorAction Stop
        $ok++
        Write-Host "$(Get-Date -Format HH:mm:ss) OK $($r.instance)"
    } catch {
        Write-Host "$(Get-Date -Format HH:mm:ss) FAIL"
    }
    Start-Sleep -Seconds 1
}
$percent = [math]::Round(100 * $ok / $Count, 2)
Write-Host "Basarili istek: $ok/$Count ($percent %)"
