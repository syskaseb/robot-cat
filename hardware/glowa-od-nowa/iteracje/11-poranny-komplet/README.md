# Głowa Oli I11 · poranny komplet

[Otwórz całego kota w FreeCAD](Glowa-Oli-I11.FCStd) · [Dziewięć części STL na stół](STL/) · [Ola i gotowe złożenie](Ola-i-I11.png) · [Zbliżenie pyszczka i siedem pomiarów](Poduszki-pomiary.png)

Maska ma dwie zaokrąglone poduszki i krótką brodę. Na obu skosach spód dalszej poduszki zawraca przed brodą. Na środku przy Z = 138 mm maska cofa się o 3,62 mm względem średniej obu przekrojów 7 mm od osi. W I9 było to 0,90 mm. Na dużym skosie ten punkt wypada przy (317,35; 185,49) px planszy. Wyżej, bezpośrednio pod wkładką, rozdział jest łagodniejszy niż na rysunku. [Przekroje i pomiary](pomiary.json) · [Oba skosy i przód w dwóch światłach](widoki/oba-swiatla.png)

## Obrys na dużym skosie

Wspólna rejestracja korzysta z obu oczu i nosa. W tabeli podano pierwszy z dwóch kolejnych jasnych pikseli pod poduszką przy progu 190/255. Niepewność kotew wynosi około 1 px planszy. Oba oświetlenia I11 dały ten sam odczyt.

| x na planszy, px | 302 | 305 | 308 | 310 | 312 | 314 | 316 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Ola | 182 | 186 | 189 | 190 | 190 | 189 | 192 |
| I9 | 184 | 188 | 190 | 192 | 193 | 194 | 195 |
| I11 | 185 | 189 | 190 | 190 | 190 | 190 | 191 |

Na ciągłym obrysie trójkątów I11 ostatnie trzy stacje od x = 312 dają **189,60 → 189,14 → 190,38 px**. Nawrót widać najlepiej na powiększeniu. Przy x = 302 i 305 obrys pozostaje o 3 px niżej od Oli. Pod bliższą poduszką przy x = 338, 342 i 346 szerokość pasa w neutralnym świetle wynosi **7,14 / 8,71 / 9,95 px**, w bocznym **7,04 / 8,61 / 8,75 px**, u Oli około **6,24 / 6,50 / 6,77 px**. Przy x = 342 pas neutralny jest szerszy niż w I9. To pomiary rzutu i cienia. Głębokość CAD pochodzi z przekrojów modelu.

W punkcie (379, 548) przód pokazuje materiał dolnego brzegu noska. Promień przechodzi przez 0,83 mm wkładki, potem przez 1,76 mm luzu wzdłuż tego promienia i trafia w maskę. W rzędzie 549 pierwszą powierzchnią jest już maska. Jasna kreska w tym miejscu pochodzi z oświetlenia brzegu. Najmniejszy przestrzenny luz osadzonego noska wynosi 0,140 mm. [Odczyt promieni](pomiary.json) · [Osadzenie i siatki](odbior.json)

## Model i wydruki

Wszystkie 5723 skontrolowane wierzchołki czoła I9 powyżej oczu mają w I11 odchyłkę 0,000 mm. W punkcie dawnej poprzecznej fałdy (380, 363) odczyt neutralnego światła wynosi RGB 69/71/72 wobec 52/53/54 w I10 i 69/70/72 w I9. Górna potylica i wykończenie obu uszu pochodzą z I10. W porównaniu z I10 osiem z dziewięciu siatek w ponownie otwartym dokumencie ma identyczne tablice wierzchołków i trójkątów. Dwa zmienione wpisy FCStd zawierają siatkę maski i przyporządkowanie wykończenia do jej trójkątów. [Zgodność plików](zgodnosc-plikow.json) · [Odczyt FreeCAD](odczyt.json)

