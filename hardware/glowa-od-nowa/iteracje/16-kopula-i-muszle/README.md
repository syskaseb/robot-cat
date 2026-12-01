# Głowa C · sklepienie i smukłe muszle

[Cały kot w FreeCAD](Glowa-Oli-C.FCStd) · [Ola / N / C w jednej skali](Ola-N-final.png) · [Front z kamerą i ToF](widoki/sama-glowa-front.png) · [Cały robot](widoki/caly-kot.png)

Czaszka ma poprzeczny łuk od osi czoła przez skronie i podwinięte dolne policzki. Każda wnęka ma trójkątny obrys. Jej zewnętrzny narożnik schodzi do skroni, wewnętrzny opiera się wyżej na kopule. Rant i tylna ścianka zwężają się razem w lokalnym przekroju ucha. Pomiędzy maską a potylicą widać linię składania. W skosie dolny koniec rantu nadal rzuca krótki cień. [Oba światła](widoki/oba-swiatla.png) · [Profile, skosy i kark N / B2 / C](N-B2-C.png)

## Złożenie i dziewięć części

Do tej rewizji należą [Maska.stl](STL/Maska.stl) i [Potylica.stl](STL/Potylica.stl). Siedem pozostałych części ma identyczne wierzchołki i trójkąty jak w N. [Indeks dziewięciu STL z ich ścieżkami i SHA-256](komplet.json) · [Zestaw współdzielony](../11-poranny-komplet/STL/) · [Punkt powrotu N](../15-uszy-40394/README.md)

Oba nowe STL wyeksportowano z ponownie otwartego C. FreeCAD odczytał dziewięć druków i wszystkie 289 osadzonych elementów grupy korpusu. W każdym zmienionym wydruku jest jedna zamknięta, spójnie zorientowana bryła. Kontrola MeshLib dała 0 par samoprzecięć dla każdej z dwóch siatek w dokumencie i po wczytaniu STL ze stołu. Maksymalna różnica współrzędnych po odwróceniu transformacji eksportu to 0,000008 mm. Maska zajmuje 145,73 × 169,03 × 102,12 mm, potylica 201,69 × 169,76 × 103,82 mm. Obie mieszczą się w 256 mm także z zapasem 8 mm na stronę w płaszczyźnie stołu. [Odczyt FreeCAD](odczyt.json) · [Orientacje](STL/orientacje.json)

Najpierw zamocować fabryczne moduły na dostępnym jarzmie i podłączyć CSI oraz ToF. Osadzić oprawy, wsunąć nos z otwartym ryglem i zamknąć rygiel. Następnie osadzić maskę i potylicę przy użyciu dotychczasowych mocowań. Cyfrowy przejazd potylicy względem maski na 50 mm w osi X ma najmniejszy zmierzony odstęp 0,208 mm. Wsuw nosa sprawdzono na 62 mm. Przy obu oprawach jest co najmniej 0,079 mm nominalnego luzu do maski. Obydwa pola optyczne i sprawdzone bryły modułów oraz ich osprzętu dają 0 mm³ przecięcia. [Połówki](podzial.json) · [Optyka i mocowania](optyka.json) · [Wsuw i rygiel](wsuw.json)

Przy skrajnym ruchu głowy potylica B2 wchodziła w stały kołnierz na 5,51 mm³. Obie powierzchnie ścianki potylicy C cofnięto razem w tym sektorze. Dla materiału dodanego względem N sprawdzono obrót ±20° oraz pochylenie ±10° względem kołnierza, adaptera F0, H19, dolnej osłony i zespołu skrętu. Wszystkie przedziały testu mają dodatnie dolne oszacowanie luzu. Dotychczasowe ograniczenia zespołu H19 / BR_FLANK i prowadzenia przewodów pozostają do przymiarki. W odziedziczonym jarzmie wykaz I11 podaje 3/3 wskazania samoprzecięć, w nieruchomym kołnierzu 62/75 (native/STL). Przy nosie pozostała lokalna próbka 0,363 mm. Ocena pracujących szczelin, retencji i wytrzymałości wymaga wydruków. [Ruch](funkcje.json) · [Ścianki i kontakty](test.json) · [Ograniczenia złożenia](../11-poranny-komplet/README.md)

## Co i jak zmierzono

