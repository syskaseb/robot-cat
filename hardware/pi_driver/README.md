# Napędy Mruczka na Raspberry Pi 4B

`drive.py` obsługuje 12 ST3215 przez USB–CH343P w trybie BUS B (TTL D/G, domyślnie 1 Mbit/s) i trzy MG92B przez I²C-1, PCA9685 i bufor U1. BCM17 na H11 steruje wspólnym wejściem **/OE bufora**. HIGH odłącza sygnały JR, LOW je przepuszcza. HY jest na CH0, HP na CH1, TY na CH2. Gniazdo OE samego PCA na JP3.5 pozostaje wolne. [Mapa elektryczna](../electronics/full-cat/connection-map-e4-r1/netlist.json) · [Karta pierwszego włączenia](../glowa-od-nowa/PIERWSZE-WLACZENIE.md)

**Przy zwykłym S1 OFF → ON podczas aktywnego zadania dopuszczamy natychmiastowy ruch bez oddzielnego uzbrojenia.** S1 odcina zasilanie napędów i strony B U1. Pi nadal zasila logikę PCA. Jeżeli BCM17 utrzyma LOW, po powrocie S1 do MG może trafić poprzedni PWM. Program nie zna stanu S1. Brak odpowiedzi ST może w tym czasie zakończyć sesję mostka.

**Po awarii lub awaryjnym przerwaniu próby** podeprzeć robota, odciąć S1/S0 zgodnie z kartą i zakończyć proces. Wznowienie po awarii zacząć z rozbrojonymi wyjściami pod kontrolą operatora. Awaria procesu, zawieszenie Pi i przerwanie łączności z serwem ograniczają możliwość programowego rozbrojenia.

## Środowisko i test bez urządzeń

Polecenia poniżej wykonuje się z katalogu głównego repozytorium. Testy i generatory wymagają tylko Python 3.10+ oraz śledzonego ZIP producenta. Test kontraktu ROS korzysta z kodu projektu, również przez lokalny Git w niepełnym drzewie roboczym.

```sh
python3 -B -m unittest discover -s hardware/pi_driver -p 'test_*.py' -v
python3 -B hardware/pi_driver/drive.py --help
```

Na Raspberry Pi OS 64-bit włączyć I²C na GPIO2/3. Przygotować systemowe pakiety `python3-serial`, `python3-smbus` i `python3-lgpio` z repozytorium obrazu oraz uprawnienia do portu szeregowego, `/dev/i2c-1` i `/dev/gpiochip0` Pi 4B. Rozpoznać port CH343 po fizycznym kablu i identyfikatorze USB. W miarę dostępności użyć trwałej ścieżki z `/dev/serial/by-id` albo `by-path`. Jedna instancja sterownika obejmuje zasoby blokadą procesu. Na czas prób wyłączyć inne programy obsługujące ten sam BUS, PCA lub BCM17.

```sh
sudo apt install python3-serial python3-smbus python3-lgpio
python3 -c 'import serial, smbus, lgpio'
python3 -B hardware/glowa-od-nowa/sprawdz_pi.py
D=hardware/pi_driver/drive.py
```