- Dziewięć STL wyeksportowano z jednego ponownie otwartego FCStd. Każdy tworzy jedną zamkniętą siatkę o spójnej orientacji. Największy wydruk, potylica, ma na stole **237,76 × 180,46 × 80,09 mm**. Po dodaniu po 8 mm z każdej strony w XY i 8 mm w Z zajmuje **253,76 × 196,46 × 88,09 mm**. Wszystkie dziewięć mieści się z tą rezerwą w 256 mm. [Orientacje i wymiary](STL/orientacje.json)
- W zmienionej masce test wykazał **0 par samoprzecinających się trójkątów** w FCStd i STL. Pozostałe wskazania w kolejności FCStd/STL to **potylica 7/7, jarzmo 3/3, kołnierz stały 98/106**. Te trzy STL są bajtowo identyczne z wcześniejszymi wydaniami. W pozostałych pięciu częściach test zwrócił zero. Wskazane miejsca pozostają do sprawdzenia przed drukiem. [Współrzędne wskazań](odbior.json)
- W 2125 porównywalnych próbkach policzków najcieńsza zmierzona ścianka wyniosła **2,12 mm** wobec 2,19 mm w I9. Trzy milimetry za wejściem noska najmniejsze zmierzone podparcie w 36 kierunkach wynosi **1,86 mm**. Objętość wspólna maski z każdym polem optycznym wynosi **0 mm³**. [Ścianki i pola](odbior.json) · [Kompletne moduły i mocowania](moduly.json)

## Kolejność przymiarki bez zasilania

1. Rozłóż obie połówki głowy. Na otwartym jarzmie zamocuj kamerę i ToF ze śrubami, podłącz taśmę CSI i przewody ToF, następnie osadź obie oprawy wzdłuż ich osi.
2. Wsuń nosek od przodu w zdjętą maskę. Wprowadź rygiel od tyłu z przesunięciem bocznym 16 mm i przesuń do pozycji roboczej. Sprawdzony wsuw noska wynosi 62 mm. Sprawdzona droga wyjęcia rygla prowadzi 16 mm w bok i 92 mm do tyłu. Pasowanie wydruków i siła trzymania wymagają przymiarki. [Sprawdzone drogi](wsuw.json)
3. Przymierz maskę na jarzmie, ułóż pętlę przewodów i przyłóż potylicę. Sprawdź dostęp do nakrętek oraz swobodę pętli przed zamknięciem. Zmierz oddzielnie rzeczywiste długości EXT011–014 i wolną część taśmy CSI.
4. Pełne osadzenie na szyi pozostaje otwarte. Rama H19 i kołnierz blokują pionowe nasunięcie tulei na złożony mechanizm. W odziedziczonym modelu tuleja przecina H19 przy skręcie −10° o 212,33 mm³, a BR_FLANK_HP_PAIR przy +20° o 222,90 mm³. Neutralne przecięcie z adapterem F0 wynosi 0 mm³. Próbka luzu zakładki około 0,145 mm wymaga fizycznego sprawdzenia. Nieruchome końce przewodów kolidują z wyposażeniem, a przez część szczeliny widać mechanizm. [Przekroje, przewody i ograniczenia szyi I8](../08-gotowosc-montazu/README.md)

## Odtworzenie

[Wymiary przekrojów poduszek i brody](prowadnice.py) są podane w milimetrach we wspólnym układzie skośnym. [Definicja powłoki](poduszki.py) przenosi przekroje na maskę I9 i prowadzi podparcie po wewnętrznej stronie. Zmianę wymiarów stosuje się przez ponowne uruchomienie skryptu. Źródłowe FCStd I9 i I10 oraz plansza Oli są w tym samym checkoutcie. Wymagane są Python z NumPy, SciPy, trimesh, manifold3d, MeshLib, VTK i Pillow oraz interpreter FreeCAD 1.1 z VTK.

```powershell
python odtworz.py --praca C:/Temp/Ola-I11-praca --wynik C:/Temp/Ola-I11-wynik --freecad-python "C:/Program Files/FreeCAD 1.1/bin/python.exe"
```

SHA-256 końcowego FCStd `55dfd32eab22ff2dec38a9150b391bc12deb65e50d56ba44bcbaf04321932db5`. [Sumy plików pakietu](SHA256SUMS.txt)
