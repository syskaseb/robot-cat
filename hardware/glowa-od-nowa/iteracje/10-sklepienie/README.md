# I10 · Sklepienie głowy Oli

[Złożenie FreeCAD](Glowa-Oli-I10.FCStd) · [Ola, I9 i I10 w trzech rzutach](Ola-I9-I10.png) · [Nakładka obrysów](Obrys-sklepienia.png) · [Głowa osobno i na całym robocie](Glowa-i-robot.png)

| Pomiar | Ola | I9 | I10 |
|---|---:|---:|---:|
| Średni błąd tylnej krawędzi v28–34 w skosie 17°/4°, px rysunku | — | 1,64 | 0,46 |
| Średni błąd tylnej krawędzi v28–46, px | — | 2,97 | 2,53 |
| Styczna czoła v30–35 w skosie | 48,92° | 59,75° | 56,43° |
| Styczna czoła v30–35 w ścisłym boku CAD | — | 51,91° | 42,85° |
| Głębokość głowy v42 w skosie, px | 42,90 | 38,44 | 38,44 |
| Nasada–czubek nosa w skosie | 42,23° | 41,03° | 41,03° |

Wspólną kotwą małego rysunku jest środek bliższej oprawy. Skala wynosi 3,952 mm na piksel w płaszczyźnie rzutu. Oryginalny bok pokazuje też dalsze ucho. W dużym skosie z osobną rejestracją na oczach i nosie górny tył przesuwa się w stronę linii Oli. W okolicy dolnego policzka nadal jest krótszy. W rzędzie 42 ścisłego boku na promieniu tuż wewnątrz obrysu ruchomej głowy pierwszą widoczną częścią jest stały kołnierz. W lekkim skosie w tym rzędzie widać potylicę. Oba pomiary obrysu CAD wydzielają głowę po częściach. [Współrzędne i czułość kamery](obrysy.json) · [Duży skos](duzy-skos.json) · [Widoczna powierzchnia](widoczny-tyl.json)

## Kształt i ruch

Czoło i dwie podłużne prowadnice potylicy tworzą pary stycznych łuków. Udział środkowej prowadnicy zmienia się płynnie na szerokości sklepienia. Oryginalne nasady, końcówki uszu, gniazda optyczne i niska zakładka wyznaczają granice przejścia. [Promienie, środki i kąty w układzie Z–X](prowadnice.json) · [Punkty nasad i czubków](uszy.json)

Próba pełniejszej kopuły weszła w stały kołnierz o 5,51 mm³ przy −20°/+10°. W wybranej wersji dla przyrostu materiału sprawdzono ciągły zakres ±20° skrętu i ±10° pochylenia oraz skrajne pozycje. Najmniejszy próbkowany odstęp od grupy stałej wyniósł 0,749 mm. Konserwatywna dolna granica dla całego zakresu to 0,0047 mm. Na wysokości v42 przesunięcie rzeczywistego wycinka o 16,75 mm do tyłu dałoby 119,26 mm³ przecięcia z osłoną skrętu po jednej stronie i 197,14 mm³ z ramą H19 po drugiej. Stąd pozostały błąd obrysu 4,06 px. [Ruch wybranego sklepienia](ruch.json) · [Przekrój ograniczający v42](granica-v42.json)

Obie siatki do druku tworzą po jednej zamkniętej bryle. Maska ma zero wskazań samoprzecięcia. Na potylicy pozostało siedem odziedziczonych wskazań. Najmniejsza próbka ścianki tylnej skorupy w badanej rodzinie promieni wynosi **1,52 mm** wobec 2,54 mm w I9. Najcieńsze miejsce wypada przy Y = −59,5 i Z = 248 mm na powrocie tylnej powierzchni ucha. Wymaga uwagi podczas przymiarki. Utrzymano drożność obu pól optycznych. Na zdjętej głowie widać dolny otwór ruchowy. W złożeniu pozostają ograniczenia szyi udokumentowane w I8. [Pomiary ścianek](scianki.json) · [Montaż i zgodność](zgodnosc.json) · [Wstęga CSI](tasma.json) · [STL maski](STL/Maska.stl) · [STL potylicy](STL/Potylica.stl)

## Wykończenie uszu

Po przymiarce obu skorup osłoń grafitowy rant wąską taśmą. Wyznacz lustrzane granice wewnątrz istniejących niecek według trzech wysokości w tabeli współrzędnych. Pokryj wnętrza jednym matowym, przygaszonym brązem (kolor modelu RGB 77, 64, 51). Zdejmij taśmę przed utwardzeniem ostatniej warstwy. Na obu uszach światło tworzy gradient. W neutralnym froncie I10 pokazuje ciepłe wnętrze i ciemny, grafitowy brzeg. Na małym skosie źródłowym ciepłe pole sięga dalej w kierunku dolnej nasady. [Współrzędne granicy i mediany w kadrach](uszy.json)

## Odtworzenie

Źródłem jest [I9](../09-nosek-i-stoki/README.md), commit `f3fa80d67457`. Potrzebne są Python z bibliotekami projektu, MeshLib i Python FreeCAD 1.1. Parametry geometryczne edytuje się w [prowadnicach potylicy](kopula.py) i [prowadnicy czoła](sklepienie.py). Z checkoutu uruchom:

```powershell
python odtworz.py --praca C:/Temp/I10-praca --wynik C:/Temp/I10-wynik --freecad-python C:/FreeCAD/bin/python.exe
```

[Manifest SHA-256](SHA256SUMS.txt)
