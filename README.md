# iCSee P2P Bridge for Home Assistant

[![Validate](https://github.com/Jadzidek/ha-icsee-p2p/actions/workflows/validate.yml/badge.svg)](https://github.com/Jadzidek/ha-icsee-p2p/actions/workflows/validate.yml)

Eksperymentalny mostek Home Assistant OS dla kamer iCSee/XM. Pobiera obraz przez konto iCSee i połączenie chmurowe P2P, przekształca HEVC do H.264 i udostępnia strumień HLS dla Home Assistant.

## Transmisja na żądanie i LTE

Dodatek **nie utrzymuje stałego połączenia z kamerą**. Lokalny serwer HTTP i endpoint stanu są lekkie. Dopiero żądanie chronionej playlisty HLS uruchamia wykrywanie kamery, sesję P2P i FFmpeg.

- `/health` zwraca stan i nie uruchamia transmisji.
- Żądania playlisty i segmentów podtrzymują sesję.
- Po 60 sekundach bez żądań playlisty/segmentów watchdog zatrzymuje P2P i FFmpeg — również wtedy, gdy klient nigdy nie otrzymał pierwszej playlisty.
- Stan integracji rozróżnia `idle`, `starting` i `streaming`; `streaming` pojawia się dopiero po przekazaniu pierwszych danych wideo do kodera.
- Profil wyjściowy jest stały: **SD, 7 FPS, 480×540, H.264 ultrafast**. Opcja HD została usunięta, aby nie pobierać niepotrzebnie strumienia o wyższej jakości.

## Instalacja dodatku

1. Dodaj repozytorium dodatków Home Assistant: **Ustawienia → Aplikacje → Sklepy z aplikacjami → ⋮ → Repozytoria**.
2. Wklej `https://github.com/Jadzidek/ha-icsee-p2p`.
3. Zainstaluj **iCSee P2P Bridge** w wersji **0.2.0**.
4. Wygeneruj losowy token dostępu o długości 64 znaków. W PowerShell (Windows) możesz użyć:

   ```powershell
   $bytes = New-Object byte[] 32
   [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
   $token = -join ($bytes | ForEach-Object { $_.ToString("x2") })
   $token
   ```

5. W konfiguracji dodatku wpisz konto i hasło iCSee, a wygenerowany token w polu `api_token`. `camera_id` może pozostać puste, aby wybrać pierwszą kamerę z konta.
6. Zapisz konfigurację i uruchom dodatek.

**Ważne:** po aktualizacji do 0.2.0 trzeba ustawić `api_token` przed uruchomieniem dodatku. Wersja 0.2.0 nie uruchomi niezabezpieczonego serwera, jeśli tokenu brakuje lub jest zbyt krótki.

## Natywna integracja Home Assistant

Repozytorium zawiera integrację `iCSee P2P Bridge`, która tworzy encję kamery i sensor stanu. Zainstaluj ją przez HACS/Marketplace jako integrację niestandardową, wskazując repozytorium `https://github.com/Jadzidek/ha-icsee-p2p` (typ: **Integration**). Następnie uruchom ponownie Home Assistant.

1. Przejdź do **Ustawienia → Urządzenia i usługi → Dodaj integrację → iCSee P2P Bridge**.
2. Podaj adres IP Home Assistanta, np. `192.168.1.87`, port `8099` i ten sam token, który zapisałeś w opcjach dodatku.

Integracja tworzy:
- `camera.icsee_x6c_weq` — kamera ze źródłem HLS dla Home Assistant Stream;
- `sensor.icsee_p2p_status` — stany `idle`, `starting`, `streaming`.

Odczyt stanu odbywa się co 30 sekund przez chroniony endpoint `/health`; nie pobiera obrazu i nie zużywa transferu kamery. Dane logowania iCSee pozostają wyłącznie w konfiguracji dodatku. Token dostępu jest przechowywany w danych wpisu integracji i używany do dostępu do mostka.

## Odtwarzanie na telewizorze

Po dodaniu integracji można wysłać strumień na kompatybilny odtwarzacz przez akcję Home Assistant:

```yaml
action: camera.play_stream
target:
  entity_id: camera.icsee_x6c_weq
data:
  media_player: media_player.tv
```

Zastąp `media_player.tv` rzeczywistą encją telewizora. Kompatybilność zależy od integracji odtwarzacza i obsługi formatu strumienia przez TV. Home Assistant pośredniczy w obrazie przez integrację Stream — telewizor nie musi łączyć się bezpośrednio z portem dodatku.

## Bezpośredni test HLS

Adres playlisty ma postać:

```text
http://ADRES_IP_HOME_ASSISTANT:8099/TWOJ_TOKEN/index.m3u8
```

Używaj dokładnie tego samego tokenu, który ustawiono w dodatku i integracji. Nie umieszczaj adresu z tokenem w publicznych automatyzacjach, zrzutach ekranu ani logach.

Nie używaj playlisty w polu `still_image_url` integracji Generic Camera — to pole oczekuje pojedynczego obrazu.

## Bezpieczeństwo

- Wszystkie endpointy wymagają tokenu w ścieżce URL: status, playlista i segmenty.
- Serwer udostępnia wyłącznie `health`, `index.m3u8` i wygenerowane segmenty `segment_*.ts`; nie udostępnia listy katalogów ani innych plików.
- Nie przekierowuj portu 8099 z Internetu. Token nie zastępuje firewalla ani zaufanej sieci LAN/VPN.
- Nie publikuj `options.json`, `login.txt`, tokenu, Cloud ID ani logów zawierających dane konta.

## Rozwiązywanie problemów

Zobacz [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).

## Pochodzenie kodu

Transport P2P iCSee/XM pochodzi z projektu [ddev-io/icsee-p2p-camera-client](https://github.com/ddev-io/icsee-p2p-camera-client), opublikowanego na licencji MIT. Biblioteka `xmplayer` jest pobierana z przypiętego commitu upstream podczas budowania obrazu dodatku.
