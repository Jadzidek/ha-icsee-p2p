# iCSee P2P Bridge — dokumentacja

## Wymagania

- Home Assistant OS z obsługą aplikacji.
- Dostęp wychodzący do usług HTTPS iCSee/XM i serwerów P2P/relay producenta.
- Konto iCSee, któremu udostępniono kamerę.
- Architektura `aarch64` lub `amd64`.

## Konfiguracja

W formularzu dodatku podaj konto i hasło do aplikacji iCSee. Nie używaj lokalnego hasła urządzenia ani hasła do Wi-Fi.

- `account`: login/e-mail konta iCSee.
- `password`: hasło konta iCSee.
- `camera_id`: pozostaw puste, aby wykryć i wybrać pierwszą kamerę konta; opcjonalnie wpisz ID urządzenia.
- `api_token`: wymagany losowy token dostępu, od 32 do 128 znaków z zestawu liter, cyfr, `_`, `-`. Zalecane 64 losowe znaki hex. Token musi być taki sam w konfiguracji dodatku i natywnej integracji.

Przykład wygenerowania tokenu PowerShell:

```powershell
$bytes = New-Object byte[] 32
[Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
$token = -join ($bytes | ForEach-Object { $_.ToString("x2") })
$token
```

Opcja jakości nie jest udostępniana: mostek pobiera profil SD i koduje wyjście 7 FPS, 480×540, H.264 ultrafast.

## Strumień HLS

Playlistę można otworzyć pod adresem:

```text
http://ADRES_IP_HOME_ASSISTANT:8099/TWOJ_TOKEN/index.m3u8
```

Segmenty są pobierane spod tej samej ścieżki tokenu. Endpoint stanu ma postać `http://ADRES_IP_HOME_ASSISTANT:8099/TWOJ_TOKEN/health` i nie uruchamia kamery.

Klient HLS musi cyklicznie pobierać playlistę i segmenty. Po 60 sekundach bez żądań transmisja P2P i FFmpeg są zatrzymywane. Nie używaj playlisty w `still_image_url` integracji Generic Camera.

## Bezpieczeństwo

Każdy dostęp HTTP wymaga tokenu. Serwer udostępnia wyłącznie chronione endpointy statusu, playlisty i wygenerowanych segmentów — nie udostępnia listy katalogów ani pozostałych plików. Nie przekierowuj portu 8099 z Internetu; używaj zaufanej sieci LAN lub VPN. Nie publikuj `/data/options.json`, `/data/login.txt`, tokenu ani logów zawierających dane konta.

## Diagnostyka

Przejrzyj [Troubleshooting](../docs/TROUBLESHOOTING.md). Przed zgłoszeniem usuń z logów hasła, tokeny, Cloud ID, identyfikatory konta i publiczne adresy IP.
