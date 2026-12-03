# Łuk · poduszki V1b i nasady uszu na czaszce P

[Otwórz całego kota w FreeCAD](Glowa-Oli-Luk.FCStd) · [Ola, P i końcowy zapis w skosie](widoki/uszy-i-wasy.png) · [Poduszki na wprost](widoki/poduszki-front.png) · [Tył nasad](widoki/kark.png) · [Cały robot](widoki/caly-kot.png)

## Co wróciło z V1b

Oba policzki pod wąsami, ich dolne łuki, styk nad brodą i po dwa rowki pochodzą z natywnej maski V1b. Przesunęliśmy ten fragment o 11,5 mm ku nosowi, dokładnie razem z układem odniesienia opraw i noska w P. Skroń zachowuje wydłużenie P między oprawami i tylnym mocowaniem. Po ponownym otwarciu FCStd sprawdziliśmy wszystkie **251 376 trójkątów** przed pierwotną płaszczyzną X = −237 mm. Największa różnica współrzędnej względem V1b po wyrównaniu wyniosła **0,000016 mm**. Zgadza się również przypisanie wykończenia każdej z tych ścian. Czubek brązowego nosa wyprzedza szczyt poduszki o **0,244 mm**, tyle samo co w V1b. W P ta odległość wynosiła 4,684 mm. W skosie dalsza poduszka ponownie wystaje mocniej. [Pomiar z dokumentu](pomiar.json) · [Oba światła i skosy](widoki/oba-swiatla.png)

## Dwie nasady

Przyśrodkowy rant ucha w P skręcał przy powrocie na kopułę. Jego prowadnica zmieniała kierunek w osi X w dolnych przekrojach. W skosie od kamery ślad w punkcie (230, 216) trafiał w ruchomą potylicę przy (−188,9, +36,6, 262,0) mm. Teraz przekroje obydwu ścian rantu i wnęki prowadzi jedna łagodna krzywa oparta na kopule. Czubki powyżej Z = 284,5 mm pokrywają się z P. U Oli koniec wewnętrznego łuku schodzi niżej i ma pełniejsze zaokrąglenie. [Skos od kamery](widoki/skos-kamera.png) · [Przeciwskos](widoki/skos-tof.png)

Drugi ślad, w punkcie (110, 344), trafiał w tę samą potylicę przy (−167,1, +72,8, 217,0) mm. Pod zewnętrzną nasadą starszy boczny płat wystawał poza zaokrąglone osadzenie karku. Przy Z = 215 mm i kącie 50° od osi podłużnej promień od punktu (−214, 0) w płaszczyźnie XY wynosił **96,97 mm zarówno w V1b, jak i w P**. Po połączeniu obu stoków jednym przekrojem o wspólnych stycznych wynosi **84,87 mm**. Przy X = −170 mm, Z = 222 mm boczny zasięg zmalał z 73,08 do 67,81 mm. Środkowa potylica w pasie |Y| < 12 mm zachowuje geometrię P. Od tyłu pozostają miejscowe ślady światła przy dolnym przejściu osłony. Widok od tyłu pochodzi wyłącznie z CAD. [Przekroje P i Łuk](przekroje.png) · [Rzut od tyłu](widoki/tyl.png) · [Profil](widoki/bok-nos-w-lewo.png)

## Wydruki i przymiarka

Z jednego ponownie otwartego dokumentu wyeksportowaliśmy [maskę](STL/Maska.stl) i [potylicę z uszami](STL/Potylica.stl). Każda ma jedną zamkniętą, spójnie zorientowaną siatkę i zero wykrytych par samoprzecięć w FCStd oraz w odczytanym STL. Komplet zawiera dziewięć pozycji. Siedem pozostałych siatek zgadza się z P wierzchołek po wierzchołku i korzysta z istniejących plików drukowych. W pliku zestawu są ich ścieżki, sumy SHA-256 i gabaryty z zapasem dla pola 256 mm. [Komplet dziewięciu STL](komplet.json) · [Zapisane elementy złożenia](odczyt.json)

Na obu uszach sprawdziliśmy 414 trafień przez rzeczywistą ściankę po normalnej, na odpowiadających sobie trójkątach P i Łuku. Najmniejsza próbka końca rantu wyniosła **1,10 mm**, w pobliżu (−187,15, +30,81, 258,59) mm. W tym samym miejscu P miał 2,73 mm. Najmniejsza próbka tylnej nasady wyniosła **2,59 mm**. Trwałość cienkiego zakończenia i wygląd krawędzi wymagają przymiarki wydruku. [Wyniki poszczególnych próbek](pomiar.json)

1. Osadzić oprawy i nosek w oddzielnej masce, wsunąć rygiel od tyłu. Sprawdzony skok noska wynosi 62 mm, a luz po osadzeniu 0,140 mm. [Nos i rygiel](wsuw.json)
2. Nasunąć maskę z ryglem na obsadzone jarzmo. Na drodze 68 mm sprawdzono pięć części ruchomych względem 19 sąsiadów. Najmniejszy luz poza dociskiem wynosi 0,097 mm przy kupnej kamerze. Pole ToF ma zerowe przecięcie z maską i noskiem. Dla kamery wraca przesłonięcie z V1b, około 0,37% prostokątnego pola kierunków z centrum okienka i do 3,60% w dziewięciu badanych punktach. [Droga montażowa](najazd.json) · [Docisk](kolejnosc.json) · [Pola optyczne](pola.json) · [Próbki kamery](kamera.json)
3. Ułożyć przewody i domknąć osłony jak w P. Sprawdziliśmy nowy materiał obu połówek względem sąsiadów przy ±20° skrętu i ±10° pochylenia. W neutralnym złożeniu potylica z maską i jarzmem mają zerową objętość wspólną. Obowiązują warunki przymiarki P, w tym długości przewodów, strefy H19/BR_FLANK oraz odziedziczone zgłoszenia siatki stałego kołnierza (62 pary w dokumencie, 75 w jego STL). [Ruch nasad](ruch-uszu.json) · [Ruch i styk przodu](ruch-przodu.json) · [Pakiet bazowy P](../21-powrot-policzka/README.md)

## Odtworzenie

Z pełnego checkoutu uruchom polecenie poniżej w katalogu tego wydania. Pierwszy argument to Python z FreeCAD 1.1.3, a drugi to nowy katalog roboczy. Python uruchamiający skrypt używa NumPy, SciPy, trimesh, MeshLib, VTK i manifold3d. Dla checkoutu częściowego można dodać `--zrodla` ze ścieżką do pełnego katalogu `hardware/glowa-od-nowa`. Parametry profilu i osadzenia są w pliku [nasady.py](budowa/nasady.py). Skrypt ponownie otwiera źródła i wynikowy dokument, a następnie porównuje dziewięć sum STL. [Skrypt odtworzenia](odtworz.py) · [Sumy plików wydania](SHA256SUMS.txt)

```text
python odtworz.py <python_FreeCAD> <nowy_katalog>
```
