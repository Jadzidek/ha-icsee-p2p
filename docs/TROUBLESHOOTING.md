# Troubleshooting

## LTE data use

Version 0.1.7 keeps only the local HTTP listener active while idle. Camera discovery, cloud authentication and the video relay are not started until a client requests `/index.m3u8`. Playlist and `segment_*.ts` GET requests refresh the active-view timer. After 60 seconds without those requests, the P2P session and FFmpeg stop.

Look for these log entries:

- `On-demand mode ready. Waiting for an HLS client request`
- `HLS client requested video; discovering iCSee cameras`
- `Starting on-demand iCSee P2P video session`
- `no HLS playlist/segment requests for ...`
- `No HLS clients remain. P2P and FFmpeg are stopped`

If the stream starts again unexpectedly, check whether a Generic Camera configuration, dashboard card, browser tab or another client is still requesting the HLS URL.

## Obraz zatrzymuje się lub ma duże opóźnienie

Wersja 0.1.5 miała problem z narastającym opóźnieniem FFmpeg. Wersje 0.1.6/0.1.7 używają lżejszego profilu (10 FPS, 480×540, x264 ultrafast) oraz watchdogu, który restartuje sesję po 20 sekundach bez nowych klatek.

## Playlist exists but player cannot open it

Serwer HTTP mostka nasłuchuje na porcie 8099. Potwierdź, że aplikacja działa, port jest osiągalny z klienta i używasz adresu `http://HA_IP:8099/index.m3u8`. Przy pierwszym żądaniu serwer może zwrócić HTTP 503 z `Retry-After: 2`, jeżeli kamera jeszcze zestawia połączenie; odtwarzacz HLS powinien ponowić próbę. Użyj klienta obsługującego HLS. Port nie ma uwierzytelniania i nie może być wystawiony publicznie.

## Login / cloud authorization errors

Użyj danych konta aplikacji iCSee, a nie lokalnego hasła urządzenia ani hasła Wi-Fi.

## Diagnostics to include in an issue

- Wersja Home Assistant OS / Supervisor i architektura CPU.
- Wersja aplikacji.
- Model i firmware kamery.
- Zanonimizowane wpisy logu z wykrywania, połączenia relay, watchdog i FFmpeg.

Nigdy nie dołączaj `options.json`, `login.txt`, haseł konta, tokenów, kluczy sesji ani niezanonimizowanych identyfikatorów urządzeń.


## Natywna integracja Home Assistant

Integracja wymaga dodatku w wersji 0.1.9 lub nowszej, ponieważ podczas konfiguracji sprawdza lokalny endpoint \`/health\`. Ten test nie uruchamia P2P ani FFmpeg. Jeżeli konfiguracja nie przechodzi, sprawdź adres hosta, port 8099 i log dodatku.

Encja kamery udostępnia źródło HLS przez Home Assistant Stream. Do przesłania obrazu na TV użyj akcji \`camera.play_stream\` i wybierz kompatybilną encję \`media_player\`. Nie wystawiaj portu 8099 do Internetu.
