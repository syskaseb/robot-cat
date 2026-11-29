# I6 · Profil głowy Oli

[Otwórz całego kota w FreeCAD](Glowa-Oli-I6.FCStd) · [Profil Oli, I5 i I6 z nakładką](Ola-I5-I6-profil.png) · [Pyszczek z obu stron w dwóch światłach](Ola-I5-I6-pyszczek.png) · [Przód i oba skosy I6](widoki/oba-swiatla.png)

## Co zmieniło się w profilu

| Pomiar w rzucie | Ola | I5 | I6 |
|---|---:|---:|---:|
| Nasada–czubek nosa G–N, skos 17°/4° | 42,23° | 32,21° | 40,86° |
| Głębokość na wysokości v42, px planszy | 42,90 | 37,50 | 38,97 |
| Średni bezwzględny błąd przedniego obrysu v26–61, px | — | 1,096 | 0,869 |
| Średni bezwzględny błąd odsłoniętego tyłu v28–46, px | — | 2,97 | 2,97 |
| G–N w ścisłym boku CAD | brak takiego rzutu | 35,93° | 42,73° |

Wspólna skala wynosi 3,952 mm na piksel rysunku. Kotwą jest środek widocznej obwiedni bliższej oprawy. G to przecięcie stycznych dopasowanych niezależnie do obrysów Oli, I5 i I6 na v36–40 i v44–47. N to najbardziej wysunięty punkt osobnego noska, na rysunku odczytany w rzędach v46–53. Przy v42 przedni obrys I6 leży o 0,12 px od Oli, a tylny o 4,06 px. G wciąż wypada o 2,12 px dalej w tył i o 1,73 px wyżej niż u Oli. W górnym odcinku czoła v30–35 kierunek stycznej I6 to 59,8° wobec 48,9° u Oli. [Punkty, styczne i rzeczywiste przecięcia siatek](profile.json)

Źródłowy fragment ma 71 × 80 px i widać na nim drugie ucho. Dla progu jasności 100–150 głębokość odczytana w v42 wynosi 42,54–43,25 px. Zmiana ujęcia I6 od 12°/0° do 22°/6° zmienia G–N z 43,89° do 37,14°. Błąd całego przedniego obrysu maleje we wszystkich pięciu sprawdzonych ujęciach. Duży skos z tej samej planszy porównano osobno, ze wspólną rejestracją właściwą dla tego kadru. Światło boczne pokazuje krótką granicę brody pod poduszkami. Przy x338 jej pas ma 6,27 px, w neutralnym 6,77 px, wobec 6,24 px u Oli. [Plansza autorki](../../referencja/oryginal-plansza.png) · [Przekroje i pomiary brody](przekroje.json)

## Konstrukcja i montaż

