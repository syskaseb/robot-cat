# Pierwsze włączenie prototypu — karta dwóch osób

**Osoba A** obsługuje źródło, S0 i S1 oraz asekuruje podparty tułów. **Osoba B** mierzy i zapisuje wyniki. Poniżej podano stany oczekiwane dla jednego źródła na wejściu baterii. Karta służy pierwszej próbie stacjonarnej.

1. **Bez zasilania.** Odpiąć XT60, monitor P309 od złącza balansu i zewnętrzne USB. Sprawdzić polaryzację, wkładki, ciągłość i brak zwarcia. Tor dodatni to XT60 → F0 30 A → POST_F0 → S0 LINE/LOAD → P_SYS. Na odłączonej wiązce sprawdzić oba styki S1 (2–3 i 5–6) w OFF i ON. Przymierzyć tacę i osłonę, sprawdzić odstęp LINE od E1 i MTA RR. [Carling i kolejność wyłączenia](../print-package-2026-11-25/s0-keyless/ZASILANIE.md) · [Taca i osłona](../print-package-2026-11-25/s0-keyless/naroza-zadu/START_HERE.md) · [Bateria i oba złącza](../print-package-2026-11-25/s0-keyless/wymiana-baterii/START_HERE.md)

   **Obsada wkładek.** Porównaj 23 oznaczenia z [tabelą wkładek](../README.md#przewody-i-wkładki-na-jednego-kota). Dla czterech nóg sprawdź oprawki MTA0100335 i wkładki MINIVAL 10 A. Wrześniowy plan podawał starszy format 5 × 20 mm. Przy rozbieżności ustal typ dostarczonej części i prześledź oba końce odłączonej gałęzi przed zasileniem. [Wybrane części i liczby montażowe](../print-package-2026-11-25/source/selected-components.csv) · [Schemat, arkusze 2, 6, 8, 9, 11 i 13–15](../print-package-2026-11-25/source/robot_cat-schematic.pdf)

2. **Najpierw same szyny.** Odpiąć Pi i wszystkie 15 serw. Przy S0/S1 OFF podłączyć jedno źródło z ograniczeniem prądu przez normalne wejście i F0. Włączyć S0, obserwować prąd załączenia na zasilaczu. Sprawdzić kolejno S1 **OFF → ON → OFF** według tabeli. Napięcia mierzyć równolegle. Przed przekładaniem klipsów lub rozpinaniem złączy odłączyć źródło.

| Gdzie mierzy osoba B | S0 ON, S1 OFF po zaniku napięcia | S0 ON, S1 ON |
|---|---|---|
| Koniec kabla do Pi, W079/W080, VBUS–GND przez adapter pomiarowy USB-C | 5,10 V (P_SYS → F_PI → MAIN) | 5,10 V |
| Wtyki wiązki ST, czerwony V do czarnego G, dla każdej z 12 osi | ≈0 V. S1 2–3 odcina P_FRONT (FL/FR), 5–6 odcina P_REAR (RL/RR) | Napięcie źródła przez wkładkę nogi 10 A i indywidualną 4 A |
| Rozpięte JR po stronie wiązki HY/HP/TY, środkowy czerwony V+ do brązowego GND | ≈0 V. P_REAR zasila F_AUX i przetwornicę AUX | 6 V za osobnymi wkładkami 1 A. Przed nimi mierzyć P_AUX.2 do G_AUX.2 |
| E1, wyjście U_PWM.1 do U_PWM.2 (GND) | ≈0 V. P_REAR zasila F_PWM i regulator przez JPWM | 5 V dla strony B bufora U1. Na rozpiętym JPWM_SOURCE.1–.2 jest *wejście* regulatora o napięciu źródła |

Sprawdzić oznaczenia rzeczywistych wtyków i widok od strony przewodów. Do ciasnych gniazd użyć pasującej przejściówki. Dostęp do lutów E1 wymaga odsłonięcia płytki i bezpiecznego zamocowania izolowanych klipsów przed zasileniem. Jeśli punkt jest niedostępny, zapisać „nie zmierzono”. [Mapa przewodów](../MONTAZ-POLACZENIA.csv) · [Piny i sieci](../print-package-2026-11-25/source/pinouts.csv)

3. **Pi i sterowniki, serwa nadal odpięte.** Po pomiarach szyn wyłączyć S0 i odłączyć źródło. Podłączyć Pi, po czym przywrócić źródło i włączyć S0 przy S1 OFF. Wejścia S1.2 i S1.5 pozostają na napięciu źródła. MAIN zasila również wzmacniacz. Pi zasila logikę adaptera BUS przez USB2_A, mikrofon przez USB2_B i kamerę przez CSI. Z Pi H1 płynie 3,3 V do PCA9685 (JP3.2), strony A bufora U1 i czujników. Sprawdzić JP3.2–JP3.6. BUS w trybie B ma do nóg tylko D/G, H3.2 V pozostaje wolny, drugie gniazda ST puste. Mapa nie przewiduje zasilania napędów z USB ani z pinów 5 V GPIO. Podłączony P309 pobiera zasilanie bezpośrednio z balansu również przy S0 OFF. Obce źródła USB odpiąć na czas prób. Nieoczekiwane napięcie na odciętej szynie po jej rozładowaniu wymaga ustalenia drogi na egzemplarzu.
4. **Kontrola na pustych złączach.** Odpiąć wszystkie 12 ST i 3 MG. Przy zimnym starcie Pi i po restarcie sprawdzić analizatorem lub oscyloskopem stan spoczynkowy: U1 /OE HIGH, trzy JR bez impulsów, BUS bez komend ruchu i włączenia momentu. Woltomierz może pominąć krótki impuls.
5. **Powrót S1 podczas zadania.** Nadal na pustych JR podać pojedynczy kanał testowy, potwierdzić jego okres i szerokość oraz brak impulsów na dwóch pozostałych. Przy działającym Pi przełączyć S1 OFF → ON. Zapisać, na którym JR i z jaką szerokością powrócił sygnał. Zakończyć zadanie, potwierdzić spoczynek i powtórzyć OFF → ON w spoczynku. Oczekiwane zachowanie obu stanów opisano [poniżej](#powrót-s1-podczas-pracy).

**Normalne wyłączenie po próbie bez napędów.** Pozostawić /OE HIGH, wyłączyć S1, zamknąć system Pi, jeśli pracuje, następnie wyłączyć S0. **Przerwanie próby** przy niezamierzonym ruchu, blokadzie, grzaniu lub błędnym napięciu oznacza natychmiastowe S1 OFF i S0 OFF bez czekania na system. Przy podejrzeniu usterki zasilania od razu odciąć źródło. Przed dotykaniem wiązki odłączyć także XT60, balans i USB.

## Neutral orczyków MG92B przed sprzęgnięciem głowy i ogona

| Wiązka i kanał PCA | Jak ustawić podparty człon przy rozłączonym napędzie |
|---|---|
| HY · CH0 | Głowa skierowana na wprost w osi tułowia. Tuleja obraca się wokół pionowej Z, zakres CAD ±20°. |
| HP · CH1 | Przy HY na wprost ustawić jarzmo według bocznego widoku neutralnego złożenia. Oś poprzeczna Y obraca się razem z tuleją, zakres CAD ±10°. |
| TY · CH2 | Ustawić nasadę według bocznego widoku neutralnego. Ogon już wtedy zakręca ku górze. Obraca się wokół poprzecznej Y o ±15° w CAD. Do wsuwania tacy podnieść nasadę do −15° z założonym środkiem i długim cięgłem. Końcówkę i krótkie cięgło dołączyć po zamknięciu osłony. |

[Osie szyi I24](iteracje/24-montaz-szyi/README.md#ruch-i-jakość-siatek) · [Bok neutralnego kota](../print-package-2026-11-25/s0-keyless/ogon-czlonowy/Ogon-bok.png) · [Pozycja ogona do montażu](../print-package-2026-11-25/s0-keyless/ogon-czlonowy/START_HERE.md#montaż-bez-zasilania)

1. **Przed założeniem orczyka.** Odłączyć XT60, balans i USB. Unieruchomić korpus jednego MG, podeprzeć i odsprzęgnąć ruchomy człon. Pozostałe 14 serw zostawić odpięte. Zaznaczyć pozycję z tabeli na części stałej i ruchomej. Wału serwa nie obracać ręką do oporu. Dostawca podał 20 zębów, czyli 18° na jeden ząb. Sprawdzić wielowypust i osadzenie na egzemplarzu. Pozycja dostawy i impuls odpowiadający znakom są nieznane. [Dane dostawcy i zakres przymiarki](../reference/mg92b-horn-2026-09-23/botland-followup-2026-10-12.json)
2. **Przed podłączeniem MG.** Wszystkie trzy kanały mają fabrycznie nieustaloną kalibrację egzemplarza (`actual_calibration=false` w mapie projektu). Najpierw wykonać kroki 4–5 na pustych złączach. Dla wybranej osi zmierzyć okres i szerokość impulsu, a na dwóch pozostałych potwierdzić brak impulsów także przy wspólnym /OE LOW. [Mapa kanałów](../electronics/full-cat/connection-map-e4-r1/netlist.json)
3. **Pierwszy impuls na wolnym wale.** Po sprawdzeniu sygnałów odłączyć źródła, wpiąć tylko oznaczony MG bez orczyka i włączyć S0, potem S1, przy rozbrojonych wyjściach i źródle z ograniczeniem prądu. Operator zezwala na sygnał początkowy w zakresie potwierdzonym dla danego serwa. Zaznaczyć ustalone położenie wału względem korpusu. Małym krokiem sprawdzić znak ruchu i powrót do znaku. Przy dobijaniu, brzęczeniu lub wzroście prądu przerwać próbę. Nie szukać końców ruchu.
4. **Indeks i korekta.** Rozbroić wyjścia, wyłączyć S1 i S0, odłączyć źródła. Bez przestawiania wału nałożyć orczyk na najbliższy pasujący ząb i sprawdzić zgranie klucza z podpartym członem w zerze. Jeśli pozostaje odchyłka, rozsprzęgnąć i skorygować impuls z orczykiem swobodnym. Przed każdym przełożeniem orczyka ponownie odłączyć zasilanie. Zapisać osobno dla HY, HP i TY kanał, zmierzony okres i impuls zera w µs, znak ruchu oraz znak indeksu. Sprzęgnąć oś bez naprężenia dopiero po powtarzalnym powrocie do znaków. Pierwszą próbę sprzęgniętej osi zacząć od jej zapisanego zera na podporze i małego ruchu w obie strony. Granice robocze ustalić na egzemplarzu z zapasem do kolizji.

### Powrót S1 podczas pracy

Przy S0 ON przejście S1 na OFF odcina AUX 6 V serw i PWM5 strony B bufora U1. Pi nadal zasila PCA na JP3.2 i stronę A bufora napięciem 3,3 V. S1 nie resetuje rejestrów kanałów. BCM17 (H11) steruje wspólnym /OE **bufora U1** na pinie 22. R15 (10 kΩ do 3,3 V) podciąga go przy zwolnionym GPIO. Jeżeli GPIO nadal wymusza LOW, powrót S1 może przepuścić ostatni PWM bez nowego zapisu. Mapa nie prowadzi sygnału stanu S1 do Pi. [Mapa E4, rozpinanie](../electronics/full-cat/connection-map-e4-r1/README.md#rozpinanie-i-granice-wyników) · [NXP PCA9685, §7.5](https://www.nxp.com/docs/en/data-sheet/PCA9685.pdf) · [TI U1, tabela funkcji](https://www.ti.com/lit/ds/symlink/sn74lvc8t245.pdf)

**S1 ON oznacza zgodę na natychmiastowy ruch.** Jeśli Pi podtrzymuje zadanie, MG głowy lub ogona może od razu ruszyć do ostatniej zadanej pozycji. Prototyp dopuszcza to zachowanie bez dodatkowego uzbrajania. Jeśli po przywróceniu S1 chcesz zachować bezruch, najpierw zakończ zadanie w sterowniku i potwierdź wyłączenie sygnału. Przy pierwszych próbach podeprzyj tułów, trzymaj łapy nad stołem i ręce poza mechanizmami.

**Nogi ST3215.** S1 przywraca im zasilanie. Zachowanie zależy od stanu serwa po włączeniu i ramek wysyłanych przez Pi. Sprawdź najpierw jedną oznaczoną, odciążoną oś, obserwując oddzielnie ruch po powrocie zasilania oraz reakcję na kolejną ramkę. Zapisz wynik zanim dołączysz pozostałe nogi.

**Odtworzenie offline z katalogu głównego repozytorium.** Pierwsza komenda pokazuje plan jednej osi. Dopisanie `--arm-fake` pokazuje jedną ramkę w pamięci, po czym model blokuje U1 i czyści trzy kanały. Okres 20 000 µs oraz zakres wejścia 1450–1550 µs służą wyłącznie fikcyjnym danym testowym. Wartości dla egzemplarza pozostają nieustalone. Druga komenda sprawdza m.in. powrót starego impulsu przy utrzymanym /OE LOW. Model opisuje stany ustalone, bez pomiaru czasu zaniku szyn i zachowania serwa.

```sh
python -B hardware/glowa-od-nowa/pierwszy_pwm_offline.py --channel 1 --pulse-us 1475
python -B -m unittest discover -s hardware/glowa-od-nowa -p test_pierwszy_pwm_offline.py -v
```

## Okna kamery i ToF po złożeniu Kopuły I24

Próbę wykonać w warunkach kroku 3, z podpartą głową, przy S1 OFF i odpiętych 15 serwach. Osoba A ustawia cel względem badanej optyki, osoba B zapisuje klatki lub odczyty. Zebrać wzorzec z odsłoniętym modułem przed montażem i powtórzyć po założeniu oprawy, maski i noska, odtwarzając położenie modułu względem celu i oświetlenie. Przed zmianą montażu wyłączyć Pi i odłączyć źródła.

- **Kamera CSI.** Ustawić płaską kratę sięgającą poza wszystkie cztery narożniki kadru. Użyć tego samego trybu pełnego pola, ostrości i ekspozycji. Porównać widoczność kraty w środku i narożnikach, szczególnie na dole od strony noska. Zapisać, czy po montażu znika fragment kraty lub pojawia się dodatkowe zaciemnienie. W CAD oś jest wolna, a skrajny promień z centrum okna w tym narożniku trafia w zewnętrzną powierzchnię noska. [Pomiar pola kamery](iteracje/22-poduszki-V1b-i-nasady/kamera.json)
- **ToF VL53L5CX.** Ustawić matową planszę prostopadle do osi ToF, kolejno np. 0,5 i 1 m od czujnika. W obu pozycjach plansza powinna wypełniać całe pole. Przy tych samych ustawieniach zapisać po kilka map 8 × 8 z odległością i statusem każdej strefy. Sprawdzić, czy po montażu któraś strefa stale zgłasza bliski cel lub traci odczyt, choć przed montażem śledziła obie odległości. W CAD obudowa pozostawia wolne pole trzech okien optycznych. Wpływ odbić podczerwieni od wydruku i wykończenia wymaga tej próby na egzemplarzu. [Przekroje pól optycznych](iteracje/22-poduszki-V1b-i-nasady/pola.json)

## Mikrofon USB i głośnik I²S

**Przed zamknięciem.** ReSpeaker Lite mocuje się na dwóch śrubach przedniego pokładu. Jego USB-C prowadzi osobnym kablem EXT025 do górnego czarnego USB2_B na Pi. Głośnik 4 Ω / 5 W trzymają boczne zaczepy tylnej tacy. W złożeniu `3d4173b1` kołnierz nad mikrofonem i osłona nad głośnikiem zasłaniają prostą drogę ku górze w badanych przekrojach. Komory mają pośrednie przejścia ku dołowi po stronie +Y, widoczne odpowiednio przy X ≈ −46 i +105 mm. Przymierzyć pokłady z wpiętym USB, zostawić odsłonięte porty mikrofonu, membranę i te przejścia. [Montaż pokładów i złączy](../print-package-2026-11-25/MONTAZ.md) · [Aktualne złożenie](../przymiarka-grudzien/Mruczek-grudzien.FCStd)

**Tor głośnika.** MAIN zasila MAX98357A napięciem 5,1 V przez EXT018/019. Sygnały z Pi to H12/BCM18 → BCLK, H35/BCM19 → LRC i H40/BCM21 → DIN. Przy odłączonym zasilaniu prześledzić oba przewody BTL: X1.2 VO+ → głośnik + (EXT023), X1.1 VO− → głośnik − (EXT024). Oba końce zaizolować osobno i pozostawić odseparowane od masy. Wyjścia głośnikowe ReSpeakera pozostają wolne. [Mapa przewodów](../MONTAZ-POLACZENIA.csv)

**Krótka próba w warunkach kroku 3.** S1 OFF, wszystkie serwa odpięte. Na Pi uruchomić `arecord -l` dla wejść i `aplay -l` dla wyjść. Repozytorium nie dostarcza skonfigurowanej karty SD. Jeśli brakuje wyjścia I²S, sprawdzić w wykazie nakładek zainstalowanego firmware obsługę `dtoverlay=max98357a,no-sdmode` (SD wzmacniacza jest niepodłączone). Na Raspberry Pi OS Bookworm i nowszym wpis należy do `/boot/firmware/config.txt`. Po skonfigurowaniu i restarcie powtórzyć listowanie. Brak wyjścia I²S lub zajęte urządzenie pozostawia próbę głośnika otwartą. [Nakładka Raspberry Pi i parametr no-sdmode](https://github.com/raspberrypi/firmware/blob/master/boot/overlays/README) · [Mapa niewykorzystanych pinów](../print-package-2026-11-25/source/connections.json)

W powłoce ustawić `MIC` oraz `AMP` na odczytane pary `numer_karty,numer_urządzenia`, odpowiednio dla wejścia ReSpeaker Lite i wyjścia MAX98357A. Potrzebne są `arecord` i `aplay` z pakietu alsa-utils oraz `sox` do przygotowania cichego tonu. Nagrać tę samą frazę z tej samej odległości, przy milczącym głośniku. Osobno odsłuchać półsekundowy ton o amplitudzie 1% pełnej skali z głośnika na tacy.

```sh
stan=otwarty
arecord -D "plughw:${MIC:?ustaw MIC z arecord -l}" -f S16_LE -r 16000 -c 2 -d 4 -V stereo "mikrofon-$stan.wav"
sox -n -r 48000 -b 16 -c 2 ton-cichy.wav synth 0.5 sine 440 vol 0.01 &&
aplay -D "plughw:${AMP:?ustaw AMP z aplay -l}" ton-cichy.wav
```

Po założeniu osłon przy odłączonym zasilaniu ponownie sprawdzić numery kart, ustawić `stan=zamkniety` i powtórzyć nagranie oraz odtwarzanie tego samego tonu. Porównać czytelność obu nagrań, słyszalność tonu z zewnątrz i ewentualne brzęczenie osłony przy identycznym poziomie. Zanotować osobny wynik dla każdego toru.

## Chłodzenie Pi 4B przy zamkniętym korpusie

**Przymiarka bez zasilania.** Spisać oznaczenie i zmierzyć wysokość chłodzenia na posiadanym Pi. Projekt rezerwuje 85 × 56 × 26 mm nad PCB na elementy i powietrze. Model radiatora jest nieustalony. W neutralnym złożeniu `3d4173b1` przestrzeń nad procesorem łączy się z otoczeniem dwiema drogami. Dolny dopływ jest możliwy przy przedniej dolnej osłonie od strony Carlinga (+Y, przekrój X ≈ −53 mm, wyjście na zewnątrz przy Z ≈ 69 mm). Górny odpływ jest możliwy przy kołnierzu szyi po przeciwnej stronie (X ≈ −63 mm, Z ≈ 163 mm). To przekroje wolnej przestrzeni w CAD. Przy założonych pokrywach sprawdzić, czy rzeczywiste chłodzenie ma odstęp od osłony oraz czy taśma CSI przy ruchu głowy, oba kable USB danych/audio i wtyk zasilania pozostawiają te przejścia wolne. [Rezerwa i położenie CPU](../print-package-2026-11-25/evidence/front-pi-assembly.json) · [Dostęp do CSI i USB-C](../print-package-2026-11-25/evidence/ab43-pi-connector-access.json)

**Próba po montażu, przy S1 OFF i wszystkich serwach odpiętych.** Porównać korpus otwarty nad Pi i kompletnie zamknięty. Użyć tego samego chłodzenia, zasilania, położenia głowy i ułożenia kabli. Dla każdej próby wykonać osobny zimny start, zapisać temperaturę otoczenia i zacząć przy zbliżonej temperaturze SoC. Przed zmianą osłony wyłączyć Pi i odłączyć źródła.

1. Na docelowym Raspberry Pi OS 64-bit sprawdzić `stress-ng --version`, `vcgencmd measure_temp` i `vcgencmd get_throttled`. Zapisać stan początkowy. Brak narzędzia lub błędny odczyt oznacza brak wyniku. [System projektu](../../docs/adr/0001-prototyp-zasilania-i-modularny-komputer.md) · [Narzędzia Raspberry Pi OS](https://www.raspberrypi.com/documentation/computers/os.html#vcgencmd) · [stress-ng dla arm64](https://packages.debian.org/bookworm/stress-ng)
2. W pierwszym terminalu uruchomić poniższy zapis, zmieniając nazwę pliku na `pi-zamkniety.log` przy drugiej próbie. W drugim wykonać w obu próbach `stress-ng --cpu 4 --cpu-method int64 --timeout 15m --metrics-brief`. Zapisać czas rozpoczęcia i zakończenia obciążenia. Zakończyć zapis po ostatniej próbce. Przy ograniczaniu zegara lub niedonapięciu przerwać obciążenie i zachować log.

   ```sh
   while true; do
     printf '%s ' "$(date -Is)"
     vcgencmd measure_temp && vcgencmd get_throttled || break
     sleep 10
   done | tee pi-otwarty.log
   ```

3. Porównać maksymalną temperaturę SoC ponad otoczeniem, przebieg ostatnich minut i nowe flagi. Rosnąca temperatura przy końcu próby pozostawia wynik dla dłuższej pracy otwarty. Bity 0/1/2/3 oznaczają kolejno niedonapięcie, limit zegara ARM, throttling i miękki limit temperatury. Bity 16–19 pamiętają odpowiadające zdarzenia od startu. Nowe niedonapięcie wymaga sprawdzenia zasilania przed oceną chłodzenia. Ograniczanie tylko po zamknięciu, przy wyższej temperaturze i bez niedonapięcia, wskazuje na gorsze odprowadzanie ciepła. [Znaczenie bitów firmware](https://www.raspberrypi.com/documentation/computers/os.html#get_throttled)

## Oprogramowanie Pi przed pierwszym podłączeniem osi

**Spis z karty SD.** W kroku 3, z S1 OFF i odpiętymi serwami, uruchomić poniższą komendę na Pi z katalogu głównego projektu.

```sh
python3 -B hardware/glowa-od-nowa/sprawdz_pi.py
```

Komenda odczytuje opis systemu i płytki, metadane jądra oraz obecność węzłów i programów. Kod 1 oznacza brak lub niejednoznaczność wskazaną w wierszu. Na karcie 64-bit nazwa „Debian GNU/Linux” jest możliwa. Skrypt sprawdza też znacznik obrazu Raspberry Pi i architekturę procesu. Przy braku programu sprawdzić nazwę i PATH na tej karcie. Do późniejszego zdjęcia rozpoznawane są nazwy `rpicam-still` i starsza `libcamera-still`.

Kod 0 oznacza kompletny spis w chwili odczytu. Dopasować pokazany port USB rodziny CH343 do kabla BUS i osobny port nagrywania do ReSpeaker Lite. Sam kontroler I²C na GPIO 2/3 nie potwierdza PCA ani ToF, a wpis IMX708 nie potwierdza obrazu. Stan napędów i sygnały przy rozruchu podlegają krokowi 4. [Schemat BUS z CH343P](../reference/pi-interface-2026-10-01/BusServoAdapterA-schematic.pdf) · [Identyfikatory rodziny WCH](https://github.com/WCHSoftGroup/ch343ser_linux/blob/main/driver/ch343.c) · [Obsada USB i CSI](../electronics/full-cat/closed-prototype-add7-2026-11-16/README.md)

Repozytorium zawiera sterowanie symulacją. `sim.launch.py` domyślnie uruchamia węzeł chodu (`start_gait=true`), a teleop publikuje polecenia ROS. Na Pi uruchamia się osobno sterownik sprzętowy. Instalację, konfigurację i komendy opisuje [instrukcja sterownika ST/PCA](../pi_driver/README.md). Podczas pierwszych prób uruchamiaj go ręcznie. Stan dostarczonej karty SD pozostaje do sprawdzenia. Przy odpiętych napędach sprawdzić usługi systemowe i użytkownika, zadania startowe oraz procesy korzystające z adaptera. Po restarcie i powrocie S1 sprawdzić sygnały zgodnie z pkt 4–5. [Launch symulacji](../../src/robot_cat_bringup/launch/sim.launch.py) · [Interfejs Gazebo](../../src/robot_cat_description/urdf/cat.ros2_control.xacro) · [Teleop](../../src/robot_cat_teleop/robot_cat_teleop/keyboard_teleop.py)

| Fizyczna wiązka | Planowane ID ST w kolejności 1 = Hip, 2 = Knee, 3 = Ankle | Kod nogi w CAD |
|---|---|---|
| FL1–3, przednia lewa | 1, 2, 3 | RL |
| FR1–3, przednia prawa | 4, 5, 6 | RR |
| RL1–3, tylna lewa | 7, 8, 9 | FL |
| RR1–3, tylna prawa | 10, 11, 12 | FR |

Wszystkie ID mają status `configured_physically=false`. Dla MG właściwym identyfikatorem jest kanał PCA: CH0 = obrót głowy (HY), CH1 = pochylenie głowy (HP), CH2 = ogon góra–dół (TY). Kalibracja pozostaje otwarta. Przy oznaczaniu kabli użyć bieżącego CSV: powroty W069–W074 zajmują w RL_G i RR_G pozycje 1/2/3; w starszej mapie osi podano 2/3/4. [Plan ID i kanałów](../electronics/full-cat/connection-map-e4-r1/netlist.json) · [Osie fizyczne i CAD](../electronics/full-cat/w5-leg-source-map-r1/interface.json) · [Aktualne końce wiązek](../MONTAZ-POLACZENIA.csv)

**Identyfikacja jednego ST.** W projektowym ZIP-ie przykład `STServo_Python/stservo-env/sms_sts/ping.py` używa `scservo_sdk.sms_sts` i ma wpisane ID 254. SDK odrzuca ten adres przed wysłaniem ramki. Dla jednego adresu, np. 1, metoda `ping(1)` wysyła PING, a po odpowiedzi odczytuje dwa bajty numeru modelu. Po braku odpowiedzi zgłasza timeout. [Archiwum projektu](../reference/power-platform-2026-09-23/STServo_Python.zip) · [Test offline](sprawdz_ping_offline.py)

Z katalogu głównego repozytorium uruchomić test z lokalnym archiwum o SHA-256 `f39b7a07324b68571071ce8b36a8e1ded4da5215b77b883ea601dc8e7a21172b`. Port i odpowiedzi serwa są symulowane w pamięci.

```sh
python -B hardware/glowa-od-nowa/sprawdz_ping_offline.py hardware/reference/power-platform-2026-09-23/STServo_Python.zip
```

Przy późniejszej próbie fizycznej osoba A identyfikuje etykietę wiązki i podpiera człon. Do magistrali przyłącza tylko ten jeden ST przy odłączonym zasilaniu. Osoba B zapisuje etykietę, **adres, który odpowiedział**, i numer modelu. Fabryczne 1 i 1 Mbit/s są wartościami wyjściowymi; port należy rozpoznać na danym Pi. Brak odpowiedzi pozostawia ID nieustalone. Ping nie ustawia ID, momentu ani pozycji. Stan momentu po włączeniu samego serwa i bezruch mechanizmu wymagają sprawdzenia na egzemplarzu.

## Przed postawieniem na łapach

**Punkt odniesienia dla złożenia `3d4173b1`.** W nominalnej pozie na poziomym stole rzut szacowanego środka masy leży wewnątrz czterech punktów podparcia. Obciążenie najbardziej dociążonej nogi pozostaje do zmierzenia. Głowa i ogon są w położeniu neutralnym. Dla obecnego ogona masa poruszana w tym samym założeniu pełnego PETG wzrosła o 8,68 g wraz z ruchomymi śrubami i podkładkami. Przed postawieniem na łapach zważyć obecne złożenie i sprawdzić rozkład nacisku według poniższej procedury.

| Wielkość | Wynik i podstawa |
|---|---|
| Masa druków | 61 STL zgodnych z SHA w spisie po czterech poprawkach grudniowych, 81 sztuk z nogami i ogonem członowym. Pełny PETG przy 1,27 g/cm³ daje 2,204 kg. Scenariusz dolny 1,464 kg przy 90% pełnej masy maski, potylicy, tylnej osłony, przedniej dolnej osłony i drzwi baterii oraz 55% pozostałych części. To założenia o masie wydruku, bez pomiaru egzemplarza. |
| Masa całego kota | **3,32–4,80 kg**. Zachowany budżet wyposażenia 1,853–2,593 kg obejmuje 12 ST po robocze 69 g, 3 MG po 13,8 g, jeden pakiet GEA223S30X6GT 174 g, bazę i metal 180–400 g, płytki z chłodzeniem i audio 180–350 g oraz ochronę i wiązki 450–800 g. |
| Punkty styku w CAD | X rośnie ku ogonowi. Przednie łapy mają X = −130,49 mm, tylne +120,31 mm, obie pary Y = ±77,57 mm przy Z ≈ −168,32 mm. Prostokąt styku ma **250,80 × 155,13 mm**. Przebieg krawędzi czterech stóp i 12 tarcz serw zgadza się w próbkach z wcześniejszą geometrią WAVEGO. |
| Środek masy i margines | Dla wcześniejszego złożenia 3d4173b1 (4,06 kg) szacunek XYZ wynosi **(−1, +6, +83) mm**, ok. 251 mm nad stołem. Do linii przednich łap jest 129 mm, do tylnych 122 mm, do bliższej bocznej **72 mm**. |

Masy STL przypisano do środków brył w pozycji montażowej. Bateria ma środek geometryczny (+41, +38, +63) mm. Dla ST przyjęto położenia 12 silników wewnętrznych, dla MG środki modeli. Środki grup baza/metal, elektronika i wiązka oszacowano odpowiednio z ramy, położeń modułów i punktów rozdziału na (+21, 0, +19), (+21, +30, +141) i (+35, +19, +119) mm. Przesunięcie środka każdej z tych trzech grup o ±60/35/40 mm w X/Y/Z, wraz ze zmianami mas w podanych zakresach, daje X od −29 do +32 mm, Y od −6 do +22 mm i najmniejszy margines ok. 56 mm. To próba wrażliwości na rozmieszczenie wyposażenia. [Aktualny spis STL](DRUK-PRZYMIARKA.csv) · [Złożenie](../print-package-2026-11-25/s0-keyless/naroza-zadu/Zad-zwezony.FCStd) · [Budżet części kupnych](../print-package-2026-11-25/reference19I/source-README.md)

**Granica obciążenia.** Ramiona pionowego nacisku względem kolejnych osi każdej nogi wynoszą 6,16 / 2,58 / **7,51 cm**. Dla odczytu jednej wagi `R` w kg składowa momentu od podłoża na trzeciej osi wynosi `7,51 × R` kgf·cm. W scenariuszu 4,06 kg para po stronie +Y przenosi 2,19 kg. Na mocniej obciążoną z tych dwóch łap przypada co najmniej 1,09 kg, czyli ok. 8,2 kgf·cm od podłoża na trzeciej osi. Cztery naciski nie wynikają jednoznacznie z położenia środka masy. Producent podaje dla ST3215 SKU 22414 **10 kgf·cm znamionowo przy 12 V**, a 30 kgf·cm przy zatrzymanym wale. **1,33 kg na jednej łapie** wyczerpuje 10 kgf·cm od samej pionowej reakcji. Rzeczywisty moment obejmuje także ciężar członów i siły poziome. Na pakiecie 3S napięcie znamionowe wynosi 11,1 V i spada pod obciążeniem. Próg 1,33 kg służy do zatrzymania próby, a niższy odczyt sam nie potwierdza zapasu przy danym napięciu ani temperaturze. [Geometria osi i stóp](../cad/studies/whole-cat-packaging/cp2/open-prototype/feline-enclosure/day16-whole-power-entry-and-full-CSI/rough-mass-readonly/rough-mass-and-leg-levers.json) · [Dane producenta ST3215](https://docs.waveshare.com/ST3215_Servo)

1. Zważyć zamknięty egzemplarz z osadzoną, odłączoną baterią i pełną wiązką. Przygotować cztery wytarowane wagi na jednym poziomie i podporę przechwytującą tułów.
2. Dopiero po przyszłym odbiorze sterownika fizycznego i próbie napędów nóg na podporze stopniowo przenosić ciężar na łapy w nominalnym rozstawie. Zapisać cztery naciski z położeniami łap oraz napięcie magistrali przy serwie pod obciążeniem. Jeśli łapa traci kontakt, nacisk dochodzi do 1,33 kg, oś ustępuje lub się grzeje, ponownie podeprzeć tułów. Pełne obciążenie łap potwierdza suma wskazań zgodna z osobno zważoną masą w granicach dokładności wag.
3. Dla pełnego podparcia obliczyć X i Y środka jako średnie współrzędnych łap ważone ich naciskami. Zapisać najmniejszą odległość do krawędzi między sąsiednimi punktami styku. Pomiar kwalifikuje wyłącznie badaną pozycję statyczną.

### Kalkulator pomiarów

Przykłady z katalogu głównego projektu. Pierwszy odtwarza siedem pełnych wydruków z grudniową potylicą, drugi używa fikcyjnych odczytów. Wstaw pomiary egzemplarza.

```sh
python -B hardware/glowa-od-nowa/naciski.py head 436.6616 59.3864 66.1084
python -B hardware/glowa-od-nowa/naciski.py body --FL 1100 --FR 900 --RL 1000 --RR 1000 --total-g 4000 --tolerance-g 10
```

**Głowa.** Zważ kompletną część pochylaną w gramach. Wyznacz środek masy odłączonego zespołu, np. z przecięcia pionów przy zawieszeniu za dwa różne punkty w rzucie bocznym. Podaj jego odległości od osi HP w neutralnej pozie w mm, najpierw ku nosowi, potem w górę. Przeciwnym kierunkom nadaj znak ujemny. Program podaje sam moment ciężaru dla −10°, 0° i +10°. Dla pełnych druków z grudniową potylicą to 3,055 / 2,593 / 2,053 kgf·cm przed doliczeniem osprzętu. Wartość 3,5 kgf·cm przy 6 V dotyczy zatrzymania MG92B. **Nie utrzymuj głowy serwem na granicy zatrzymania.** Sprawdź najpierw jej rzeczywistą masę i ramię. [Napęd HP](iteracje/24-montaz-szyi/README.md#masa-i-odbiór-napędu)

**Tułów.** Podaj naciski czterech łap w gramach, osobno zważoną masę całkowitą i dopuszczalną różnicę sumy wynikającą z dokładności wag. Przy pomiarze ustaw wagi na jednym poziomie. Odczyty muszą być jednoczesne, bez dodatkowego podparcia. Dla innego rozstawu dodaj `--xy` oraz cztery pary X Y w mm w kolejności FL FR RR RL. X rośnie ku ogonowi, Y ku lewej stronie. Przy zmienionym rozstawie program pomija momenty kolan. Margines opisuje jedynie badaną pozycję.

| Zapis z egzemplarza | Wynik |
|---|---|
| Izolacja LINE/E1, F0, ciągłość i działanie S0/S1 | nie sprawdzono |
| MAIN na wtyku Pi / polaryzacja | nie zmierzono |
| S1 OFF → ON → OFF: 12 × ST V/G, 3 × JR V+/GND, AUX i PWM5 na E1 | nie zmierzono |
| Start/restart Pi i powrót S1 w spoczynku: 3,3 V PCA, /OE HIGH, brak ruchowych ramek ST i impulsów JR | nie sprawdzono |
| Powrót S1 podczas zadania MG: kanał, zmierzony okres i szerokość powracającego PWM, stan pozostałych JR | nie zmierzono |
| Powrót S1 przy jednym odciążonym ST: zachowanie po włączeniu i po kolejnej komendzie | nie sprawdzono |
| Masa z baterią / cztery naciski (położenia łap) / margines XY / napięcie ST pod obciążeniem | nie zmierzono |
