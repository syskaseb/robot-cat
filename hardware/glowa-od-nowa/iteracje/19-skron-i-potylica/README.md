# Dłuższa skroń i potylica · J · 3 grudnia

[**Otwórz całego kota w FreeCAD**](Glowa-Oli-J.FCStd) · [Ola, V1b i J w tej samej skali oczu](widoki/ocena-J.png) · [Obrót głowy](widoki/glowa-obrot.mp4) · [Cały robot](widoki/caly-kot.png)

Przód z obydwoma modułami optycznymi przesunięto o 11,5 mm ku nosowi względem osi szyi. Tę długość przejmują skroń i obie podpory optyki w jarzmie. Nowa potylica łączy sklepienie z dolną częścią osłony pod nasadami uszu. Na wysokości Z = 214 mm zniknęły dwa zagłębienia po około 8,1 mm, które występowały już w dawnym poszyciu przed dodaniem osłony osi pochylenia. [Tył w dwóch oświetleniach](widoki/kark-V1b-J.jpg) · [Przekroje potylicy](widoki/J-bruzdy.png) · [Widok z góry](widoki/gora.png)

W rzucie dopasowanym do oka na małej planszy, przy nachyleniu kamery 17°/4°, tył w wierszu 42 przeszedł z x = 55,125 do 57,875 px. U Oli odczytano 58,187 px. Nos wyprzedza rzeczywisty szczyt poduszki o 3,66 mm w osi głowy, wobec 0,24 mm w V1b. Dwie płytkie kreski na każdej poduszce pozostają w materiale. [Przód i oba skosy w dwóch światłach](widoki/oba-swiatla.png) · [Zbliżenie z wzorami Oli](widoki/policzki-J.png) · [Przekroje poduszek](widoki/przekroje.png)

Duży skos, duży front i mała plansza różnią się perspektywą i rysunkiem. Na dużym skosie w odległości 0,6 rzutowanego rozstawu oczu pod bliższym okiem zasięg dalszej poduszki wynosi około 1,25 rozstawu w J, 1,31 w D i 1,09 u Oli. Widać jeszcze szerszą dolną część policzka. [Obrys dużego skosu](widoki/J-obrys-policzka.png) · [Lewy profil](widoki/bok-nos-w-lewo.png) · [Prawy profil](widoki/bok-nos-w-prawo.png)

## Dziewięć części do przymiarki

[Maska](STL/Maska.stl) · [Potylica](STL/Potylica.stl) · [Jarzmo](STL/Jarzmo.stl) · [Oslona_Yaw](STL/Oslona_Yaw.stl) · [Nos](../18-platek-noska/STL/Nos.stl) · [Rygiel_nosa](../17-pyszczek-uszy-i-rowki/STL/Rygiel_nosa.stl) · [Oko_Cam](../11-poranny-komplet/STL/Oko_Cam.stl) · [Oko_ToF](../11-poranny-komplet/STL/Oko_ToF.stl) · [Kolnierz_staly](../11-poranny-komplet/STL/Kolnierz_staly.stl)

Cztery nowe STL pochodzą z jednego ponownie otwartego dokumentu. Każdy z czterech ma jedną zamkniętą, spójnie zorientowaną siatkę i zero wykrytych par samoprzecięć w modelu oraz w ponownie wczytanym STL. Dla pięciu pozostałych sprawdzono geometrię po odjęciu ruchu sztywnego i sumę wydanego pliku. Cztery nowe pliki mają początek XY w pobliżu środka części. Środek rzutu należy umieścić na (128,128) mm stołu. Największy wymiar całej dziewiątki z uwzględnioną rezerwą 16/16/8 mm to 236,31 mm. [Manifest i wyniki każdej części](komplet.json)

W 216 stacjach najcieńsza próbka policzka wyniosła **1,04 mm przy Y = +40, Z = 145 mm**. W V1b najmniejsza z tych próbek miała 1,57 mm. To odległości po normalnej od zewnętrznej powierzchni do następnej ścianki i wskazówka do przymiarki. W odziedziczonym nieruchomym kołnierzu detektor zgłasza 62 pary w native i 75 w poprzednio wydanym STL. [Próbki ściany](scianki.json)

