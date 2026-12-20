# Troubleshooting

## `device_id is empty`

Ten komunikat może wystąpić we wcześniejszej, nieudanej próbie przed wykryciem kamery z konta. Sprawdź dalsze wpisy logu, zwłaszcza `Found N camera(s)` i wynik sesji P2P. Jeśli kamera nie zostaje wykryta, potwierdź konto iCSee oraz udostępnienie kamery temu kontu.

## Login / cloud authorization errors

Użyj danych konta aplikacji iCSee, a nie lokalnego hasła urządzenia ani hasła Wi-Fi. Błąd endpointu logowania informujący o braku tokenu autoryzacji lub appKey nie dowodzi, że hasło jest błędne. Nie ponawiaj w kółko nieudokumentowanego sposobu logowania.

## Camera connects but no image

Sprawdź po kolei:

1. Wykrycie kamery i poprawną autoryzację konta.
2. Połączenie z przekaźnikiem P2P i odpowiedź media-control.
3. `Live: Receiving video`.
4. `HEVC: first Annex-B video data received`.
5. Rozpoznanie strumienia HEVC przez FFmpeg i utworzenie segmentów HLS oraz `index.m3u8`.

Samo poprawne logowanie nie oznacza, że dotarł obraz. Komunikaty `Could not find codec parameters` / `Output file does not contain any stream` mogą wystąpić zanim pojawią się użyteczne dane wideo; oceń dalsze wpisy logu, a nie pojedynczy wczesny błąd.

## Playlist exists but player cannot open it

Serwer HTTP mostka nasłuchuje na porcie 8099 i udostępnia katalog HLS. Potwierdź, że aplikacja działa, port jest osiągalny z klienta i używasz adresu `http://HA_IP:8099/index.m3u8`. Przeglądarka może wyświetlić tekst playlisty lub ją pobrać zamiast odtwarzać — użyj odtwarzacza obsługującego HLS. Port nie ma uwierzytelniania i nie może być wystawiony publicznie.

## Stuttering / low frame rate

Programowe transkodowanie HEVC do H.264 obciąża CPU. Zacznij od `quality: sd`. Sprawdź wartości `fps` i `speed` w logach FFmpeg. Jeżeli `speed` stale spada poniżej 1.0x, host nie nadąża z transkodowaniem w czasie rzeczywistym przy wybranej jakości.

## Diagnostics to include in an issue

- Wersja Home Assistant OS / Supervisor i architektura CPU.
- Wersja aplikacji.
- Model i firmware kamery.
- Wybrana jakość (`sd`/`hd`).
- Zanonimizowane wpisy logu z wykrywania, połączenia relay, pierwszych danych wideo i FFmpeg.

Nigdy nie dołączaj `options.json`, `login.txt`, haseł konta, tokenów, kluczy sesji ani niezanonimizowanych identyfikatorów urządzeń.
