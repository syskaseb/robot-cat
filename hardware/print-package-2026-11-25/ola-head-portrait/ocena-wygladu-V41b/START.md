# Górna krawędź wkładek uszu Oli · V41b

[Otwórz złożenie FreeCAD](V41b-uszy.FCStd) · [Porównaj górne krawędzie obu uszu](gorna-krawedz.png) · [Obejrzyj skos obok zdjęcia Oli](skos-z-Ola.png)

W V41 każdy brązowy brzeg miał dwa wierzchołki. Na rzeczywistej krawędzi wkładki w odległości 70,48 mm od osi głowy wysokość spadała do 236,54 mm i ponownie rosła do 237,19 mm. To samo zagłębienie było widoczne z przodu przy (220, 140) i (930, 140).

W V41b wspólny łuk Béziera łączy boki gniazda i wkładki z zachowaniem kierunku obu stycznych. Gniazdo wycięto w zewnętrznej skorupie V41. Każda wkładka ma teraz pojedynczy szczyt na wysokości 237,06 mm, o 2,32 mm niżej od najwyższego punktu starej wkładki. Grafitowy rąbek nad brązowym łukiem jest przez to szerszy. Wykres podaje współrzędne z modelu. Zdjęcie Oli służy do porównania wyglądu.

[Wykres krawędzi obu wkładek w milimetrach](przekroje.png) · [Przód i oba skosy](przod-i-skosy.png) · [Oba profile](oba-profile.png) · [Pięć pełnych ujęć](widoki)

## Przymiarka i kontrola tyłu

[Jedna para do przymiarki prawego ucha](kupon-prawego-ucha/PRZYMIARKA.md) odtwarza najmniejszy odstęp 0,092 mm przy dolnej nasadzie. [Tył, góra, oba tylne skosy i cały kot](tyl-gora-caly-kot.png) pokazują wszystkie 424 widoczne części V41b w stałym oświetleniu. Z tyłu ogon i tułów przesłaniają środkową część karku. Na obu skosach grzbiety uszu biegną pojedynczym łukiem. Za nasadą widać rzeczywistą granicę czaszki i osłony Ola_Pitchback.

## Kształt i osadzenie

- W poziomych przekrojach czaszki od Z 224,70 do 242,70 mm przednie, tylne i boczne skrajne punkty pokrywają się z V41. W obu uszach oś końcowych 3,85 mm nadal przesuwa się o 1,51 mm ku nosowi. Materiał w rzędzie 180 na obu skosach nadal zajmuje 94 z 210 pikseli dla dalszej wkładki.
- W całym cyfrowym wsuwie najmniejszy luz wzdłuż osi X wynosi 0,367 mm po lewej i 0,365 mm po prawej. W pozycji osadzonej najmniejsze odległości przestrzenne wynoszą odpowiednio 0,098 i 0,092 mm. Sprawdzono też 11 pozycji każdej wkładki od 25 mm przed osadzeniem aż do końca.
- W próbkach 1–4 mm poniżej górnego brzegu najmniejsza zmierzona grubość dna gniazda wynosi 1,434 mm wobec 1,464 mm w V41. Dla samej wkładki najmniejsza próbka wynosi 0,805 mm wobec 0,804 mm. Są to odczyty wzdłuż miejscowych normalnych.
- W czaszce przybyło 3238 zmienionych trójkątów w miejsce 2762, w każdej wkładce wymieniono 1776. Wszystkie zmiany mieszczą się powyżej Z 224,95 mm. Trzy eksporty stanowią po jednej zamkniętej bryle. Test zmienionych ścian z ich otoczeniem wykazał zero samoprzecięć w geometrii złożenia i orientacji STL.
- Ponowny odczyt FreeCAD obejmuje 655 obiektów. Porównanie archiwów potwierdza tożsamość 3464 wpisów, w tym wyglądu fabrycznego ToF. Widoki zawierają maskę i obie wkładki z ponownie otwartego pliku.

[Trzy zmienione STL](STL-zmienione) · [Pomiary, osadzenie i pełne sumy geometrii](pomiary.json) · [Sumy SHA-256 plików](SHA256SUMS.txt) · [Baza V41](../ocena-wygladu-V41/START.md)

Pakiet jest przeznaczony do oceny wyglądu. Odziedziczona próbka policzka V38 ma 0,993 mm. V35b pozostaje osobnym warunkowym zestawem do przymiarki. Dopasowanie fizyczne wymaga próby na wydrukach.
