# WAVEGO-kot z głową Kopuła — start przymiarki we dwoje

**Do wyboru plików służy [DRUK-PRZYMIARKA.csv](glowa-od-nowa/DRUK-PRZYMIARKA.csv): 57 STL, 77 sztuk.** Pierwsza kolumna podaje ścieżkę względem katalogu `hardware/glowa-od-nowa`. Kolejne określają liczbę sztuk, gabaryt z rezerwą na stole 256 × 256 × 256 mm, orientację i warunek przymiarki. ZIP z 25.11, jego `PRINT.csv` i kupon kluczykowego FIT_S0 dotyczą wcześniejszego zestawu. W instrukcjach podzespołów korzystaj z opisów montażu; pliki do druku dobieraj z tego jednego CSV.

| Podzespół | Pliki z aktualnego spisu |
|---|---|
| Głowa Kopuła i szyja | Wszystkie dziewięć STL z [iteracji 24](glowa-od-nowa/iteracje/24-montaz-szyi/STL/). Siedem druków zachowuje Kopułę, a tuleja `Oslona_Yaw` i stały kołnierz pochodzą z naprawy montażu. |
| Tył i S0 Carling | Razem [Podstawa, Taca i Oslona-zadu](print-package-2026-11-25/s0-keyless/naroza-zadu/STL/). Podstawa zawiera mocowanie Carlinga. [Złożenie całego kota](print-package-2026-11-25/s0-keyless/naroza-zadu/Zad-zwezony.FCStd) służy do podglądu położeń. |
| Ogon i bateria | [Ogon.stl](print-package-2026-11-25/s0-keyless/zad-i-ogon/STL/Ogon.stl) i [Mostek-baterii.stl](print-package-2026-11-25/s0-keyless/wymiana-baterii/STL/Mostek-baterii.stl). Drzwi i uchwyty RR mają osobne wiersze CSV. |

**Sprawdzenie plików przed wyborem partii.** Z katalogu głównego repozytorium wykonaj poniższą komendę. Czyta CSV i bajty modeli z jednego commitu, sprawdza długość binarnych STL i SHA-256. Działa również w częściowym checkoutcie z lokalnymi obiektami Git. Do otwarcia konkretnego STL potrzebny jest plik pod ścieżką z CSV.

```sh
python -B hardware/glowa-od-nowa/sprawdz_druk.py
```

### Przed dużą podstawą i osłonami

- **Bateria i oprawy.** Zmierz dostarczony pakiet, pełny XT60 i mały wtyk, długość każdej osłoniętej żyły od wyjścia pakietu oraz sztywny odcinek przy wyjściu. Przyłóż pełny F0. Każdą z czterech MTA0100335 przymierz do jej małego uchwytu FL/FR/RL/RR z CSV. Sprawdź obie długości fabryczne, średnice izolacji i miejsce pokrywy po otwarciu. [Próba baterii i obu złączy](print-package-2026-11-25/s0-keyless/wymiana-baterii/START_HERE.md) · [Przymiarka opraw i przewodów](print-package-2026-11-25/ELECTRICAL_ASSEMBLY.md)
- **Carling.** Na egzemplarzu porównaj rozstaw i długość obu śrub panelowych 6-32, oparcie korpusu oraz wysokość obu oczek TE ze śrubami i osłonami LINE/LOAD. Sprawdź skok dźwigni i wyjścia przewodów względem E1 i MTA RR. Długości W076 i W066 do cięcia ustal po ułożeniu całości. [Zaciski i mocowanie](print-package-2026-11-25/s0-keyless/ZASILANIE.md)
- **Głowa.** Przed dużymi drukami porównaj rzeczywiste złącze HP i pełną główkę opaski z gniazdem I24. Przymierz oba końce CSI oraz osobno przewód MG i przedłużenie JR. Końcowy zapas wiązek sprawdza się na skręcie ±20° i pochyleniu ±10°. [Kolejność i wymiary I24](glowa-od-nowa/iteracje/24-montaz-szyi/README.md)

### Kolejność na stole

1. **Otwarta baza.** Odłącz baterię, złącze balansu i USB. A składa bazę WAVEGO, nogi i otwarte nośniki. B oznacza wiązki, sprawdza dostęp do śrub, pełnych wtyków i wkładek przed przykryciem pokładami. [Mapa połączeń](print-package-2026-11-25/source/POLACZENIA.csv)
2. **Ogon, Carling i wyposażenie.** Osadź napęd ogona z orczykiem, sworzniem i łożyskowaniem. Przykręć osłonięty S0 na obu podporach przed tacą, zamontuj PCA–E1 i ułóż W076/W066. Sprawdź boczną obsługę baterii na odłączonym komplecie lub obciążniku z oboma końcami. Do wyjęcia baterii trzeba uwolnić pokłady, oba złącza RR w drzwiach, paski i zdejmowany mostek. [Montaż S0 w aktualnym układzie tacy](print-package-2026-11-25/s0-keyless/zamkniecie-tylu/START_HERE.md) · [Kolejność obsługi baterii](print-package-2026-11-25/s0-keyless/wymiana-baterii/START_HERE.md)
3. **Taca przed głową.** Przy otwartym przodzie, zdjętym przednim pokładzie i wolnym miejscu na kołnierz I24 przytrzymaj ogon przy −15° wokół Y. A wprowadza wyposażoną tacę od góry i od ogona, ostatnie 20 mm pionowo na obie stopki. B prowadzi wiązki i osadza ogonowy JR. Przy tym samym ustawieniu ogona tylną osłonę opuszcza się pionowo na cztery zatrzaski. Sprawdź ich zwalnianie i oba krańce ruchu ±15°. [Przymiarka zwężonego tyłu](print-package-2026-11-25/s0-keyless/naroza-zadu/START_HERE.md) · [Tor montażu i demontażu](print-package-2026-11-25/s0-keyless/zad-i-ogon/START_HERE.md#montaż-bez-zasilania)
4. **Przód i głowa.** Osadź przedni pokład i wyposażenie. Na otwartej tulei zabezpiecz złącze HP, opuść tuleję na siodło, ułóż przewody i nasuń stały kołnierz. Następnie osadź część pochylaną z optyką i domknij Kopułę. A prowadzi ruch ręką, B obserwuje CSI, JR i ToF przy krawędziach. Do ponownego wyjęcia tacy najpierw otwórz przód w odwrotnej kolejności I24 i zdejmij przedni pokład. [Montaż szyi i głowy](glowa-od-nowa/iteracje/24-montaz-szyi/README.md)
5. **Odbiór egzemplarza.** Zapisz miejsca tarcia, działanie zatrzasków i zapas przewodów. Przed pierwszym włączeniem i obciążeniem łap przejdź do [karty dwóch osób](glowa-od-nowa/PIERWSZE-WLACZENIE.md).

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
