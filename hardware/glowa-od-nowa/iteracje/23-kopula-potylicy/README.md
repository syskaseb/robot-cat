# Kopuła potylicy

[Cały kot w FreeCAD](Glowa-Oli-Kopula.FCStd) · [Potylica do druku](STL/Potylica.stl) · [Tył i przekroje w jednakowej skali](widoki/kopula-i-przekroje.png) · [Cztery rzuty głowy](widoki/cztery-rzuty.png) · [Głowa na robocie](widoki/montaz.png)

Za uszami Łuku tył był prawie płaski w poprzek, a niżej gwałtownie przechodził w brzeg karku. Nowe poszycie ma przekroje elipsoidy o półosiach 64,0 × 90,0 × 83,7 mm w osiach X, Y, Z. Środek elipsoidy leży w (−199,5, 0, 180) mm. Do zachowanej korony i boków prowadzi pas minimalizujący zmianę krzywizny. Oryginalna powierzchnia wnęk uszu i kanał mechanizmu wyznaczają granice podparcia. Pomiary wykonano po ponownym otwarciu całego kota. [Porównanie obu świateł](widoki/swiatlo-boczne.png)

| Pomiar | Łuk | Kopuła |
|---|---:|---:|
| Wypukłość środka względem Y = ±40 mm na wysokości Z = 220 mm | 1,94 mm | **7,73 mm** |
| Zmiana X w osi głowy między Z = 220 i 224 mm | 0,06 mm | **1,78 mm** |
| Zmiana X na dolnym powrocie między Z = 208 i 214 mm | 14,66 mm | 16,93 mm |
| Długość od przedniego bieguna nosa do najdalszej krawędzi potylicy | 194,45 mm | **194,45 mm** |

Dolny powrót nad otworem szyi pozostał stromy. W tylnym skosie na samej głowie widać krawędź otworu i miejscowy refleks przy jej bokach. W złożeniu zachodzi tu osłona szyi. Najcieńsza z 863 próbek nowego płata mierzonych po normalnej miała 2,52 mm przy Y = −15 i Z = 210 mm. Próbki wnęk obu uszu porównano w obu kierunkach z Łukiem, na wierzchołkach i środkach ścian. Największa różnica wyniosła 0,00016 mm. [Przekroje i pomiary ścianki](przekroje.json) · [Pomiar wnęk](wneki.json)

## Ruch i przymiarka

W pozycji neutralnej potylica ma 0 mm³ przecięcia z maską, jarzmem, tuleją i kołnierzem. Dla materiału dodanego względem Łuku sprawdzono ciągły zakres skrętu ±20° i pochylenia ±10°. Każdy przedział ruchu pokryto ograniczeniem wynikającym z obrotu najdalszego punktu bryły. Najmniejszy **próbkowany** odstęp od grupy kołnierza i ramy wyniósł 1,347 mm, a od tulei, serwa i mocowań 0,599 mm. Obie grupy miały dodatnie dolne oszacowanie odstępu w całym badanym zakresie. Objętość wspólna z narzędziem wyznaczającym przejście taśmy wyniosła 0,0000013 mm³ na jego granicy. [Wyniki i lista rzeczywistych sąsiadów](interfejs.json)

Osadzić nos z ryglem i obie oprawy w masce, zamontować maskę na jarzmie, ułożyć przewody i domknąć potylicę według kolejności Łuku. Do przymiarki na rzeczywistym robocie pozostają prowadzenie przewodów i luz wydrukowanej zakładki. Wcześniejsze ograniczenia kołnierza i pola kamery opisuje pakiet bazowy. [Montaż i ograniczenia Łuku](../22-poduszki-V1b-i-nasady/README.md)

## Pliki i odtworzenie

W natywnym dokumencie zmieniły się siatka potylicy i przypisanie wykończenia do jej ścian. Osiem pozostałych siatek drukowanych porównano wierzchołek po wierzchołku z Łukiem. Potylica z ponownego odczytu FCStd i wyeksportowany z niej STL mają po jednej zamkniętej, zgodnie zorientowanej siatce i zero wykrytych par samoprzecięć. Gabaryt STL z zapasem na stole wynosi 217,68 × 185,76 × 119,91 mm. [Komplet dziewięciu części ze ścieżkami i SHA-256](komplet.json) · [Odczyt FreeCAD](odczyt.json) · [Sumy plików wydania](SHA256SUMS.txt)

Z pełnego checkoutu polecenie poniżej odtwarza model i sprawdza jego SHA-256 oraz dziewięć plików drukowych. Pierwszy argument to Python z FreeCAD 1.1.3, a drugi to nowy katalog roboczy. Python modelujący używa NumPy, SciPy, trimesh, MeshLib, VTK i manifold3d. Przy checkoutcie częściowym podaj również `--zrodla` ze ścieżką do pełnego katalogu `hardware/glowa-od-nowa`. [Definicja płata](budowa/kopula_final.py) · [Skrypt odtworzenia](odtworz.py)

```text
python odtworz.py <python_FreeCAD> <nowy_katalog>
```