Duży front `40394.jpg` i duży skos robota Oli wyrównano z odpowiadającymi kadrami CAD na oczach, z jednolitą skalą. E oznacza rozstaw środków oczu w danym rzucie. Obrys frontu policzono wyłącznie na masce i potylicy. Na poziomie oczu półszerokości Oli / N / C wynoszą 1,107 / 1,144 / 1,107 E. Pół rozstawu oczu niżej wynoszą 0,987 / 1,078 / 0,998 E. Wysokość sklepienia na 0,34 E od osi to 0,894 / 0,943 / 0,899 E. Przy 0,40 E ponad oczami model wciąż ma węższe połączenie muszli ze skronią, 1,002 E wobec 1,061 E na ilustracji. [Wszystkie stacje w kolejności Ola / N / C](obrys.txt) · [Izolowany obrys dwóch wydruków](widoki/obrys-front.png)

W dużym skosie, 1,05 E ponad bliższym okiem, szerokość widocznego boku z rantem do początku wnęki wynosi około 0,13 E na rysunku, 0,50 E w N, 0,20 E w B2 i 0,17 E w C. W górnej części ucha rozwarcie C na froncie wynosi 72,2° przy około 69–72° na dużym froncie Oli. W C szerokość widocznego boku z rantem odpowiada 30 px przy E = 178 px, mierzonym na najbliższych widocznych fasetach obu skorup. Wynik zależy od kamery i granicy materiału. Grafit we wnęce można uzyskać przez matowe wykończenie tylko wklęsłej powierzchni wskazanej w modelu. Rant pozostaje w tonie korpusu. Strona 6 jest osobnym wzorcem profilu. W dopasowanym skosie 17°/4° kierunek czoła nadal wynosi około 59,6° wobec 48,9° na tej planszy. [Ola ze str. 6 i CAD](widoki/Ola-i-CAD.png) · [Pięć kątów](katy.json) · [Kąty obu uszu w rzutach](katy-uszu.json)

| Przekrój C od czubka ku koronie | Pełna głębokość w osi X | Obwód zewnętrzny | Pełna głębokość w płaszczyźnie przekroju po normalnej do osi lokalnej na ¼, ½ i ¾ szerokości |
|---|---:|---:|---|
| 25% | 13,7 mm | 50,6 mm | 6,7 / 6,4 / 7,5 mm |
| 50% | 18,9 mm | 78,0 mm | 6,7 / 5,4 / 7,3 mm |
| 75% | 23,2 mm | 99,7 mm | 6,0 / 4,8 / 6,5 mm |

W przekroju połówkowym N ma około 15,3 / 16,4 / 15,8 mm, a B2 około 10,8 / 9,2 / 13,2 mm po tych samych trzech normalnych. Głębokość otwartej wnęki C od cięciwy dwóch przednich brzegów wynosi w połowie wysokości 4,66 mm. Po normalnej do powierzchni przednia ścianka w środku tego przekroju ma 1,84 mm. Na pustych odcinkach trzech przekrojów najniższe próbki wynoszą około 1,65 mm, a w szerszym rastrze tylnej powłoki minimum wynosi 1,38 mm. Objętość modelowanego materiału obu uszu powyżej własnej korony to 8,26 cm³ w N, 12,60 cm³ w B2 i 6,98 cm³ w C. [Obwiednie po normalnej, obie strony](grubosc.txt) · [Promienie przez ścianki](scianki.json) · [Głębokość wnęk](wneka.json) · [Przekroje i objętości C](muszle.json)

## Odtworzenie

Uruchomić `python odtworz.py <pełna-ścieżka-python-FreeCAD> <nowy-katalog-roboczy>` ze środowiska konstrukcji wyposażonego w NumPy, SciPy, trimesh, VTK i manifold3d. Skrypt odczytuje N z sąsiedniego wydania, buduje obie powierzchnie, przenosi materiały do całego złożenia, ponownie otwiera plik i porównuje hasze obu wyeksportowanych STL. Osobny odczyt i rendery powstają w katalogu roboczym. [Parametry kopuły i muszli](loft.py) · [Przekrój odchudzonego ucha](odchudzenie.py) · [Połączenie skorup](zszycie.py)

SHA-256 całego dokumentu FreeCAD to `be19c5fda5fa5c8e10010f79706849400b8ee2535771dd67c0f8ae296d2634a2`.
