# iCSee P2P Bridge for Home Assistant

[![Validate](https://github.com/Jadzidek/ha-icsee-p2p/actions/workflows/validate.yml/badge.svg)](https://github.com/Jadzidek/ha-icsee-p2p/actions/workflows/validate.yml)

Eksperymentalna aplikacja Home Assistant OS, która łączy się z kamerami iCSee/XM przez konto aplikacji iCSee, odbiera strumień P2P przez usługi chmurowe producenta, konwertuje HEVC do H.264 i udostępnia obraz jako HLS przez HTTP.

> **Tryb oszczędzania LTE (0.1.7):** aplikacja może uruchamiać się automatycznie po starcie Home Assistanta, ale nie loguje się do kamery i nie pobiera obrazu w stanie bezczynności. Dopiero żądanie `GET /index.m3u8` uruchamia wykrywanie kamery i transmisję P2P. Żądania playlisty i segmentów HLS podtrzymują sesję. Po 60 sekundach bez żądań klienta aplikacja zatrzymuje P2P i FFmpeg. Ten tryb wymaga testu z konkretnym odtwarzaczem, by potwierdzić, kiedy dany frontend przestaje odpytywać HLS.

## Najważniejsze

- Obraz nie jest pobierany, gdy żaden klient HLS nie otwiera kamery.
- Lokalny serwer HTTP na porcie `8099` pozostaje uruchomiony; w stanie bezczynności nie wykonuje wykrywania kamery ani połączenia P2P.
- Pierwsze żądanie `index.m3u8` uruchamia połączenie z chmurą i strumień wideo.
- Kolejne żądania playlisty i segmentów utrzymują transmisję.
- Po 60 sekundach bez żądań HLS zatrzymywane jest pobieranie obrazu przez LTE.
- Watchdog pilnuje rzeczywistych danych wideo, a nie tylko ruchu kontrolnego P2P. Po 20 sekundach bez nowych klatek przerywa zawieszoną sesję.
- Profil kodowania dla Raspberry Pi: 10 FPS, 480×540, x264 ultrafast.
- Nie wymaga lokalnego dostępu do sieci kamery — połączenie korzysta z konta i usług chmurowych iCSee/XM.
- Obsługiwane architektury obrazu: `aarch64` i `amd64`.

## Instalacja w Home Assistant OS

1. Dodaj to repozytorium: **Ustawienia → Aplikacje → Sklepy z aplikacjami → ⋮ → Repozytoria**.
2. Wklej adres: `https://github.com/Jadzidek/ha-icsee-p2p`.
3. Odśwież listę aplikacji i zainstaluj lub zaktualizuj **iCSee P2P Bridge** do wersji 0.1.7.
4. W konfiguracji wpisz login/konto iCSee oraz hasło do konta. `camera_id` pozostaw puste, aby użyć automatycznego wykrywania pierwszej kamery. Wybierz `sd`.
5. Uruchom aplikację. Wersja 0.1.7 domyślnie startuje automatycznie po restarcie HA, ale w stanie bezczynności nie pobiera obrazu z kamery.
6. Gdy klient HLS otworzy adres:

   `http://ADRES_IP_HOME_ASSISTANT:8099/index.m3u8`

   aplikacja rozpocznie wykrywanie kamery i transmisję.

Nie wpisuj loginu ani hasła do plików repozytorium. Konfiguruj je wyłącznie w UI Home Assistant.

## Uwaga dotycząca odtwarzacza

Klient musi obsługiwać HLS i pobierać playlistę oraz segmenty podczas oglądania. Karta/odtwarzacz może nadal odpytwać strumień, gdy dashboard pozostaje otwarty w tle; w takim przypadku aplikacja uzna go za używany. Zamknięcie widoku lub zatrzymanie odtwarzacza powinno zakończyć żądania, a po 60 sekundach zatrzymać transmisję.

Nie używaj adresu HLS w polu `still_image_url` integracji Generic Camera — to pole oczekuje pojedynczego obrazu, a nie strumienia live. Stary Generic Camera, który cyklicznie odpytuje playlistę, może samoczynnie uruchamiać transmisję; do testu oszczędzania LTE używaj właściwego odtwarzacza HLS.

## Bezpieczeństwo

- Port `8099/tcp` serwuje HLS bez uwierzytelniania. Nie wystawiaj go do Internetu, nie przekierowuj portu na routerze i nie publikuj go przez niezabezpieczony reverse proxy.
- Każde urządzenie w zasięgu tej usługi LAN, które pobierze `index.m3u8`, może uruchomić transmisję. Ogranicz dostęp do zaufanej sieci lub VPN.
- Hasło konta jest przekazywane do konfiguracji aplikacji Home Assistant i zapisywane w prywatnym katalogu `/data`; nie commituj `options.json`, `login.txt`, cache ani logów.
- Usługi chmurowe producenta są używane do zestawienia sesji; projekt nie zapewnia lokalnego/offline połączenia.

## Wydajność i ograniczenia

Transkodowanie HEVC → H.264 nadal zużywa CPU, gdy kamera jest oglądana. Wersja 0.1.7 zmniejsza obciążenie do 10 FPS i 480×540. Watchdog zatrzymuje sesję po 20 sekundach bez nowych klatek, a przy braku klienta HLS po 60 sekundach.

## Rozwiązywanie problemów

Zobacz [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).

## Pochodzenie kodu

Transport P2P iCSee/XM pochodzi z projektu [ddev-io/icsee-p2p-camera-client](https://github.com/ddev-io/icsee-p2p-camera-client), opublikowanego na licencji MIT. Obraz dodatku pobiera bibliotekę `xmplayer` z przypiętego commitu upstream podczas budowania. Ten projekt dodaje warstwę uruchomieniową Home Assistant, FFmpeg/HLS i dokumentację wdrożeniową. Zobacz [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
