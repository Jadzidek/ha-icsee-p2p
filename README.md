# iCSee P2P Bridge for Home Assistant

[![Validate](https://github.com/Jadzidek/ha-icsee-p2p/actions/workflows/validate.yml/badge.svg)](https://github.com/Jadzidek/ha-icsee-p2p/actions/workflows/validate.yml)

Eksperymentalna aplikacja Home Assistant OS, która łączy się z kamerami iCSee/XM przez konto aplikacji iCSee, odbiera strumień P2P przez usługi chmurowe producenta, konwertuje HEVC do H.264 i udostępnia obraz jako HLS przez HTTP.

## Mostek i oszczędzanie LTE

Wersja dodatku 0.1.9 udostępnia lokalny endpoint stanu \`/health\`, który nie uruchamia połączenia z kamerą. Sam mostek startuje automatycznie, ale wykrywanie kamery, połączenie P2P i FFmpeg uruchamia dopiero żądanie \`GET /index.m3u8\`. Żądania playlisty i segmentów HLS podtrzymują sesję. Po 60 sekundach bez żądań klienta aplikacja zatrzymuje P2P i FFmpeg.

Profil kodowania: 7 FPS, 480×540, x264 ultrafast. Obsługiwane architektury: \`aarch64\` i \`amd64\`.

## Instalacja dodatku

1. Dodaj repozytorium w Home Assistant: **Ustawienia → Aplikacje → Sklepy z aplikacjami → ⋮ → Repozytoria**.
2. Wklej \`https://github.com/Jadzidek/ha-icsee-p2p\`.
3. Zainstaluj lub zaktualizuj **iCSee P2P Bridge** do wersji **0.1.9**.
4. W konfiguracji wpisz login/konto iCSee oraz hasło do konta. \`camera_id\` pozostaw puste, aby automatycznie wykryć pierwszą kamerę. Wybierz \`sd\`.
5. Uruchom dodatek.

## Natywna integracja Home Assistant

Repozytorium zawiera również integrację \`iCSee P2P Bridge\`, instalowaną przez HACS.

1. Zainstaluj lub zaktualizuj dodatek do wersji **0.1.9** albo nowszej.
2. W HACS otwórz menu **⋮ → Repozytoria niestandardowe**.
3. Dodaj \`https://github.com/Jadzidek/ha-icsee-p2p\` i wybierz typ **Integration**.
4. Pobierz **iCSee P2P Bridge** z HACS i uruchom ponownie Home Assistant.
5. Otwórz **Ustawienia → Urządzenia i usługi → Dodaj integrację → iCSee P2P Bridge**.
6. Jako host wpisz adres Home Assistanta, np. \`192.168.1.87\`, a port pozostaw \`8099\`.

Integracja tworzy:
- encję kamery \`camera.icsee_x6c_weq\` z obsługą strumienia HLS;
- encję sensora \`sensor.icsee_p2p_status\` ze stanem \`idle\` / \`streaming\`.

Sprawdzenie połączenia i odczyty statusu korzystają tylko z \`/health\`; nie pobierają obrazu z LTE. Dopiero otwarcie strumienia przez encję kamery uruchamia transmisję. Integracja nie przechowuje loginu ani hasła iCSee — dane logowania pozostają w konfiguracji dodatku.

## Odtwarzanie na TV

Po dodaniu integracji można wysłać strumień kamery na kompatybilny odtwarzacz/telewizor przez standardową akcję Home Assistant \`camera.play_stream\`.

Przykład automatyzacji lub skryptu:

\`\`\`yaml
action: camera.play_stream
target:
  entity_id: camera.icsee_x6c_weq
data:
  media_player: media_player.tv
\`\`\`

Zastąp \`media_player.tv\` rzeczywistą encją swojego telewizora. Odtwarzacz musi obsługiwać format HLS. Home Assistant pośredniczy w strumieniu przez integrację Stream; TV nie musi łączyć się bezpośrednio z portem dodatku.

## Test i odtwarzacz HLS

Adres testowy dodatku:

\`http://ADRES_IP_HOME_ASSISTANT:8099/index.m3u8\`

Klient musi cyklicznie pobierać playlistę i segmenty HLS. Nie używaj adresu HLS w polu \`still_image_url\` integracji Generic Camera — to pole oczekuje pojedynczego obrazu.

## Bezpieczeństwo

Port 8099 udostępnia HLS i prosty endpoint stanu bez uwierzytelniania. Nie przekierowuj go do Internetu i nie wystawiaj publicznie. Ogranicz dostęp do zaufanej sieci LAN lub VPN. Nie publikuj \`options.json\`, \`login.txt\`, tokenów ani logów z danymi konta.

## Rozwiązywanie problemów

Zobacz [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).

## Pochodzenie kodu

Transport P2P iCSee/XM pochodzi z projektu [ddev-io/icsee-p2p-camera-client](https://github.com/ddev-io/icsee-p2p-camera-client), opublikowanego na licencji MIT. Biblioteka \`xmplayer\` jest pobierana z przypiętego commitu upstream podczas budowania obrazu dodatku.