- Przednia część pyszczka pracuje w jednej transformacji z noskiem, gniazdem i ryglem. Obrót wynosi −7,5° wokół Y przez punkt (−300, 0, 157,5) mm, z przesunięciem (−1,55, 0, −1,80) mm. W policzku i przy dolnej szczęce udział tego ruchu łagodnie maleje. Oś wsuwania noska jest obrócona razem z gniazdem. W zapisie FreeCAD nosek i rygiel mają własne położenia i poprzednie siatki. Istniejące wydruki pasują do nowej pozy CAD z odchyłką współrzędnych poniżej 0,00002 mm. [Nos](../../STL/Nos.stl) · [Rygiel](../../STL/Rygiel_nosa.stl)
- Czoło i dach potylicy prowadzą pary stycznych łuków. W zapisie łuku pierwsza para to środek (Z, ΔX) w mm, druga to promień w mm i kąt początkowy w stopniach, trzecia zawiera kąt końcowy. Przy Z = 190 mm szerokość policzków zmalała z 179,97 do 175,17 mm. W czterech dolnych przekrojach zachowano szerokości I5. Miejscowe wysunięcie górnej potylicy ku tyłowi osiąga 3,55 mm. Na 33 640 kontrolowanych wierzchołkach uszu maksymalna zmiana wynosi 0 mm. [Łuki](luki.json) · [Kontrola zmian](kontrola.json)
- Większy powrót dolnej potylicy do tyłu został odrzucony. Przy −20°/+10° dodany materiał wszedł w stały kołnierz o 790,17 mm³ i w ramę H19 o 27,75 mm³. W wybranej geometrii ciągły test zakresu nowego materiału potylicy daje dolną granicę odstępu 0,054 mm od grupy stałej i 1,272 mm od grupy obracającej się wokół osi skrętu. To granice dla przyrostu materiału. Stara zakładka z luzem 0,145 mm pozostaje do przymiarki. [Zakres ±20°/±10°](zakres.json)
- Wariant czoła sięgający bliżej tyłu naciskał na model wstęgi CSI o 13,19 mm³ przy +20°/+10°. Zmianę czoła zakończono przed X = −231 mm. W wybranej geometrii 25 pozycji wstęgi 16,8 × 1,8 mm daje 0 mm³ wspólnego materiału z obiema skorupami. Osobny pomiar dotyczy powiększonej rezerwy trasowania. Przecięcia tej rezerwy występują już w I5. Rzeczywisty przebieg i zapas taśmy wymagają przymiarki. [Wstęga](tasma.json) · [Obwiednie CSI i ToF](kable.json)
- W obu polach optycznych uzyskano 0 mm³ przecięcia. Sprawdzono również obudowy obu rzeczywistych sensorów i elementy ich mocowań. Próbkowane wsuwy 25 mm noska i 20 mm rygla są wolne. W badanych przekrojach minimalna ścianka maski wynosi 0,982 mm (1521 próbek), a potylicy 2,000 mm (569 próbek). Wcześniejszy rant noska 0,383 mm, styk tulei z F0 176,56 mm³ i ograniczenia EXT013/014 nadal wymagają uwzględnienia przy montażu. [Montaż](montaz.json) · [Oprawy i mocowania](moduly.json) · [Ścianki](sciana.json) · [Ograniczenia I5](../05-potylica-zakladka/README.md)

## Pliki do przymiarki i odtworzenie

Zmienione wydruki to [Maska](STL/Maska.stl) i [Potylica](STL/Potylica.stl). Oba STL po otwarciu stanowią po jednej zamkniętej bryle o zgodnej orientacji. Test par przecinających się trójkątów zwraca 0 dla maski. W potylicy wykrywa te same 7 par co w I5, w identycznych miejscach. Zapisane złożenie zawiera 9 siatek druku i 289 osadzonych elementów korpusu. [Odczyt FreeCAD](odczyt.json) · [Kontrola STL](wydruki.json) · [Orientacja na stole](STL/orientacje.json) · [Cały kot](widoki/caly-kot.png)

Parametry edytuje się w `model.py` (łuki i szerokość policzków) oraz `pysk.py` (osadzenie i przejście do głowy). Z tych źródeł generator przelicza skorupy. Bazą jest zatwierdzony I5 z tego checkoutu. Wymagane biblioteki zwykłego Pythona to NumPy, SciPy, trimesh, manifold3d, meshlib-core 3.2.0.75, VTK i Pillow. Python FreeCAD 1.1 wymaga NumPy, SciPy, Pillow i VTK. Polecenie uruchamia się w katalogu I6 z dwoma nowymi katalogami poza repozytorium.

```powershell
python odtworz.py --praca C:/Temp/I6-praca --wynik C:/Temp/I6-wynik --freecad-python C:/FreeCAD/bin/python.exe --montaz
```

Dodatkowa opcja `--obwiednie` przyjmuje katalog odtworzenia bazowego z podkatalogami `miejsce` i `ruch`. Weryfikację pobranej wersji umożliwiają [sumy SHA-256](SHA256SUMS.txt).
