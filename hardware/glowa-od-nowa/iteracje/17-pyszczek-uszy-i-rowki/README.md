# Głowa U3 · poduszki, nos i muszle uszu

[Cały kot w FreeCAD](Glowa-Oli-U3.FCStd) · [Ola, C i U3 w skali oczu](Ola-C-U3.png) · [Oba światła](widoki/oba-swiatla.png) · [Cała sylwetka](widoki/caly-kot.png) · [Indeks dziewięciu STL](komplet.json)

Dwie szerokie poduszki mają osobne dolne łuki nad krótką brodą. Od wewnętrznego dołu każdej oprawy stok prowadzi do boku noska. Górny brzeg grafitowego gniazda podąża za rzeczywistym obrysem wkładki. W dużym powiększeniu nadal widać linię styku i drobne ślady triangulacji przy narożnikach. W U3 nos i rygiel dostały wspólną nową pozycję. Przednia postać samego brązowego noska pochodzi z C.

**Wzory i pomiary.** Duży front 40394 i duży skos Oli przedstawiają różne ilustracje. Do każdej kamery osobno dopasowano środki opraw i ich rozstaw E. Na froncie górny i dolny brzeg brązu wypadają 0,230 i 0,436 E pod linią oczu. W C było to 0,335 i 0,564 E, a u Oli 0,224 i 0,425 E. W skosie górna i dolna kreska mają po 10,9° oraz długości 0,334 i 0,453 E. Odczyt Oli wynosi 11,3° i 11,1° oraz 0,333 i 0,452 E. Po słabiej widocznej stronie zastosowano lustrzane tory. [Trasy źródłowe](wzory.json) · [Tory w mm](linie.json) · [Pomiary dna rowków](rowki.json)

Kreski są wybrane w materiale maski. Mediana głębokości górnego rowka to 0,45–0,46 mm, dolnego 0,33 mm. Najmniejsza próbkowana ścianka pod tymi rowkami wynosi odpowiednio 3,24 i 2,19 mm. Linie czoła, skroni, policzków i obrysu poduszek sprawdzono oddzielnie. Pod oprawami pozostają drobne nierówności w ostrym bocznym świetle.

W dużym skosie zewnętrzny bok bliższego ucha ma w trzech kolejnych przedziałach 12,8°, 7,2° i 2,6° od pionu, u Oli 12,8°, 6,7° i 0°. Przyśrodkowy rant i dno wnęki skręcają razem do nieruchomej kopuły. Na wzorze końcówka odcina się od czoła wyraźniej. W sześciu przekrojach obu muszli na ¼, ½ i ¾ wysokości najmniejszy zmierzony odcinek przedniej ścianki po normalnej wynosi 1,65 mm. Z tyłu, poniżej ucha, w części kątów widać dolne przejście potylicy do szyi. [Pomiary przekrojów](uszy.json) · [Przód](widoki/sama-glowa-front.png) · [Przeciwskos](widoki/skos-tof.png) · [Profil](widoki/bok-nos-w-lewo.png) · [Kark](widoki/kark.png) · [24 kąty wokół głowy](widoki/obieg-uszu.png)

## Części i kolejność montażu

Cztery pliki tej rewizji to [Maska](STL/Maska.stl), [Potylica](STL/Potylica.stl), [Nos](STL/Nos.stl) i [Rygiel nosa](STL/Rygiel_nosa.stl). Pięć innych części pochodzi ze [wspólnego zestawu I11](../11-poranny-komplet/STL/). Wszystkie ścieżki i SHA-256 zawiera indeks. Każdy z czterech zmienionych wydruków po ponownym odczycie tworzy jedną zamkniętą, spójnie zorientowaną bryłę z zerem wykrytych samoprzecięć w native i STL. Zapas obwiedni wynosi 8 mm na stronę na stole i 8 mm ponad częścią, przy polu 256 mm. [Wymiary i transformacje](STL/orientacje.json)

1. Przy otwartym tyle osobnej maski osadzić oprawy. Z odsuniętym ryglem wsunąć nosek od przodu. Sprawdzony ruch noska wynosi 62 mm, a nominalny luz w osadzeniu 0,140 mm. Wprowadzić rygiel od tyłu po torze 92 mm i dosunąć 16 mm poprzecznie. Przy zamkniętym ryglu próba wyciągnięcia noska o 0,2 mm daje już 0,392 mm³ zazębienia. [Wsuw i rygiel](wsuw.json)
2. Przygotować jarzmo z kamerą i ToF, ich śrubami, nakrętkami i podkładkami. Przed założeniem dwóch śrub maski nasunąć całą maskę z noskiem, ryglem i obiema oprawami od przodu, równolegle do osi X, na dwa oparcia M2 przy Y = ±57 mm, Z = 187 mm. Sprawdzono 57 mm najazdu pięciu ruchomych części względem 19 elementów. Ostatnie 0,06 mm do oparcia sprawdzono za pomocą pełnej objętości zakreślanej przez jarzmo. Kontakt montażowy kończy się na płaszczyznach. Najmniejsza udowodniona dolna granica odstępu pozostałych par wynosi 0,037 mm przy podkładce ToF. Wymaga przymiarki. [Najazd](najazd.json) · [Dociśnięcie](kolejnosc.json)
3. Zamocować maskę, ułożyć CSI i cztery żyły ToF, następnie osadzić potylicę. Przejazd połówek po 50 mm ma najmniejszy odczyt 0,208 mm i konserwatywną dolną granicę 0,031 mm. Wymiana noska wymaga wcześniejszego zdjęcia maski z jarzma. Cofany rygiel w kompletnym złożeniu wchodziłby w jarzmo na 589,59 mm³. [Tor potylicy](podzial.json) · [Pola optyczne, osprzęt i gniazdo](mechanika.json)

Weryfikacja obejmuje oba pola optyczne i materiał dodany względem C w zakresie skrętu ±20° oraz pochylenia ±10°. Dokument zawiera 289 osadzonych elementów grupy korpusu. Pozostają wcześniejsze ograniczenia tulei przy H19 i BR_FLANK, wsuwu szyi oraz rzeczywistego luzu przewodów. Przymiarka druków, okablowanie i fizyczny ruch robota pozostają otwarte. [Ruch nowego materiału](ruch.json) · [Odczyt FreeCAD](odczyt.json) · [Ograniczenia wcześniejszego złożenia](../11-poranny-komplet/README.md)

## Odtworzenie

Z pełnego checkoutu uruchomić `python odtworz.py <python-FreeCAD> <nowy-katalog-roboczy>`. Przy częściowym checkoutcie można podać `--zrodla <hardware/glowa-od-nowa>` wskazujące pełne źródła tej samej wersji. Potrzebne są Python z NumPy, SciPy, trimesh, VTK, manifold3d i MeshLib oraz Python FreeCAD 1.1.3. Skrypt czyta przypięte modele C i N, buduje powierzchnie i gniazdo, wycina rowki, zapisuje złożenie, otwiera je ponownie i sprawdza cztery STL względem wydania. Parametry znajdują się w [kodzie konstrukcji](budowa/) oraz [wyborze profilu i źródeł](Geometria.json).

SHA-256 dokumentu U3 wynosi `435f20d5e0e8484d729741af357646f40c63a210630c3f1a55eb16ab1dc6aa24`.
