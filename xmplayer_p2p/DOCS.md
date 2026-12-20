# iCSee P2P Bridge — dokumentacja

## Wymagania

- Home Assistant OS z obsługą aplikacji/add-onów.
- Dostęp wychodzący do usług HTTPS iCSee/XM oraz serwerów P2P/relay producenta.
- Konto iCSee, któremu udostępniono kamerę.
- Architektura `aarch64` lub `amd64`.

## Konfiguracja

W formularzu aplikacji podaj konto i hasło do aplikacji iCSee. Nie używaj lokalnego hasła urządzenia ani hasła do Wi-Fi.

- `account`: login/e-mail konta iCSee.
- `password`: hasło konta iCSee.
- `camera_id`: pozostaw puste, aby aplikacja wykryła i wybrała pierwszą kamerę konta; opcjonalnie wpisz ID urządzenia.
- `quality`: zacznij od `sd`; `hd` może zwiększyć obciążenie CPU i transfer.

## Strumień HLS

Aplikacja udostępnia playlistę pod adresem:

`http://ADRES_IP_HOME_ASSISTANT:8099/index.m3u8`

Najpierw sprawdź adres w odtwarzaczu HLS w tej samej sieci. Samo utworzenie playlisty nie gwarantuje kompatybilności z każdym klientem Home Assistant. Nie używaj tej playlisty w `still_image_url` integracji Generic Camera.

## Bezpieczeństwo

Port 8099 nie ma uwierzytelniania. Nie przekierowuj go z Internetu i nie udostępniaj publicznie. Używaj zaufanej sieci LAN lub VPN. Nie publikuj plików `/data/options.json`, `/data/login.txt`, tokenów ani logów z danymi konta.

## Diagnostyka

Przejrzyj [Troubleshooting](../docs/TROUBLESHOOTING.md). Przy zgłoszeniu usuń z logów hasła, tokeny, Cloud ID, identyfikatory konta i publiczne adresy IP.
