# WAVEGO-kot z głową Kopuła — start przymiarki we dwoje

**Do wyboru plików służy [DRUK-PRZYMIARKA.csv](glowa-od-nowa/DRUK-PRZYMIARKA.csv): 61 STL, 81 sztuk.** Pierwsza kolumna podaje ścieżkę względem katalogu `hardware/glowa-od-nowa`. Kolejne określają liczbę sztuk, gabaryt z rezerwą na stole 256 × 256 × 256 mm, orientację i warunek przymiarki. ZIP z 25.11, jego `PRINT.csv` i kupon kluczykowego FIT_S0 dotyczą wcześniejszego zestawu. W instrukcjach podzespołów korzystaj z opisów montażu; pliki do druku dobieraj z tego jednego CSV.

**Pierwsze uruchomienie na Pi 4B.** Zacznij od pomiaru szyn i sygnałów z odpiętymi serwami. Następnie sprawdź po jednej odciążonej osi. Przy aktywnym zadaniu powrót S1 na ON dopuszcza natychmiastowy ruch. ID nóg, zera i zakresy osi oraz zachowanie po przywróceniu zasilania wymagają pomiaru na egzemplarzu. [Karta pierwszego włączenia](glowa-od-nowa/PIERWSZE-WLACZENIE.md)

| Podzespół | Pliki z aktualnego spisu |
|---|---|
| Głowa Kopuła i szyja | Siedem STL z [iteracji 24](glowa-od-nowa/iteracje/24-montaz-szyi/STL/), w tym tuleja `Oslona_Yaw`, oraz [grudniowa potylica](przymiarka-grudzien/Potylica.stl). Dziewiątą częścią jest [stały kołnierz z poprawionym przejściem w kark](print-package-2026-11-25/s0-keyless/naroza-zadu/STL/Kolnierz_staly.stl). |
| Tył i S0 Carling | [Podstawa i Taca z grudnia](przymiarka-grudzien/README.md) oraz [Oslona-zadu](print-package-2026-11-25/s0-keyless/naroza-zadu/STL/Oslona-zadu.stl). Podstawa zawiera mocowanie Carlinga. [Złożenie całego kota](przymiarka-grudzien/Mruczek-grudzien.FCStd) służy do podglądu położeń. |
| Ogon i bateria | [Trzy człony, dwa cięgła i pokrywa łożyska](print-package-2026-11-25/s0-keyless/ogon-czlonowy/START_HERE.md) i [Mostek-baterii.stl](print-package-2026-11-25/s0-keyless/wymiana-baterii/STL/Mostek-baterii.stl). Drzwi i uchwyty RR mają osobne wiersze CSV. |

**Sprawdzenie plików przed wyborem partii.** Z katalogu głównego repozytorium wykonaj poniższą komendę. Czyta CSV i bajty modeli z jednego commitu, sprawdza długość binarnych STL i SHA-256. Działa również w częściowym checkoutcie z lokalnymi obiektami Git. Do otwarcia konkretnego STL potrzebny jest plik pod ścieżką z CSV.

```sh
python -B hardware/glowa-od-nowa/sprawdz_druk.py
```

Aby otrzymać wyłącznie bieżące STL w jednym katalogu, spis z ilościami, inwentaryzację i kartę połączeń, wykonaj `python -B hardware/glowa-od-nowa/pakuj_druk.py Mruczek.zip`. Wskaż nową nazwę pliku. Złożenie FreeCAD pobierz osobno przez Git LFS. Do ustawiania ogona w kopii roboczej położonej obok [odbior.json](print-package-2026-11-25/s0-keyless/ogon-czlonowy/odbior.json) użyj [makra TY](print-package-2026-11-25/s0-keyless/ogon-czlonowy/Polozenie-TY.FCMacro). Pozycje neutralne 33 elementów są zgodne.

### Inwentaryzacja z 10 grudnia — Pi 4B

[Spis na jednego kota](INWENTARYZACJA.csv) obejmuje 57 pozycji bazowych i 7 dodatkowych modułów. Kolumna „Pozycja” zachowuje identyfikator źródłowy, także dla zastąpionego oczka M10. Do montażu służy kolumna „Wariant montażowy”. Osobno poniżej wymieniono śruby, osłony i opaski. Ilości dotyczą projektu. Stan rzeczywistych zakupów pozostaje do wpisania po przeliczeniu części.

