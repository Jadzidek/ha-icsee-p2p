# Troubleshooting

## Obraz zatrzymuje się lub ma duże opóźnienie

W wersji 0.1.5 log pokazywał spadek szybkości FFmpeg poniżej czasu rzeczywistego (wartość `speed` poniżej `1.0x`) i brak kolejnych klatek wideo. W wersji 0.1.6 zastosowano lżejszy profil: 10 FPS, 480×540, x264 ultrafast.

Watchdog obserwuje dane wideo po dekodowaniu pakietów P2P i po udanym zapisie do FFmpeg. Ruch kontrolny/keepalive nie jest traktowany jako dowód, że kamera nadal przesyła obraz. Po 20 sekundach bez danych wideo sesja jest zamykana i zestawiana ponownie. Brak pierwszej klatki przez 90 sekund także powoduje restart.

W logach szukaj wpisów:

- `Watchdog: no video data successfully forwarded...`
- `Watchdog: no decoded video received during startup...`
- `Starting a fresh P2P session...`
- `HEVC: first Annex-B video data received...`

Jeśli watchdog wielokrotnie restartuje sesję, sprawdź stabilność łącza internetowego przy kamerze i serwerów P2P. Nie udostępniaj publicznie portu 8099.

## `device_id is empty`

Ten komunikat może wystąpić we wcześniejszej, nieudanej próbie przed wykryciem kamery z konta. Sprawdź dalsze wpisy logu, zwłaszcza `Found N camera(s)` i wynik sesji P2P. Jeśli kamera nie zostaje wykryta, potwierdź konto iCSee oraz udostępnienie kamery temu kontu.

## Login / cloud authorization errors

Użyj danych konta aplikacji iCSee, a nie lokalnego hasła urządzenia ani hasła Wi-Fi. Błąd endpointu logowania informujący o braku tokenu autoryzacji lub appKey nie dowodzi, że hasło jest błędne. Nie ponawiaj w kółko nieudokumentowanego sposobu logowania.

## Playlist exists but player cannot open it

Serwer HTTP mostka nasłuchuje na porcie 8099 i udostępnia katalog HLS. Potwierdź, że aplikacja działa, port jest osiągalny z klienta i używasz adresu `http://HA_IP:8099/index.m3u8`. Przeglądarka może wyświetlić tekst playlisty lub ją pobrać zamiast odtwarzać — użyj odtwarzacza obsługującego HLS. Port nie ma uwierzytelniania i nie może być wystawiony publicznie.

## Diagnostics to include in an issue

- Wersja Home Assistant OS / Supervisor i architektura CPU.
- Wersja aplikacji.
- Model i firmware kamery.
- Wybrana jakość (`sd`/`hd`).
- Zanonimizowane wpisy logu z wykrywania, połączenia relay, watchdog i FFmpeg.

Nigdy nie dołączaj `options.json`, `login.txt`, haseł konta, tokenów, kluczy sesji ani niezanonimizowanych identyfikatorów urządzeń.
