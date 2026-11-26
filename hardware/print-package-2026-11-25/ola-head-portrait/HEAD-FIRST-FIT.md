# Pyszczek według projektu Oli

[Złożenie FreeCAD](whole-cat26-ola-head-portrait.FCStd) · [Pyszczek z przodu, w skosie i w obu profilach](comparison/porownanie-pyszczka.png) · [Porównanie twarzy](comparison/porownanie-twarzy.png) · [Dziewięć zbliżeń pyszczka](comparison/profile-pyszczka.png) · [Osiem widoków robota](comparison/osiem-ujec.png) · [Od spodu](comparison/spod-pyszczka.png) · [Z góry](comparison/gora-pyszczka.png) · [Przekroje optyki](comparison/przekroj-optyki.png) · [Indeks STL](head-print-index.json)

Zatwierdzony widok na wprost wyznacza kształt obu poduszek, a ujęcie Oli z ukosa pokazuje ich przejście w policzki. Porównania wyrównano na środkach oczu w jednolitej skali. Środkowa kolumna pokazuje poprzedni zapis `380d3a3d`. Czyste profile, widok z góry i spodu pokazują odtworzoną bryłę w kierunkach bez zdjęcia referencyjnego. [Widok na wprost](../../reference/appearance/approved-head-front-2026-11-26.jpg) · [Ujęcie Oli z ukosa](../../reference/appearance/ola-cat-reference.jpg)

Pod brązowym nosem są dwie odrębne wypukłe poduszki z krótkim pionowym stykiem. Ich zaokrąglone dolne krawędzie przechodzą w cofniętą brodę. Linie czoła stopniowo zanikają przed wewnętrznymi kącikami. Jedno szersze zaokrąglenie łagodzi przejście od grafitowej maski do oprawy nad okiem. Na skosach widać jeszcze małe załamanie przy ciemnym brzegu oprawy. Dolne obrysy poduszek schodzą się szerzej niż na zdjęciu z przodu, a brązowa końcówka nosa ma bardziej trójkątny zarys.

W ponownie otwartym złożeniu kontrola wykazała wolne oba pola optyczne z modelowym marginesem 0,12 mm i zerowe przenikanie w badanych położeniach podczas wsuwania nosa, opraw i pierścieni. Sprawdzenie różnicowe objęło skręt ±20° i pochylenie ±10° względem sąsiednich elementów oraz położenia przewodów w pięciu ustawieniach. Wynik służy do przymiarki bez zasilania.

Do zestawu przewidziano matowy ciemny grafit neutralny na maskę, prawie czarny grafit na oprawy oczu, ciepły brąz prawie czarny na małżowiny, przygaszony złotobrązowy bursztyn na tęczówki i ciemny brąz z odcieniem brązu metalicznego na nos. Barwy w pliku FreeCAD i podglądach pokazują zamierzoną relację jasności. Odcień filamentu zależy od partii tworzywa i wykończenia wydruku.

Maska z zapasem na brim i podpory zajmuje 183,03 × 190,64 × 94,49 mm w polu 256 × 256 × 256 mm.

1. Jeśli masz komplet z wersji `380d3a3d`, przygotuj nową maskę `Ola_Cranium`. Indeks wskazuje też pozostałe dziesięć części do pełnego montażu. Oczyść gniazda opraw, wkładek i tylnego osadzenia maski.
2. Na stole włóż ciemne oprawy od przodu i przymierz w nich bursztynowe tęczówki. Przymierz nos. Wkładki uszu wsuwaj od przodu do ich zakrzywionych gniazd. Wsuń od tyłu oryginalny nośnik z pełną kamerą i ToF. Sprawdź oba okna ToF i otwór kamery przed klejeniem elementów dekoracyjnych.
3. Zamknij głowę na oryginalnych mocowaniach zgodnie z [kolejnością montażu poprzedniej wersji](../ola-head/HEAD-FIRST-FIT.md). Przy głowie w neutralnym położeniu załóż istniejące poszycie. Bez zasilania sprawdź ruch ±20° w skręcie i ±10° w pochyleniu oraz przejście taśmy CSI i fabrycznych przewodów.
4. Obserwuj położenie przewodów przy uchylaniu głowy oraz osadzenie czujników w oczach. Bliski odcinek fabrycznego przewodu serwa porusza się z siodłem skrętu. Sprawdzenie obejmuje odstęp od tego odcinka oraz miejsca zajęte przez taśmę CSI w pięciu ustawieniach źródłowych. Wolny odcinek przewodu między siodłem a korpusem wymaga przymiarki ugięcia i zapasu długości. Zważ gotową głowę z wyposażeniem przed próbą napędu. Zastosowanie pełnego PETG w porównaniu mas jest wspólnym założeniem obliczeń.

[Weryfikacja geometrii i ruchu](head-delta-checks.json) · [Odczyt złożenia](native-head-readback.json)
