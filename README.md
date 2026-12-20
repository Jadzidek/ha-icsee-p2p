# iCSee P2P Bridge for Home Assistant

[![Validate](https://github.com/Jadzidek/ha-icsee-p2p/actions/workflows/validate.yml/badge.svg)](https://github.com/Jadzidek/ha-icsee-p2p/actions/workflows/validate.yml)

Eksperymentalna aplikacja Home Assistant OS, która łączy się z kamerami iCSee/XM przez konto aplikacji iCSee, odbiera strumień P2P przez usługi chmurowe producenta, konwertuje HEVC do H.264 i udostępnia obraz jako HLS przez HTTP.

> **Status:** prototyp działa na docelowej konfiguracji testowej (Home Assistant OS na Raspberry Pi + kamera iCSee X6C-WEQ). Potwierdzono logowanie konta, odnalezienie kamery, odbiór HEVC 640×720/15 FPS, konwersję FFmpeg do H.264 i zapis playlisty oraz segmentów HLS. Odczyt playlisty przez klienta HA/odtwarzacz i stabilność wielogodzinna wymagają osobnego potwierdzenia. Nie deklarujemy zgodności ze wszystkimi kamerami XM/iCSee.

## Najważniejsze

- Nie wymaga lokalnego dostępu do sieci kamery — połączenie korzysta z konta i usług chmurowych iCSee/XM.
- Działa jako aplikacja Home Assistant OS; nie wymaga stale włączonego komputera Windows.
- Automatycznie wykrywa kamery przypisane do konta, jeśli `camera_id` pozostawiono puste (wybiera pierwszą znalezioną).
- Odbiera HEVC i transkoduje do H.264 przez FFmpeg, a następnie tworzy playlistę HLS.
- Serwer HTTP udostępnia katalog HLS na porcie `8099`.
- Obsługiwane architektury obrazu: `aarch64` i `amd64`.

## Instalacja w Home Assistant OS

1. Dodaj to repozytorium w Home Assistant: **Ustawienia → Aplikacje → Sklepy z aplikacjami → ⋮ → Repozytoria** (nazwy mogą się nieznacznie różnić zależnie od wersji).
2. Wklej adres: `https://github.com/Jadzidek/ha-icsee-p2p`.
3. Odśwież listę aplikacji i znajdź **iCSee P2P Bridge**.
4. Zainstaluj aplikację.
5. W konfiguracji wpisz login/konto iCSee oraz hasło do konta. `camera_id` pozostaw puste, aby użyć automatycznego wykrywania pierwszej kamery. Możesz też podać identyfikator urządzenia.
6. Wybierz `sd` na początek. Uruchom aplikację i sprawdź logi.
7. Po uruchomieniu endpoint HLS powinien być dostępny pod adresem:

   `http://ADRES_IP_HOME_ASSISTANT:8099/index.m3u8`

   Segmenty są udostępniane z tego samego katalogu HTTP.

Nie wpisuj loginu ani hasła do plików repozytorium. Konfiguruj je wyłącznie w UI Home Assistant.

## Dodanie obrazu do Home Assistant

Najpierw sprawdź URL playlisty w odtwarzaczu obsługującym HLS (np. VLC) w tej samej sieci. Sam fakt utworzenia pliku `index.m3u8` nie potwierdza jeszcze, że odtwarzacz go pobiera. Nie wpisuj playlisty HLS do `still_image_url` integracji Generic Camera — to pole oczekuje pojedynczego obrazu, a nie strumienia live.

Docelowy podgląd w HA powinien korzystać z odtwarzacza/karty obsługującej HLS albo z pośrednika takiego jak go2rtc/MediaMTX. Konkretny wariant integracji trzeba dobrać i przetestować z wersją Home Assistant oraz przeglądarką/urządzeniem klienckim.

## Konfiguracja

| Opcja | Wymagana | Opis |
|---|---:|---|
| `account` | tak | Login/e-mail konta aplikacji iCSee |
| `password` | tak | Hasło konta iCSee |
| `camera_id` | nie | Identyfikator urządzenia; puste = wykryj i wybierz pierwszą kamerę |
| `quality` | tak | `sd` lub `hd`; zacznij od `sd` |

## Bezpieczeństwo

- Port `8099/tcp` serwuje HLS bez uwierzytelniania. Traktuj go jako dostępny dla urządzeń w zasięgu sieci lokalnej. Nie wystawiaj go do Internetu, nie przekierowuj portu na routerze i nie publikuj go przez niezabezpieczony reverse proxy.
- Używaj zaufanej sieci LAN/VPN. Jeśli potrzebujesz dostępu zdalnego, zastosuj uwierzytelniony VPN/reverse proxy i ogranicz dostęp do portu.
- Hasło konta jest przekazywane do konfiguracji aplikacji Home Assistant i zapisywane w prywatnym katalogu `/data`; nie commituj `options.json`, `login.txt`, cache ani logów.
- Konto iCSee jest używane do dostępu do usług producenta. Ten projekt nie omija zabezpieczeń aplikacji i nie zapewnia lokalnego/offline połączenia.
- Nie udostępniaj logów bez sprawdzenia, czy nie zawierają danych identyfikujących urządzenie lub sieć.

## Wydajność i ograniczenia

Transkodowanie HEVC → H.264 może mocno obciążać Raspberry Pi. W teście referencyjnym Pi utrzymywało około 13–15 FPS przy źródłowych 15 FPS, czyli pracowało blisko granicy wydajności. Jeśli obraz klatkuje, użyj `sd`, obniż jakość/bitrate po stronie kamery, jeśli jest taka opcja, lub użyj wydajniejszego hosta.

- Jedna kamera na proces; przy pustym `camera_id` wybierana jest pierwsza kamera konta.
- Audio nie jest obecnie przekazywane do HLS.
- Brak natywnej integracji `camera` przez config flow; bridge udostępnia HLS.
- Dwa widoki kamery dual-lens zależą od formatu ramki wysyłanego przez kamerę i sposobu jej dekodowania. Projekt nie gwarantuje osobnych encji dla obu obiektywów.
- Wymagany jest dostęp wychodzący do usług HTTPS producenta i serwerów P2P/relay (często TCP 6611). Nie otwieraj portów przychodzących na routerze zdalnej lokalizacji.

## Rozwiązywanie problemów

Zobacz [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).

## Pochodzenie kodu

Transport P2P iCSee/XM pochodzi z projektu [ddev-io/icsee-p2p-camera-client](https://github.com/ddev-io/icsee-p2p-camera-client), opublikowanego na licencji MIT. Obraz dodatku pobiera bibliotekę `xmplayer` z przypiętego commitu upstream podczas budowania. Ten projekt dodaje warstwę uruchomieniową Home Assistant, FFmpeg/HLS i dokumentację wdrożeniową. Zobacz [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Zgłaszanie błędów

Dołącz wersję dodatku, architekturę HA, model i firmware kamery oraz zanonimizowany fragment logu. Usuń hasła, tokeny, Cloud ID, identyfikatory kont i publiczne adresy IP.
