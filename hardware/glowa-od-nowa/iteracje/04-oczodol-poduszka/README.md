# I4 · Oczodół i stok przy nosie

[Porównanie Ola / I3 / I4 w dwóch światłach](Ola-I3-I4.png) · [przód i oba skosy](widoki/oba-swiatla.png) · [złożenie FreeCAD](Glowa-Oli-I4.FCStd) · [trzy STL w pozycjach do druku](STL)

Bazą jest I3 z commitu `079647af`. Obraz Oli pochodzi z dużego lewego rysunku ze strony 6. Te same osie obrazu, wspólną skalę i przesunięcie wyznaczają dwa widoczne otwory optyczne i dolna końcówka nosa. Dokładność położenia tych kotew jest rzędu jednego piksela oryginału. Ogniskowa i światło na rysunku pozostają nieznane.

## Kształt i odczyt

Przekroje maski łączą dolne sąsiedztwo oprawy, łagodny bark policzka i górę poduszki. Osiem stacji w milimetrach w `panel.py` określa początek, wysokość barku, koniec i wysunięcie przekroju. Stok przy osobnym nosie narasta po skosie. Wewnętrzna powierzchnia podąża za nim w mniejszym stopniu, co zachowuje podparcie. W dawnym połączeniu z I3 przy Z = 166,8 mm uproszczono bardzo wąskie trójkąty przed uformowaniem płata. Obie strony korzystają z tej samej konstrukcji.

| Odczyt w złożeniu | I3 → I4 |
|---|---|
| Stok przy nosie, Y = −10 mm, Z = 171 mm | 2,43 mm ku przodowi |
| Pod oczodołem, Y = −39 mm, Z = 160 mm | 5,41 mm ku przodowi |
| Dolna wypukłość, Y = ±22 mm, Z = 134 mm | 0,00 mm w obu przekrojach |
| Pas pod poduszką przy x = 338 w źródle | 6,47 → 6,47 px w świetle neutralnym i 6,07 → 6,07 px w bocznym. Ola 6,24 px |

Przy x = 362 szczyt dolnego refleksu w bocznym świetle przeszedł z y = 173,4 na 171,0. W neutralnym świetle środek łagodnego spadku jasności przeszedł z 174,8 na 172,7. Na rysunku Oli najsilniejsze przyciemnienie wypada przy 170,4. To różne obserwowalne cechy oświetlonej powierzchni. Od strony nosa zbieżność pozostaje słabsza. Przy x = 347 rysunek daje 169,3, refleks I4 w bocznym świetle 175,5. Fizyczny obwód czarnej wkładki kończy się wyżej od dolnego łuku policzka. [Ślady jasności](swiatlo.json) · [rzeczywiste przekroje obu stron](przekroje.json) · [broda](broda.json)

## Bursztynowe wykończenie oprawy

Przed montażem czujnika wyznaczyć na przedzie każdej czarnej oprawy dwie współśrodkowe elipsy w płaszczyźnie prostopadłej do jej własnej osi wsuwu. Wyśrodkować na osi gniazda. Pełne średnice wewnętrzne to **39 × 32 mm**, zewnętrzne **44 × 37 mm**. Dłuższa oś leży w lokalnym kierunku poprzecznym. Zamaskować ciemny środek wraz z otworem, obszar za zewnętrzną elipsą, tył i powierzchnie osadcze. Satynowy bursztyn RGB **171, 110, 53** nałożyć na odkrytą przednią powierzchnię. Położenie i kolor zapisano bezpośrednio na trójkątach każdej jednoczęściowej oprawy w FCStd. STL zawiera jej geometrię. Kolor wymaga osobnego wykończenia.

Na każdej oprawie sprawdzono materiał w 180 punktach obu granic. Powierzchnia wykończenia wynosi 302,25 mm² dla kamery i 302,21 mm² dla ToF. Po 180/180 punktów środka pasa widać od przodu i w obu skosach na obu oprawach. [Odczyt kolorów i krycia](pas.json)

## Sprawdzenia i zakres przymiarki

- Po ponownym otwarciu złożenia wszystkie dziewięć drukowanych części ma po jednej zamkniętej powłoce. Trzy eksporty porównano z odczytem natywnym po odwróceniu transformacji na stół. [Transformacje i dokładność](STL/orientacje.json)
- W 988 parach promieni, gdzie powierzchnia przesunęła się o ponad 0,1 mm, najmniejsza zmierzona grubość wynosi 2,46 mm (I3 2,53 mm). Mediana wzrosła z 2,90 do 3,63 mm. Minimum w całym próbkowanym obszarze 1694 promieni to 1,97 mm w obu wersjach. Osobny odziedziczony rant noska 0,383 mm pozostaje do przymiarki. [Pary pomiarów](sciana.json)
- Pełne pole kamery i obwiednia trzech obszarów optycznych ToF mają 0 mm³ przecięcia z maską i właściwą oprawą. Dla maski i obu modułów oraz ich 16 mocowań wynik wynosi 0 mm³. Kamera sprawdzona zachowawczo obwiednią każdej bryły zakupionej części. Po 29 położeń wsuwu każdej oprawy, nosa i rygla oraz neutralne jarzmo i potylica dały 0 mm³. [Optyka i wsuw](kontrola.json) · [moduły](moduly.json)
- Na obu oprawach FreeCAD zwrócił zero segmentów samoprzecięcia. Na masce zwrócił dziewięć, wobec szesnastu w I3. Środek każdego z dziewięciu leży do 0,0012 mm od odpowiadającego znaleziska I3. Dotychczasowe ograniczenia montażu tulei F0 i fizyczny pomiar wiązki nadal obowiązują. [Odczyt natywny](siatka.json)

## Odtworzenie

Z katalogu tej iteracji uruchomić poniższe polecenie, podstawiając własne ścieżki. Wskazać dwa osobne katalogi robocze poza repozytorium. Wymagane są Python ze stosu projektu (NumPy, SciPy, trimesh, manifold3d, VTK, Pillow), dodatkowo `meshlib-core==3.2.0.75` oraz Python dostarczony z FreeCAD 1.1 z VTK, NumPy i Pillow. Odtwarzanie korzysta z I3 i referencji w tym samym checkoutcie. Parametry zmian są w `panel.py` i `podzial.py`. Powtórne wygenerowanie trzech roboczych STL dało identyczne pliki.

```powershell
python odtworz.py --praca D:/scratch-I4 --wynik D:/wynik-I4 --freecad-python 'C:/FreeCAD/bin/python.exe'
```