| Zakres z wrześniowego planu | Wersja złożenia z ogonem członowym |
|---|---|
| Oczy i widzenie w ciemności | Kamera NoIR Wide i ToF. W planie jeden doświetlacz IR 850 nm miał być w oku, drugi w zapasie. W aktualnej obsadzie i mapie połączeń brak doświetlacza. Przy całkowitej ciemności kamera wymaga światła z otoczenia lub zewnętrznego IR. |
| Sterowanie i zasilanie | PCA Adafruit 815, MAIN Pololu 4853, AUX Pololu 4092 dla serw 6 V. Wzmacniacz korzysta z MAIN. Rozdział WAGO, wejście XT60H, Carling i oprawy MTA zastępują odpowiednie pozycje starej listy. Mapa nie przewiduje czterech par XT30U przy nogach. |
| Poza korpusem | Ładowarka B6AC jest wyposażeniem zewnętrznym. Pi 5 z AI HAT+ należy do późniejszego etapu. Ilość PETG zależy od ustawień druku. Przed zakupem sprawdź zużycie dla 81 sztuk z podporami. |

**Kontrola po wymianie czterech druków.** Sprawdzono CRC złożenia, skróty i współrzędne wierzchołków 61 STL. Maksima z rezerwą według spisu wynoszą X 222,54 mm, Y 236,31 mm, Z 198,24 mm dla różnych części. Każda mieści się w 256 mm na każdej osi według zadeklarowanej orientacji. [Mapa](print-package-2026-11-25/source/POLACZENIA.csv) ma 160 unikalnych ID z dwoma opisanymi końcami (134 bazowe i 26 dodatkowych). USB i CSI liczą się jako całe interfejsy. [Materiały](print-package-2026-11-25/source/MATERIALY.csv) wymagają pomiaru długości, cięć i luzu po ułożeniu wiązek.

**Cztery poprawki w grudniowym złożeniu.** [Wymiary, kolejność i próby](przymiarka-grudzien/README.md). Kolumna środkowa dotyczy poprzedniej rewizji, po prawej podano wynik dla nowych plików. Luzy nominalne nie uwzględniają tolerancji wykonania.

| Para | Poprzednie przecięcie [mm³] | Po zmianie |
|---|---:|---|
| Przedni pokład i TTP223 | 649,39 | Okno z mostkiem. Do pokładu 0,32 mm, do kołnierza 0,247 mm. Przymierz z wtykiem. |
| Podstawa i W044 RL | 46,35 | Złączka o 4,8 mm wyżej. Oparcie od dołu, po 0,15 mm po bokach. Potrzebna jedna opaska o języku do 2,5 × 1 mm. Załóż ją przed W045. |
| Potylica i napęd YAW | 2,26 | Wybranie wewnętrznego brzegu. W zakresie ±20° skrętu i ±10° pochylenia co najmniej 3,23 mm do korpusu i 2,79 mm do ruchomego osprzętu. |
| Taca i piny BUS | 0,27 | Trzy poprawione piny mają ≥0,787 mm. Sąsiedni pin ma tylko **0,179 mm**. Sprawdź rzeczywiste luty i przyleganie PCB. |

W statycznym sprawdzeniu 77 modeli wyposażenia i zespołów względem 11 siatek CAD wykryto też śladowe nakładanie przy przednim nośniku i `Motor_ATO4A_1_0` (0,0016 mm³) oraz na jarzmie ToF (poniżej 0,0001 mm³). Sprawdzić przyleganie na wydrukach. Dla obręczy kamery i ToF zastosowano zapisane przesunięcie X −11,5 mm. Kontrola przecięć powierzchni nie rozstrzyga luzu kabli, tolerancji wykonania ani pełnej trajektorii.

### Przed dużą podstawą i osłonami