## Montaż i ruch

1. Założyć obie oprawy oraz nosek w osobnej przedniej masce. Wsunąć rygiel przy dostępie od tyłu. Sprawdzono pełne 62 mm wsuwu noska, poprzeczne 16 mm rygla i jego wyjęcie od tyłu. Luz osadzenia noska wynosi 0,140 mm. [Wsuw i opory](wsuw.json)
2. Osadzić rzeczywistą kamerę i ToF z pełnymi śrubami na wydłużonym jarzmie. Oba dotychczasowe mocowania M2 maski mają osie Y = ±57, Z = 187 mm. Nasunąć maskę z ryglem na obsadzone jarzmo od przodu. Sprawdzono 68 mm najazdu pięciu części względem 19 sąsiadów aż do docisku. [Najazd](najazd.json) · [Osadzenie](kolejnosc.json)
3. Ułożyć taśmę CSI między nowym położeniem kamery a dotychczasowym klipsem i gniazdem Pi. Z taśmy 300 mm pozostaje 290 mm między wsuwami. Nowy tor używa dwóch stycznych łuków z prostym odcinkiem między nimi. W 81 pozycjach minimalny promień części ruchomej wyniósł 15,07 mm. Dwa lokalne przejścia wykorzystują istniejące otwory w potylicy i osłonie skrętu. Usunięto odpowiednio 48,83 i 788,78 mm³ przy przejściu taśmy. Cztery przewody ToF należy poprowadzić wspólnie nad belką jarzma. Projektowane długości z obydwoma końcami dla EXT011–014 wynoszą kolejno 667,0 / 655,4 / 668,6 / 653,3 mm. Długości fabryczne i faktyczny zapas wymagają pomiaru. [Położenia końców i 45 pozycji kontroli wiązki](wiazka.json)
4. Zamknąć osłony i wykonać przymiarkę bez zasilania w zakresie ±20° skrętu oraz ±10° pochylenia. Dla nowego materiału potylicy najmniejszy próbkowany odstęp od grupy stałej wyniósł 1,075 mm. Podział całego zakresu dał dodatnią dolną granicę. Z bazowego zestawu pozostają ograniczenia montażu przy H19 i BR_FLANK oraz do sprawdzenia osłonięcie wyposażenia w skrajnych pozach. Przy skrajnym pochyleniu +10° część nowego przejścia taśmy ma linię widzenia od przodu pomiędzy osłonami. Test dotyczy czterech powłok. [Zasłonięcie przejścia i odległość od podpór](oslony.json) · [Ruch nowego materiału](ruch.json) · [Ograniczenia wcześniejszego złożenia](../18-platek-noska/README.md)

Obie optyki i ich elementy montażowe zachowują wzajemne położenia. Sprawdzono osiemnaście natywnych obiektów po wspólnym przesunięciu. Pole ToF pozostaje wolne. W konserwatywnym polu kamery część pyszczka była już widoczna w V1b. Dla J z centrum okienka zajmuje około 0,23% pola kierunków, wobec 0,37% w V1b. [Bryły pól](pola.json) · [Dziewięć punktów kamery](kamera.json)

## Odtworzenie

Z tego katalogu uruchomić `python odtworz.py <python_FreeCAD> <nowy_katalog_roboczy>`. Opcja `--zrodla <hardware/glowa-od-nowa>` wskazuje pełny checkout przy częściowym drzewie. Potrzebne są FreeCAD 1.1.3, NumPy, SciPy, trimesh, VTK, manifold3d, MeshLib i Shapely. Wejściem jest przypięty V1b. Zmiany parametrów wykonuje się w źródłach w katalogu budowa. Odtworzenie objęło ponowny zapis, odczyt i porównanie sum dziewięciu STL. [Wynik odtworzenia](weryfikacja.json) · [Sumy plików](SHA256SUMS.txt)

SHA-256 dokumentu J wynosi `5bb11a8904f680745b23e05cd72db102e0b7f6abb086cbb1b66e9c025ab61568`.
