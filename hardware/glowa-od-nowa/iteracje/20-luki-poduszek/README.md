# Głowa Oli · N · 3 grudnia

[**Cały robot w FreeCAD**](Glowa-Oli-N.FCStd) · [Ola i N w trzech rzutach](widoki/ocena-N.png) · [Cała sylwetka](widoki/N-kot.png) · [Dziewięć części do przymiarki](#wydruki-i-montaż)

Każda poduszka wąsowa ma osobny owalny dół. Najniższe punkty wypadają pod środkiem lewego i prawego płata. Oba boki unoszą się ku stykowi pod noskiem i na zewnątrz ku policzkom. Zmieniła się powierzchnia wraz z jej fizyczną dolną krawędzią i wewnętrznym podparciem. [Porównanie J, M i N z Olą](widoki/Ola-J-M-N.png) · [Zbliżenie z przodu i w skosie](widoki/policzki-N.png) · [Dwa światła](widoki/oba-swiatla.png)

### Co zmierzono

E to rozstaw widocznych środków opraw w danym rzucie. Wysokości rosną w dół od linii oczu. W CAD pomiar śledzi dolną krawędź na rzeczywistej powierzchni. Na ilustracji punktem odniesienia jest widoczna granica poduszki.

| Odległość od osi na froncie | Ola | J, prawa połowa układu CAD | N, obie połowy |
|---|---:|---:|---:|
| 0,10 E | ok. 0,63 E | 0,634 E | 0,640–0,642 E |
| 0,18 E | ok. 0,66 E | 0,640 E | 0,668–0,670 E |
| 0,25 E | ok. 0,68 E | 0,636 E | 0,675–0,676 E |
| 0,32 E | ok. 0,67 E | 0,624 E | 0,670–0,671 E |
| 0,46 E | ok. 0,61 E | 0,554 E | 0,614–0,615 E |

Front i duży skos Oli pochodzą z odrębnych ilustracji. W dużym skosie dalszy policzek wciąż wychodzi dalej niż we wzorze. Na wysokości 0,60 E poniżej bliższego oka odległość od środka jego oprawy do obrysu wynosi 1,264 E w N, 1,381 E w V1b i około 1,086 E u Oli. W osi podłużnej nosek wyprzedza szczyt poduszki o 3,03 mm, wobec 0,24 mm na początku. [Ślad źródłowy na aktualnym froncie](widoki/N-luk-poduszek.png) · [Przekroje obu poduszek](luki-z-przekrojow.json) · [Obrys dużego skosu](N-duzy-skos.json)

Na małej planszy, po rejestracji oka w skosie 17°/4°, grzbiet ma 43,1°, odcinek od nosa do brody 39,9°, a spód 7,7°. Odpowiadające odczyty Oli to około 43,8°, 41,7° i 4°. Ruchoma potylica w rzędzie 42 sięga x = 57,875 px, wobec 55,125 px na początku i 58,187 px u Oli. W przekrojach Z = 212–224 mm wygasły dwie wysokie bruzdy. Na dole przy Z = 208 mm pozostaje miejscowe obniżenie około 2,3 mm przy przejściu do kołnierza. [Profile, kark i spód](widoki/profile-kark-spod.jpg) · [Przekroje potylicy](widoki/N-bruzdy.png) · [Kotwy i kąty](N.katy.json)

### Wydruki i montaż

[Jarzmo](../19-skron-i-potylica/STL/Jarzmo.stl) · [Kolnierz staly](../11-poranny-komplet/STL/Kolnierz_staly.stl) · [Maska](STL/Maska.stl) · [Nos](../18-platek-noska/STL/Nos.stl) · [Oko Cam](../11-poranny-komplet/STL/Oko_Cam.stl) · [Oko ToF](../11-poranny-komplet/STL/Oko_ToF.stl) · [Oslona Yaw](../19-skron-i-potylica/STL/Oslona_Yaw.stl) · [Potylica](../19-skron-i-potylica/STL/Potylica.stl) · [Rygiel nosa](../17-pyszczek-uszy-i-rowki/STL/Rygiel_nosa.stl)

Maskę wyeksportowano po ponownym otwarciu N. Ma jedną zamkniętą, spójnie zorientowaną siatkę i zero wykrytych samoprzecięć w dokumencie i wydanym STL. Grubość po normalnej w najcieńszej z 216 stacji wynosi 2,10 mm przy Y = −32, Z = 135 mm. W J było to 1,04 mm. Pozostałe osiem siatek porównano w ponownie otwartych dokumentach J i N oraz sprawdzono sumy wskazanych STL. W nieruchomym kołnierzu pozostają wcześniejsze zgłoszenia detektora, 62 w dokumencie i 75 w jego STL. Największy wymiar z rezerwą na stole 256 mm wynosi 236,31 mm. Maskę należy wycentrować na stole. [Manifest wydruków i orientacji](komplet.json) · [Grubości w mm](scianki.json)

1. W osobnej masce osadzić oprawy i nosek, następnie wsunąć rygiel od tyłu. Sprawdzono 62 mm wsuwu noska, poprzeczny ruch 16 mm i tylny dostęp do rygla. Luz osadzonego noska wynosi 0,140 mm. [Ruch i osadzenie](wsuw.json)
2. Na jarzmie zamontować kamerę i ToF z ich śrubami. Nasunąć maskę z ryglem od przodu. Sprawdzono 68 mm najazdu względem jarzma i osiemnastu części optyki oraz końcowy docisk. Najmniejszy luz poza dociskiem to 0,097 mm maska–kamera i wymaga przymiarki. [Droga montażowa](najazd.json) · [Osadzenie](kolejnosc.json)
3. Ułożyć CSI i cztery żyły ToF według przebiegu J. W 45 pozycjach sprawdzono zmienioną maskę wraz z osprzętem i zajętym obszarem przewodów. Długości EXT011–014 do potwierdzenia na rzeczywistych przewodach wynoszą 667,0 / 655,4 / 668,6 / 653,3 mm. Pole ToF jest wolne. Dla centralnego punktu kamery maska zajmuje ok. 0,23% konserwatywnego pola kierunków wobec 0,37% na początku. [Przewody](wiazka.json) · [Kamera](kamera.json) · [Oba pola](pola.json)
4. Zamknąć osłony i wykonać przymiarkę bez zasilania przy ±20° skrętu i ±10° pochylenia. Dla nowego materiału z przodu sprawdzono ruch względem kołnierza, H19, F0, klipsa CSI i osłon. Ograniczenia złożenia przy H19 i BR_FLANK oraz zasłonięcie osprzętu w skrajnych pozach podlegają przymiarce. [Ruch](ruch-przodu.json) · [Osłony i montaż J](../19-skron-i-potylica/README.md)

### Odtworzenie

Uruchomić z tego katalogu `python odtworz.py <python_FreeCAD> <nowy_katalog_roboczy>`. Opcja `--zrodla <hardware/glowa-od-nowa>` wskazuje pełny checkout. Wymagania środowiskowe opisuje wydanie J. Parametry owali są w [definicji poduszek](budowa/owale_przodu.py), a profil podparcia w [definicji wnętrza](budowa/podparcie_owalu.py). Odtworzenie od V1b i J dało zgodne sumy dziewięciu STL. [Wynik odtworzenia](weryfikacja.json) · [Sumy plików](SHA256SUMS.txt)

SHA-256 dokumentu N wynosi `ba91fee03a91a66cbbfd7ec07ffe00656f35d6e638c26d5c03caa8fee1edb83f`.