**Kontrola części niedrukowanych na jednego kota.** Porównaj poniższą obsadę z częściami na stole. Pierwotny plan pozostawiał wybór S0 do wyceny, a późniejszy BOM wymienia jeszcze HELLA. Ilości poniżej dotyczą montażu, stan zapasów wymaga sprawdzenia. [Plan zakupowy, s. 2](../docs/plan-zakupowy.pdf#page=2) · [Bazowy BOM, kolumny `installed` i `part`](print-package-2026-11-25/source/selected-components.csv)

| Miejsce | Co przygotować i co zastępuje |
|---|---|
| S0 — wyłącznik i panel | **1 × Carling BA1-A0-03-650-511-C** zastępuje HELLA 6EK002843-002. Do panelu **2 śruby #6-32 UNC × 3/8″ i 2 podkładki grubości 0,52 mm**. Dawny komplet M6 mocowania HELLA odpada. [Mocowanie, krok 3](print-package-2026-11-25/s0-keyless/mounted-e1/START_HERE.md) |
| S0 — LINE i LOAD | Na przewody 4 mm² **2 oczka TE 8-35109-0** zamiast dwóch TE 130207/M10. Do zacisków 2 śruby #10-32 i 2 osłony zakrywające całe oczka wraz z łbami. Zamiana dotyczy tylko S0. S1 nadal wymaga czterech oczek TE 130171. [Dobór S0 i zacisków](print-package-2026-11-25/s0-keyless/ZASILANIE.md) |
| Bateria i F0 | 1 pakiet GEA223S30X6GT z fabrycznymi wtykami, 2 paski 4982. Z pary AMASS po stronie robota montuje się tylko XT60H-M z osłoną. 1 oprawa FHAC0002ZXJ z wkładką 0287030.PXCN 30 A i 1 WAGO 221-412 za F0. Nowy mostek wykorzystuje 2 śruby M3×12 z 2 nakrętkami M3, uchwyt WAGO ma osobną śrubę M3×12 z nakrętką. Przy F0 przewidziano 3 opaski, przy XT60 i WAGO po 2. [Mocowanie wejścia](print-package-2026-11-25/WEJSCIE_BATERII.md#mocowanie-tej-części-zestawu) · [Wymiana mostka i obsługa pakietu](print-package-2026-11-25/s0-keyless/wymiana-baterii/START_HERE.md) |
| Zwężony tył | Pozostają ogonowy MG92B z przewodem 250 mm, przedłużacz JR 586761 (300 mm), orczyk, sworzeń i łożyskowanie. Do sześciu czopów ogona przygotuj po jednej śrubie M2×8 i podkładce 2,2 × 7 × 0,5 mm. Cztery zatrzaski pokrywy są uformowane w wydruku. [Osadzenie zespołu ogona](print-package-2026-11-25/s0-keyless/zad-i-ogon/START_HERE.md#montaż-bez-zasilania) · [Zamknięcie pokrywy](print-package-2026-11-25/s0-keyless/naroza-zadu/START_HERE.md#kolejność-przymiarki) |
| Szyja Kopuła I24 | **Dochodzą 3 opaski.** Jedna trzyma parę wtyków HP w tulei (język 3,6 × 1,2 mm), dwie mocują tuleję do ramion siodła (język 3,2 × 1,06 mm). Gniazdo HP jest częścią tulei. Pozostają oba serwa szyi i ich fabryczne złącza. Porównaj też pełne główki opasek z obwiedniami w krokach 2–3. [Montaż I24](glowa-od-nowa/iteracje/24-montaz-szyi/README.md#kolejność-pierwszej-przymiarki-bez-zasilania) |

**Przymiarka rzeczywistych części**

- **Bateria i oprawy.** Zmierz dostarczony pakiet, pełny XT60 i mały wtyk, długość każdej osłoniętej żyły od wyjścia pakietu oraz sztywny odcinek przy wyjściu. Przyłóż pełny F0. Każdą z czterech MTA0100335 przymierz do jej małego uchwytu FL/FR/RL/RR z CSV. Sprawdź obie długości fabryczne, średnice izolacji i miejsce pokrywy po otwarciu. [Próba baterii i obu złączy](print-package-2026-11-25/s0-keyless/wymiana-baterii/START_HERE.md) · [Przymiarka opraw i przewodów](print-package-2026-11-25/ELECTRICAL_ASSEMBLY.md)
- **Carling.** Na egzemplarzu porównaj rozstaw i długość obu śrub panelowych 6-32, oparcie korpusu oraz wysokość obu oczek TE ze śrubami i osłonami LINE/LOAD. Sprawdź skok dźwigni i wyjścia przewodów względem E1 i MTA RR. Długości W076 i W066 do cięcia ustal po ułożeniu całości. [Zaciski i mocowanie](print-package-2026-11-25/s0-keyless/ZASILANIE.md)
- **Głowa.** Przed dużymi drukami porównaj rzeczywiste złącze HP i pełną główkę opaski z gniazdem I24. Przymierz oba końce CSI oraz osobno przewód MG i przedłużenie JR. Końcowy zapas wiązek sprawdza się na skręcie ±20° i pochyleniu ±10°. [Kolejność i wymiary I24](glowa-od-nowa/iteracje/24-montaz-szyi/README.md)

### Przewody i wkładki na jednego kota

Wydrukuj lub skopiuj [mapę montażową](MONTAZ-POLACZENIA.csv). Ostatnia kolumna służy do zapisania wyniku ciągłości, długości i zapasu na egzemplarzu. Mapa zachowuje 134 identyfikatory bazy i 26 rozszerzeń z [danych źródłowych](print-package-2026-11-25/source/POLACZENIA.csv). Dwa dodatkowe wiersze przypominają o USB adaptera nóg i balanserze pakietu. Dla S0 obowiązuje Carling, W076/custom na LINE i W066 na LOAD. Po wyłączeniu S0 strona LINE oraz monitor P309 pozostają pod napięciem z podłączonego pakietu.

| Oznaczenie | Szt. | Wkładka | Oprawa |
|---|---:|---|---|
| F0 | 1 | 30 A 0287030.PXCN | FHAC0002ZXJ |
| F_FL, F_FR, F_RL, F_RR | 4 | 10 A MINIVAL AMFM-10A | MTA0100335 |
| F_FL1…3, F_FR1…3, F_RL1…3, F_RR1…3 | 12 | 4 A 0287004.PXCN | MTA0300330 |
| F_PI | 1 | 3 A 0287003.PXCN | FHAC0001ZXJ |
| F_AUX | 1 | 4 A 0287004.PXCN | FHAC0001ZXJ |
| F_HY, F_HP, F_TY | 3 | 1 A 0287001.PXCN | FHAC0001ZXJ |
| F_PWM | 1 | 100 mA 0242.100UAT1 | osiowy w izolacji, z odciążeniem |

Polecenie `python -B hardware/sprawdz_polaczenia.py` sprawdza ciągłość na papierze. Obejmuje dane i powroty serw, wejścia przetwornic, rozdział 6 V oraz 192 kombinacje S0, obu torów S1 i braku pojedynczej wkładki. Uwzględnia też przerwę jednego toru S1. Nie symuluje elektroniki, obciążenia ani stanów przejściowych.

**Krótkie końce.** Odległości MTA w mapie to dolne granice między prostopadłościanami modeli 32 × 18 × 18 mm i złączek. Pomijają położenie otworów, zakręty, zapas i wsunięcie w zacisk. Przy innej obudowie trzeba je zmierzyć od nowa. Dla XA02 nawet odległość od obwiedni F_AUX do płytki AUX wynosi 130,09 mm. Zachowaj zaplanowany odcinek HELU. [Podział dziesięciu końców FHAC](cad/studies/whole-cat-packaging/cp2/open-prototype/feline-enclosure/day17-night-body-connected-layout/all25chambers-and10factory-end-contracts.json) określa materiały i łączenia. Dawne trasy są historyczne.

**Przed cięciem** ułóż całe przewody z obiema końcówkami. Jeden wiersz może opisywać żyłę, fragment połączenia lub cały kabel. Oznaczenia H to fizyczne numery pinów Pi. Przygotuj pięć par końcówek Pololu 1871 zgodnie z kolumną „Wspólny przewód lub grupa”. Obie trasy z zapasem i stratą na podział muszą zmieścić się w jednej sztuce 600 mm. Sprawdź każdy z czterech przewodów PWM osobno i oba odcinki każdej pary MG–JR po przeciwnych stronach mocowania wtyczki.

- Rozgałęź 3,3 V z H1 i masę z H6 w punktach LOCAL. Dla ToF korzystaj ze wspólnej magistrali PCA przy JP3.3 i JP3.4. EXT013 i EXT014 opisują połączenie logiczne z H3 i H5. Nie wkładaj dwóch wtyczek na ten sam pin Pi.
- Na MAIN przymierz osobną parę wzmacniacza EXT018/019 razem z W079/080 i powrotem W060. Sprawdź miejsce na izolację i odciążenie. Głośnik łączy się wyłącznie z dwoma wyjściami BTL wzmacniacza.
- USB mikrofonu i USB adaptera nóg zajmują osobne porty. Przy czujniku dotyku Grove używa pinów 1, 3 i 4. Pin 2 pozostaje wolny.

### Kolejność na stole

Przed sprzęgnięciem orczyków podeprzyj głowę i ogon. Zaznacz bez zasilania mechaniczne zero każdego podpartego członu według [kolejności ustawiania HY, HP i TY](glowa-od-nowa/PIERWSZE-WLACZENIE.md#neutral-orczyków-mg92b-przed-sprzęgnięciem-głowy-i-ogona).

1. **Otwarta baza.** Odłącz baterię, złącze balansu i USB. A składa bazę WAVEGO, nogi i otwarte nośniki. B oznacza wiązki, sprawdza dostęp do śrub, pełnych wtyków i wkładek przed przykryciem pokładami. [Mapa połączeń](MONTAZ-POLACZENIA.csv)
2. **Ogon, Carling i wyposażenie.** Osadź napęd ogona i przymierz orczyk, sworzeń oraz łożyskowanie przy podpartej nasadzie. Przykręć osłonięty S0 na obu podporach przed tacą, zamontuj PCA–E1 i ułóż W076/W066. Sprawdź boczną obsługę baterii na odłączonym komplecie lub obciążniku z oboma końcami. Do wyjęcia baterii trzeba uwolnić pokłady, oba złącza RR w drzwiach, paski i zdejmowany mostek. [Montaż S0 w aktualnym układzie tacy](print-package-2026-11-25/s0-keyless/zamkniecie-tylu/START_HERE.md) · [Kolejność obsługi baterii](print-package-2026-11-25/s0-keyless/wymiana-baterii/START_HERE.md)
3. **Taca przed głową.** Osadź nasadę, długie cięgło i środkowy człon. Przy otwartym przodzie i zdjętym przednim pokładzie podeprzyj nasadę przy TY −15°. A wprowadza wyposażoną tacę po nowym górnym odcinku toru, ostatnie 20 mm pionowo. B prowadzi wiązki i osadza ogonowy JR. Przy tym samym TY opuść tylną osłonę na cztery zatrzaski. Końcówkę i krótkie cięgło załóż od zewnątrz w neutralu. [Kolejność, kierunki i tor tacy](print-package-2026-11-25/s0-keyless/ogon-czlonowy/START_HERE.md#montaż-bez-zasilania)
4. **Przód i głowa.** Osadź przedni pokład i wyposażenie. Na otwartej tulei zabezpiecz złącze HP, opuść tuleję na siodło, ułóż przewody i nasuń stały kołnierz. Następnie osadź część pochylaną z optyką i domknij Kopułę. A prowadzi ruch ręką, B obserwuje CSI, JR i ToF przy krawędziach. Do ponownego wyjęcia tacy najpierw otwórz przód w odwrotnej kolejności I24 i zdejmij przedni pokład. [Montaż szyi i głowy](glowa-od-nowa/iteracje/24-montaz-szyi/README.md)
5. **Odbiór egzemplarza.** Zapisz miejsca tarcia, działanie zatrzasków i zapas przewodów. Przed pomiarami szyn i próbami Pi odepnij wszystkie serwa i przejdź do [karty dwóch osób](glowa-od-nowa/PIERWSZE-WLACZENIE.md).

## Wcześniejsze opracowania mechaniczne

[Status mechaniki v35](skorupa/STATUS.md) · [Opis symulacji](simulation/README.md)

Przyjęty kierunek dalszego porządkowania repo opisuje
[plan modułowych masterów CAD](MODULAR_DESIGN.md): osobne edytowalne podzespoły,
wspólne interfejsy montażowe, złożenie korzystające z odnośników oraz
kontrolowane wydania. **Wdrożono [pierwszy pilot AUX](cad/README.md): 18 elementów
na odnośnikach; pozostałe 302 części pozostają snapshotami.** To nie migracja
całego robota ani naprawa otwartych problemów mechaniki.

[Skille projektu](../.agents/skills/), [PETG](manufacturing/PETG.md),
[elektronika](electronics/README.md), [częściowy BOM](bom/README.md) i
[kontrola wydań](releases/README.md) ujednolicają dalszą pracę Codexa i Claude'a.

Obecne katalogi pozostają na miejscu:

- `skorupa/` — historyczne checkpointy, mastery podzespołów, złożenia i audyty;
- `reference/` — dokumentacja i modele części handlowych;
- `simulation/` — modele pochodne CAD, bilanse i wyniki prób;
- `wavego/` — materiały bazowego robota.

Wszystkie projektowane części drukowane mają być z PETG, dla pola roboczego
256 × 256 × 256 mm. To nie zastępuje doboru orientacji druku, prób pasowania,
oceny wytrzymałości ani weryfikacji konkretnego profilu materiału.
