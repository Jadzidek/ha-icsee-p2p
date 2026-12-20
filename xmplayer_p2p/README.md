# iCSee P2P Bridge

Eksperymentalny mostek iCSee/XM P2P do HLS w Home Assistant OS.

Aplikacja loguje się na konto iCSee, wykrywa kamerę przypisaną do konta, pobiera wideo przez relay P2P, konwertuje HEVC do H.264 i serwuje playlistę HLS pod adresem `http://ADRES_IP_HOME_ASSISTANT:8099/index.m3u8`.

Przed instalacją przeczytaj [DOCS.md](DOCS.md), w szczególności ostrzeżenia dotyczące portu 8099. Port nie ma uwierzytelniania i nie wolno przekierowywać go do Internetu.

To projekt eksperymentalny. Zapis playlisty i segmentów został potwierdzony na kamerze iCSee X6C-WEQ, ale odtwarzanie przez każdy klient Home Assistant i długotrwała stabilność nie są jeszcze potwierdzone.