Sterownik ładuje `scservo_sdk.sms_sts` z [projektowego archiwum](../reference/power-platform-2026-09-23/STServo_Python.zip) po sprawdzeniu SHA-256 `f39b7a07324b68571071ce8b36a8e1ded4da5215b77b883ea601dc8e7a21172b`. Nie trzeba instalować drugiego SDK ani środowiska Windows z ZIP. Do `bridge` potrzebne są dodatkowo `rclpy` i `std_msgs` dla **tego samego interpretera na Pi**. Sprawdzenie po załadowaniu środowiska ROS to `python3 -c 'import serial, smbus, lgpio, rclpy; from std_msgs.msg import Float64MultiArray'`. Pakiety binarne Jazzy dla Ubuntu Noble mają odrębne wymagania systemowe. Na karcie Raspberry Pi OS bez zgodnego ROS dostępne są wszystkie komendy pojedynczej osi. Węzły gait i teleop mogą działać na drugim komputerze we wspólnej domenie DDS przeznaczonej dla sprzętu. [Instalacja ROS 2 Jazzy](https://docs.ros.org/en/jazzy/Installation.html)

## Pierwsza identyfikacja i kalibracja

Na stole podeprzeć człony. Zmiany połączeń i indeksu orczyka wykonywać po odłączeniu źródeł. Próbę pojedynczej osi zacząć z odłączonym obciążeniem i pozostałymi serwami. Zmienne powłoki w przykładach oznaczają wartości z danego egzemplarza.

1. **ST, odczyt.** Dołączyć jedną oznaczoną wiązkę. Podać rozpoznany port i jeden adres kandydujący. Odczytać model, tryb, stan momentu i enkoder. Komenda wysyła wyłącznie PING/READ. Stan momentu po podaniu zasilania zależy od serwa. Plan adresów to FL1–3 → 1–3, FR1–3 → 4–6, RL1–3 → 7–9 i RR1–3 → 10–12. W konfiguracji wpisać faktycznie przypisane i potwierdzone unikatowe ID. Dwa serwa o tym samym ID na wspólnym przewodzie mogą odpowiadać jednocześnie.
2. **Zmiana ID tylko w izolacji.** `assign-id` wymaga modelu potwierdzonego z oznaczeniem fizycznego ST3215 i z odczytem. Sprawdza zajętość nowego adresu, zwalnia moment, odblokowuje EEPROM, zmienia ID, sprawdza model i blokuje EEPROM. Po przerwanej operacji odczytać oba adresy w izolacji. Po ponownym podaniu zasilania potwierdzić nowy ID przez `identify`.
3. **Znak i punkty ST.** `jog-st` przyjmuje krok od bieżącego enkodera w zakresie ±32 ticków. Zadaje najpierw obecną pozycję, dopiero potem załącza moment, podaje cel i na końcu zwalnia moment. Użyć ustalonej małej prędkości i przyspieszenia w jednostkach rejestrów STS. Z podpartym i odsprzęgniętym członem ustalić znak. W dwóch mechanicznie zmierzonych pozycjach zapisać pary (kąt względem pozycji neutralnej WAVEGO, enkoder). Sprawdzić również pozycję pośrednią i ruch sąsiednich stawów. Mostek stosuje niezależne odwzorowania liniowe w jednym obrocie. Przejście przez 4095/0, istotna nieliniowość lub zależność od drugiego stawu wymagają osobnego odwzorowania przed użyciem danej nogi.

```sh
python3 "$D" identify --port "$PORT" --id "$ID"
python3 "$D" assign-id --port "$PORT" --id "$ID" --model "$MODEL" --new-id "$NEW_ID" --isolated --arm
python3 "$D" identify --port "$PORT" --id "$NEW_ID"
python3 "$D" jog-st --port "$PORT" --id "$NEW_ID" --model "$MODEL" --delta 4 --speed "$SPEED" --acc "$ACC" --hold 0.3 --arm
```

4. **MG, najpierw puste JR.** Ustalić indywidualny adres PCA ze zworek A0…A5 i częstotliwość dla konkretnego serwa. Przy wewnętrznym oscylatorze PCA okres wynosi `4096 × (prescale+1) / f_osc`. Dla nominalnych 25 MHz i prescale 121 wychodzi około 19 988 µs. Na pustym złączu użyć obliczonego okresu do pierwszego pomiaru, zmierzyć okres i szerokość oscyloskopem, potem wpisać zmierzony okres dla tego preskalera. `pulse-mg` najpierw blokuje U1 i ustawia FULL_OFF na wszystkich 16 kanałach. Po wpisaniu i odczycie parametrów jednego kanału przepuszcza sygnał na czas 0,05–2 s, po czym blokuje U1 i czyści kanały. Sprawdzić, że tylko wybrany JR dostaje impulsy. Sterownik wybiera najbliższy krok PCA mieszczący się w podanym przedziale po przeliczeniu zmierzonego okresu. Przy 20 ms krok wynosi ok. 4,88 µs. Dla pojedynczego impulsu potrzebny jest co najmniej jeden taki krok w przedziale, dla kalibracji osi co najmniej dwa różne ustawienia. Wypisana szerokość jest obliczona i wymaga potwierdzenia pomiarem. [PCA9685, rejestry MODE1, LEDn i PRE_SCALE](https://www.nxp.com/docs/en/data-sheet/PCA9685.pdf)
5. **MG, pomiar z serwem.** Pierwszy impuls na wolnym wale dobrać według danych konkretnego serwa. Przy odłączonych źródłach osadzić orczyk w mechanicznym zerze. Zmierzyć dwie bezpieczne pary (kąt ROS, impuls w µs), kierunek i pozycję pośrednią. Zrobić to oddzielnie dla HY, HP i TY. Dla TY w ROS dodatni kąt unosi ogon. W aktualnym CAD uniesieniu odpowiada ujemny obrót TY. Znak odwzorowania rozstrzyga ruch na egzemplarzu. MG nie przekazuje pozycji do Pi.

```sh
python3 "$D" pulse-mg --axis HY --address "$PCA_ADDR" --prescale "$PRESCALE" \
  --period-us "$PERIOD_US" --min-us "$LOW_US" --max-us "$HIGH_US" --pulse-us "$TEST_US" --hold 0.4 --arm
```

6. **Karta egzemplarza.** Najłatwiej skopiować [pomiary.csv](pomiary.csv) i wpisać pomiary w stopniach oraz maksymalną szybkość w stopniach na sekundę. Zostawić średniki i nagłówek. W kolumnach kątów działa też przecinek dziesiętny. Dla ST wpisać ticki oraz cztery końcowe pola, dla MG całe mikrosekundy i cztery puste pola. Używać nazw fizycznych łap, patrząc w kierunku nosa robota. FL to lewy przód. Osie 1, 2 i 3 to kolejno boczne wychylenie biodra, udo i kolano.

```sh
python3 hardware/pi_driver/bench.py moje-pomiary.csv mruczek-kalibracja.json \
  --address "$PCA_ADDR" --prescale "$PRESCALE" --period-us "$PERIOD_US"
```

Konwerter działa bez urządzeń i odmawia nadpisania pliku. Porównać wypisane wartości dla zera z niezależnym odczytem w neutralnym ustawieniu. OUTSIDE oznacza zero poza zakresem. Dla MG to oczekiwane mikrosekundy przed zaokrągleniem do kroków PCA. Przy rozbieżności sprawdzić kolejność końców, jednostki i indeks orczyka przed uruchomieniem.

Alternatywnie utworzyć pusty JSON poleceniem `template` i ręcznie wypełnić wszystkie 15 osi. Po konwersji CSV pominąć komendę `template`. `min_rad/max_rad` to mniejszy i większy zmierzony kąt roboczy z zapasem. `raw_at_min/raw_at_max` to odpowiadające im ticki ST lub całkowite mikrosekundy MG w tej samej kolejności, także malejącej. Z tych dwóch par wynikają znak, skala i zero. `start_rad` to podparta pozycja startowa, przy MG potwierdzana ręcznie przed każdym uzbrojeniem. ST rozpoczyna od odczytu enkodera. `max_rad_s` ogranicza szybkość zmian zadań, `speed/acc` dodatkowo ograniczają profil w ST. Wpisy `pca.address` w JSON są dziesiętne. Ograniczenia CAD dla HY/HP/TY wynoszą odpowiednio ±20°, ±10°, ±15°. Zakresy egzemplarza mogą być mniejsze.

```sh
(set -C; python3 "$D" template > mruczek-kalibracja.json)
python3 "$D" validate mruczek-kalibracja.json
python3 "$D" teleop-command mruczek-kalibracja.json
```

## Sprawdzenie postawy WAVEGO bez urządzeń

`python -B hardware/pi_driver/support.py --kg 4.06 --xy -1 6` liczy próbę zdjęcia każdej łapy z poziomego stołu przy nieruchomym tułowiu. Zastąp przykładową masę i rzut środka masy wynikami z [czterech wag](../glowa-od-nowa/PIERWSZE-WLACZENIE.md#kalkulator-pomiarów). Współrzędne CAD są w mm, X rośnie ku ogonowi, Y w lewo. Wynik dotyczy nominalnego rozstawu i jednego punktu na każdej stopie.

W przykładowym scenariuszu zdjęcie FL albo RL wyprowadza środek masy poza trójkąt podparcia o 2,95 lub 7,25 mm. Dla uniesionej FR albo RR maksymalna składowa momentu od podłoża na trzeciej osi wynosi odpowiednio 14,75 i 15,75 kgf·cm. To przekracza odniesienie znamionowe 10 kgf·cm przy 12 V. **Nie zaczynaj od unoszenia łap pod pełnym ciężarem w tej postawie.** Model pomija zmianę położenia masy członów, tarcie, przyspieszenie i pracę zasilania.

`wavego.py` mierzy kąty od neutralnej pozycji CAD w radianach wokół [osi orczyków](../cad/studies/whole-cat-packaging/cp2/open-prototype/feline-enclosure/day16-whole-power-entry-and-full-CSI/rough-mass-readonly/rough-mass-and-leg-levers.json). [Mapa W5](../electronics/full-cat/w5-leg-source-map-r1/interface.json) wiąże kolejno fizyczne FL, FR, RL, RR z historycznymi kodami RL, RR, FL, FR. Funkcja `Leg.offset` przyjmuje przesunięcia w mm ku nosowi, w lewo i w górę. Sprawdza zasięg geometryczny. Zera, znaki, zakresy, kolizje i prędkości trzeba sprawdzić osobno. Te obliczenia nie otwierają portów.

### Próba przeniesienia ciężaru offline

```sh
python -B hardware/pi_driver/step_check.py --kg 4.06 --xy -1 6 --shift 26 18 --lift 8 --seconds 1
```

Dla każdej łapy osobno program przesuwa tułów o 26 mm wzdłuż i 18 mm w poprzek od podnoszonej łapy, podnosi ją o 8 mm, opuszcza i cofa przesunięcie. Każda faza trwa sekundę. Sprawdza położenia i prędkości co najwyżej co 10 ms. Przy `--calibration plik.json` stosuje również podane zakresy i prędkości. Zera ST w tej karcie muszą odpowiadać neutralnej pozie CAD, a znaki kierunkom z `wavego.py`. Wyliczenie zakłada nieruchomy środek masy względem tułowia i płaskie podłoże. Momenty dotyczą chwili odciążenia jednej łapy na trzech podporach. Cztery naciski podczas przesuwania tułowia wymagają pomiaru.

Przykład celowo kończy się kodem 1. Minimalny margines rośnie do 21,7 mm, ale największa składowa momentu od podłoża to 13,65 kgf·cm. Można porównać inną postawę początkową, dodając `--height 25 --inward 24` (tułów wyżej o 25 mm, każda łapa bliżej osi o 24 mm). Wtedy wynik to 9,97 kgf·cm przy odchyleniu stawu do 35,1°. Praktycznie wyczerpuje to odniesienie dla 12 V. Program nie wyznacza przejścia między postawami ani nie sprawdza mechanicznych ograniczników, dostępności momentu na 3S lub ugięcia. Kod 0 oznacza tylko przejście zaimplementowanych testów. Obie próby pozostają obliczeniami, bez komend dla napędów.

## Zwykłe komendy stawów

Po kalibracji podeprzeć całego robota, ustawić MG zgodnie z `start_rad` i sprawdzić, że w wybranej domenie ROS są wyłącznie zamierzeni wydawcy. Odpalić sterownik ręcznie, w pierwszym terminalu na Pi. W trybie oczekiwania U1 jest HIGH, a zidentyfikowane ST mają wyłączony moment. Dopiero wpisanie `ARM` uruchamia subskrypcje. Aktywacja wymaga jednocześnie świeżych danych **wszystkich trzech grup**.

```sh
python3 hardware/pi_driver/drive.py bridge mruczek-kalibracja.json --port "$PORT" --arm
```

| Temat `std_msgs/msg/Float64MultiArray` | Kolejność radianów | Odbiorniki |
|---|---|---|
| `/leg_position_controller/commands` | fl, fr, rl, rr; w każdej nodze hip, thigh, calf | FL1…FL3, FR1…FR3, RL1…RL3, RR1…RR3 |
| `/head_position_controller/commands` | neck_pan_joint, head_tilt_joint | HY/CH0, HP/CH1 |
| `/tail_position_controller/commands` | tail_joint | TY/CH2 |

**Oddziel symulację od sprzętu.** Domyślny `gait_controller` modeluje nogi z dwoma ogniwami 110 mm i własnymi zerami. Mostek przekazuje kąty bez przeliczenia geometrii. Nie podłączaj domyślnego chodu Gazebo do napędów WAVEGO. Do prób na podporze użyj wydawcy zgodnego ze zmierzonymi zerami i zakresem wszystkich dwunastu osi. W drugim terminalu uruchomić **dokładnie polecenie wypisane przez `teleop-command`** dla tej samej karty egzemplarza. Generator ustawia `head_pan_range`, `head_tilt_range` i `tail_range` z odpowiednich par `min_rad/max_rad` oraz `tail_step = (TY.max_rad − TY.min_rad)/7`. Ustawia też `head_max_rate` na mniejszą z dopuszczonych prędkości HY i HP. Teleop zaczyna wszystkie trzy osie od zera, dlatego generator wymaga zera wewnątrz ich zakresów. Spacja przesuwa cel ogona o jeden z siedmiu kroków przez zmierzony zakres. Przypisania fizycznych wiązek używają strony robota; historyczne oznaczenia CAD różnią się na przodzie i tyle. [Sterowniki ROS i kolejność](../../src/robot_cat_description/config/controllers.yaml) · [Wydawca nóg](../../src/robot_cat_gait/robot_cat_gait/gait_controller.py) · [Wydawca głowy i ogona](../../src/robot_cat_teleop/robot_cat_teleop/keyboard_teleop.py) · [Fizyczne wiązki](../electronics/full-cat/w5-leg-source-map-r1/interface.json)

Pętla odbiera ostatnie wartości z kolejki o głębokości 1 i wysyła zadania do ok. 25 Hz. Każda aktualizacja nóg używa jednej ramki SYNC_WRITE. Ramka grupowa nie dostaje 12 potwierdzeń. Kolejno po jednym ST na cykl driver odczytuje moment i pozycję. Przerwa 350 ms w aktywnym strumieniu dowolnej grupy, błędna liczba kątów, wartość poza zakresem, zanik odpowiedzi, błąd ST lub zmiana ustawień zegara PCA kończą sesję. Po powrocie z operacji magistrali sterownik sprawdza aktualność poleceń przed kolejnym ruchem. Limit 350 ms dotyczy czasu od odebrania danych przez program. Zablokowanego wywołania systemowego program nie przerwie w tym terminie. Przy wyjściu proces próbuje najpierw zablokować U1 i wyczyścić PWM, a potem zwolnić każdy zidentyfikowany ST. Brak potwierdzenia wyłączenia oznacza, że napęd może nadal trzymać. Zwalnianie momentu wymaga podparcia robota. Kolejna próba wymaga ponownego jawnego uruchomienia.

Odbiór offline obejmuje ramki SDK z bajtami danych i sumami, kolejność wyjść i wejść, przeliczenie w obu kierunkach, przerwaną aktywację, powrót spóźnionych komend, utratę odpowiedzi i porządek zwalniania. Rzeczywiste adresy, przebiegi JR, mechaniczne zera, obciążona praca nóg, dopuszczalne tempo oraz obraz systemu i działanie DDS na Pi pozostają do sprawdzenia na egzemplarzu.
