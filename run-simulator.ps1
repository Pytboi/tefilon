param([switch]$RebuildTexts)

$root = $PSScriptRoot
$jdk = (Get-ChildItem "C:\Program Files\Microsoft" -Directory -Filter "jdk-17*" | Select-Object -First 1).FullName
$env:JAVA_HOME = $jdk
$env:PATH = "$jdk\bin;$env:PATH"
$sdk = (Get-Content "$env:APPDATA\Garmin\ConnectIQ\current-sdk.cfg").Trim()

if ($RebuildTexts) {
    Push-Location "$root\tools"
    python -m siddur_build.build_app_texts
    Pop-Location
}

Push-Location "$root\siddur-app"
New-Item -ItemType Directory -Force bin | Out-Null
& "$sdk\bin\monkeyc.bat" -f monkey.jungle -d fr55 -o bin\siddur.prg -y "$env:USERPROFILE\.garmin\developer_key.der" -w
if ($LASTEXITCODE -ne 0) { Pop-Location; exit $LASTEXITCODE }

if (-not (Get-Process simulator -ErrorAction SilentlyContinue)) {
    Start-Process "$sdk\bin\simulator.exe"
    Start-Sleep -Seconds 5
}
& "$sdk\bin\monkeydo.bat" bin\siddur.prg fr55
Pop-Location
