# Głowa Oli V1b — nosek i rozdział poduszek

[**Pobierz kompletny model FreeCAD całego kota**](Glowa-Oli-V1b.FCStd) · [**Pobierz obrót głowy MP4**](widoki/glowa-obrot.mp4) · [**Główne porównanie Oli, C i V1b · sama głowa z obu stron pokazanych na wzorach**](Ola-C-V1b-sama-glowa.png) · [Wszystkie dziewięć STL](#części-do-przymiarki)

Brązowa nakładka ma dwa zaokrąglone skrzydełka z nozdrzami otwartymi u dołu. Spod tępego płatka wychodzi krótki pionowy podział poduszek. Odtworzyliśmy go z przekrojów spotkania poduszek 8,25–9,15 mm poniżej końca nakładki. Na neutralnym froncie cień dochodzi teraz do noska, a na obu skosach każde skrzydełko ma własne zakończenie nad grafitową maską. [Nosek w powiększeniu](widoki/nosek-V1b.png) · [Przód i oba skosy w dwóch oświetleniach](widoki/oba-swiatla.png) · [Cały robot](widoki/caly-kot.png)

Przyśrodkowy rant bliższego ucha na skosie wygasa na kopule wcześniej niż u Oli. W V1b zachowano wspólne osadzenie wnęki i rantu z U3. [Porównanie pośredniej U3 z wydaną V1b](Ola-U3-V1b.png)

## Co zmierzono

Na froncie czubki obu uszu leżą około 1,26 rozstawu oczu nad linią oczu. Na wysokościach 1,22 / 1,15 / 1,02 rozstawu szerokość jednego ucha wynosi u Oli około 0,218 / 0,373 / 0,564 rozstawu, a w V1b 0,161 / 0,310 / 0,520. Próba poszerzenia muszli z jednoczesnym ruchem w głąb zbliżyła szerokości do wzoru. W obu skosach ujawniło się jednak poprzeczne załamanie wnęki, a w profilu uskok z tyłu. Na ćwierci wysokości nad koroną najcieńsza z próbek przedniej ścianki spadła z 1,65 do 0,87 mm. Do zestawu wybrano gładkie uszy V1b. [Pomiar całego frontu Oli i V1b](widoki/Ola-V1b-obrys-uszu.png) · [Porównanie trzech rzutów bocznych](widoki/Ola-V1b-profil.png)

- Na dużym froncie Oli względna szerokość widocznego brązu przy 46%, 59% i 80% wysokości nosa wynosi 0,91 / 0,35 / 0,35. Na powiększeniu ze złożenia V1b wynosi 0,86 / 0,45 / 0,36. Widać jeszcze pełniejszy środek przy 59%. Pomiary zależą od światła i progu barwy. Front i skos Oli pochodzą z dwóch ilustracji. Każdy rząd planszy głowy wyrównano środkiem i rozstawem opraw. Na powiększeniu noska środkowy kadr pokazuje wcześniejsze gniazdo R2 przed wygładzeniem. [Kotwy porównania](rejestracja-oczu.json)
- Na poziomach 0,6 / 1,0 / 1,5 / 2,0 mm poniżej końca noska cofnięcie osi względem średniej przy Y = ±1,5 mm wynosi w V1b 0,96 / 0,95 / 0,97 / 0,86 mm. W przyjętej V1 było to 0,29 / 0,29 / 0,29 / 0,27 mm. Najmniejsza grubość po normalnej w 50 próbkach tego odcinka wyniosła 1,33 mm. Przy sześciokrotnym powiększeniu przy samym końcu pozostają dwa drobne refleksy. [Przekroje obu wersji](podzial-i-film.json)
- W porównaniu promieni z U3, we wszystkich 212 próbkach, w których odsłonił się materiał pod skrzydełkiem, pierwszym trafieniem była maska. Sprawdzono front i oba skosy. Najcieńsza z próbek grafitowej krawędzi 0,6 mm od obrysu wynosi 0,35 mm i wymaga delikatnej przymiarki. W kolejnych rzędach, 1,5 i 3 mm od obrysu, najmniejsze odczyty wyniosły 3,68 i 2,98 mm. W brązowym materiale nad wcięciami zmierzono co najmniej 4,36 mm w sprawdzonych przekrojach. [Przebieg promieni i materiał](platek.json)
- Względem U3 zmieniły się siatki maski i noska oraz liczba wpisów tego samego grafitowego wykończenia maski. Odczyt siedmiu pozostałych siatek i położeń dał identyczne tablice. Model V1b użyty przez autora filmu i model w tym katalogu mają identyczny SHA-256. Film ma 216 odczytanych klatek, 24 kl./s i rozdzielczość 800 × 832. [Odczyt dokumentu](odczyt.json) · [Piny modelu i części](komplet.json)

## Części do przymiarki

Dwa nowe STL znajdują się w tym katalogu. Pozostałe odnośniki prowadzą do zweryfikowanych części wcześniejszych wydań w tym samym repozytorium. Wszystkie dziewięć otwarto, porównano sumy i sprawdzono w wydanych orientacjach z rezerwą 16 × 16 × 8 mm w przestrzeni 256 mm. Każdy STL ma jedną zamkniętą, spójnie zorientowaną bryłę. Liczby w ostatniej kolumnie są zgłoszeniami par trójkątów przez MeshLib. W odziedziczonym jarzmie i stałym kołnierzu nadal są zgłoszenia wymagające osobnej oceny. [Wynik dziewięciu STL](dziewiec-STL.json)

| Plik STL | Wymiary na stole [mm] | Pary zgłoszone |
|---|---:|---:|
| [Maska](STL/Maska.stl) | 145,7 × 169,0 × 105,1 | 0 |
| [Nos](STL/Nos.stl) | 17,8 × 23,8 × 50,3 | 0 |
| [Potylica](../17-pyszczek-uszy-i-rowki/STL/Potylica.stl) | 201,7 × 169,8 × 103,8 | 0 |
| [Rygiel_nosa](../17-pyszczek-uszy-i-rowki/STL/Rygiel_nosa.stl) | 3,3 × 17,4 × 5,1 | 0 |
| [Oko_Cam](../11-poranny-komplet/STL/Oko_Cam.stl) | 41,8 × 49,6 × 5,8 | 0 |
| [Oko_ToF](../11-poranny-komplet/STL/Oko_ToF.stl) | 41,8 × 49,6 × 6,6 | 0 |
| [Jarzmo](../11-poranny-komplet/STL/Jarzmo.stl) | 96,9 × 124,9 × 89,8 | 3 |
| [Oslona_Yaw](../11-poranny-komplet/STL/Oslona_Yaw.stl) | 128,7 × 163,1 × 98,0 | 0 |
| [Kolnierz_staly](../11-poranny-komplet/STL/Kolnierz_staly.stl) | 190,1 × 220,3 × 142,1 | 75 |

## Montaż i optyka

1. W osobnej masce osadzić rzeczywiste oprawy, wsunąć nosek od przodu z otwartym ryglem i zamknąć rygiel od tyłu. Cyfrowa droga wsuwu noska wynosi 62 mm, nominalny odstęp po osadzeniu 0,140 mm. Przy zamkniętym ryglu próba wyjęcia o 0,2 mm daje 0,392 mm³ zazębienia. [Wsuw i rygiel](wsuw.json)
2. Przygotować jarzmo z modułami i pełnymi śrubami. Nasunąć zamkniętą maskę od przodu w osi X na dwa oparcia M2. Sprawdzono 57 mm najazdu pięciu części względem 19 sąsiadów i końcowy docisk do jarzma. Najmniejsza udowodniona dolna granica odstępu poza dociskiem to 0,037 mm przy podkładce ToF. Wymiana noska wymaga wcześniejszego zdjęcia maski. Rygiel wycofywany przy zamontowanym jarzmie przecina je na 589,59 mm³. [Najazd](najazd.json) · [Kolejność](kolejnosc.json)
3. Ułożyć CSI i przewody ToF, zamknąć potylicę według U3. Fizyczne pasowanie, wiązki i skrajne pozycje osłony przy H19 i BR_FLANK nadal wymagają prób. [Instrukcja bazy U3](../17-pyszczek-uszy-i-rowki/README.md)

Bryły kupnych modułów oraz ich osprzęt są wolne od kontaktu z nowym noskiem. Projektowa obwiednia światła ToF jest wolna. W konserwatywnej prostokątnej obwiedni kamery nadal mieści się część dolnej twarzy. Dla maski i noska jest to odpowiednio 1119 i 322 mm³ wobec 1123 i 330 mm³ w U3. Pole zasłonięte z centrum okienka zajmuje około 0,370% pola rzutni kierunków wobec 0,375% w U3. W dziewięciu sprawdzonych początkach promieni maksymalny nowo zasłonięty fragment wyniósł 0,0021% pola rzutni. Ostatnie połączenie osi poduszek V1 → V1b nie dodało materiału w obwiedni kamery. Pełny obraz z rzeczywistego modułu pozostaje do sprawdzenia. [Pola i moduły](mechanika.json) · [Porównanie obwiedni](pole.json) · [Rzuty kierunków z dziewięciu punktów](swiatlo-kamery.json)

## Odtworzenie

W pełnym checkoutcie uruchomić `python odtworz.py <python-FreeCAD> <nowy-katalog-roboczy>`. Przy częściowym checkoutcie opcja `--zrodla <hardware/glowa-od-nowa>` wskazuje pełne wcześniejsze źródła. Potrzebne są Python z NumPy, SciPy, trimesh, VTK, manifold3d i MeshLib oraz Python FreeCAD 1.1.3. Wejściem jest przypięty dokument U3. Tryb `--same-siatki` odtwarza obie zmienione geometrie przed zapisem całego kota. Ponowne odtworzenie z pakietu dało identyczne współrzędne i trójkąty obu części. [Źródła](budowa/) · [Wynik odtworzenia](odtworzenie.json) · [Sumy plików](SHA256SUMS.txt)

SHA-256 pliku `Glowa-Oli-V1b.FCStd` wynosi `d195de479626659af7478cb31b410e37a5fc79c65ddf5ecf3e35bc233e33f830`.
