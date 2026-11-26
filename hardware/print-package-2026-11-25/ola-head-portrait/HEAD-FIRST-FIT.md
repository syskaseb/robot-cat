# Głowa robota według projektu Oli

[Model FreeCAD](whole-cat26-ola-head-portrait.FCStd) · [Porównanie przodu i skosu](comparison/porownanie-twarzy.png) · [Łuki pyszczka](comparison/luki-pyszcza.png) · [Dziewięć zbliżeń głowy](comparison/profile-pyszczka.png) · [Osiem widoków całego robota](comparison/osiem-ujec.png) · [Indeks druku](head-print-index.json)

Zapis `ccbaaf45` zawiera pełniejszą czaszkę, szersze policzki, płynne przejście w żuchwę, krótkie oddzielne poduszki i cofniętą brodę. Pod nosem pozostaje krótki pionowy styk. Uszy mają zaokrąglone czubki i zakrzywione wloty. Skala porównań jest jednolita względem rozstawu środków oczu. Profile, kark, góra i spód pokazują rekonstrukcję na podstawie dwóch dostępnych ujęć. [Zatwierdzony przód](../../reference/appearance/approved-head-front-2026-11-26.jpg) · [Skos Oli](../../reference/appearance/ola-cat-reference.jpg)

| Pomiar w rzucie | Ola | CAD |
| --- | ---: | ---: |
| Kąt policzka od pionu od 0,10 do 0,40 rozstawu oczu poniżej ich linii | 12,34° / 12,45° | 12,14° / 12,14° |
| Kąt dolnej żuchwy od pionu od 0,50 do 0,73 rozstawu oczu | 46,04° / 46,29° | 45,66° / 45,69° |
| Rozwarcie uszu na wprost od 0,08 do 0,23 rozstawu oczu pod czubkiem | 71,74° / 71,61° | 70,80° / 70,84° |
| Szerokość i wysokość widocznego nosa na wprost, względem rozstawu oczu | 0,304 / 0,195 | 0,301 / 0,198 |
| Szerokość łuku bliższej poduszki w skosie, względem rozstawu oczu w skosie | 0,781 | 0,651 |

Na przodzie różnica pełnej szerokości w 19 z 20 przekrojów wynosi poniżej 0,9 mm po przeliczeniu do rozstawu 80 mm. W przekroju przy nasadzie uszu, 0,30 rozstawu powyżej oczu, wynosi 2,48 mm. W skosie bliższa poduszka pozostaje węższa, a łuk brody jest bardziej płaski. Wlot ucha jest szerzej widoczny i dolna fałda nasady jest wyraźniejsza. Oprawa bliższej kamery ma głębszy środek, nos ostrzejszy dół. Przesunięcie całego modułu kamery o 4 mm dało niewielką zmianę rzutu i wymagałoby przebudowy oprawy oraz nośnika. Zostawiono rzeczywistą kamerę i ToF w sprawdzonym położeniu. Niepewność położenia punktów na dalszym oku i dwa różne kadry ograniczają odczyt głębokości. [Wszystkie pomiary, krzywe i metoda](pomiary-proporcji.json) · [Kontury przodu](comparison/kontury-przod.png) · [Kontury skosu](comparison/kontury-skos.png)

Ponownie otwarte złożenie ma 655 obiektów. Sprawdzono oba pola widzenia z marginesem modelowym 0,12 mm, rzeczywiste osadzenia, śruby, wsuwanie części i miejsca zajęte przez przewody w pięciu ustawieniach. Kontrola różnicowa obejmuje pełny zakres skrętu ±20° i pochylenia ±10°. Najmniejszy próbkowany odstęp zmienionej skorupy od kołnierza wyniósł 0,367 mm, a zachowawcza dolna granica pomiędzy próbkami 0,080 mm. W próbce grubości pod brodą minimum wyniosło 2,60 mm. Są to wyniki cyfrowe dla zapisanej geometrii. [Przekrój optyki](comparison/przekroj-optyki.png) · [Przekrój uszu](comparison/przekroje-ucha.png) · [Przekrój policzka i kołnierza](comparison/przekroj-policzek-i-kolnierz.png) · [Weryfikacja](head-delta-checks.json) · [Odczyt i sumy plików](native-head-readback.json)

## Zestaw do przymiarki

Indeks wskazuje dziewięć nowych STL i dwa wcześniejsze druki głowy, `Ola_Pitchback` oraz `Ola_Neck_Sleeve`. Maska zajmuje 185,58 × 192,80 × 96,34 mm, a kołnierz 205,91 × 235,89 × 110,32 mm z założonym brimem 8 mm na stronę i rezerwą wysokości 8 mm na podpory. Pole druku ma 256 × 256 × 256 mm. W druku stosuj matowy neutralny grafit na maskę, grafit poszycia na kołnierz, grafit prawie czarny na oprawy, ciepły prawie czarny brąz na wnętrza uszu, przygaszony złotobrązowy bursztyn na tęczówki i ciemny metaliczny brąz na nos.

1. Oczyść gniazda i ścieżki śrub. Wsuń od przodu oprawy, potem tęczówki, nos i wkładki uszu. Od tyłu przymierz nośnik z rzeczywistą kamerą, ToF i pełnymi śrubami.
2. Zamknij głowę na pierwotnych mocowaniach. Załóż przedni kołnierz pionowo przy neutralnym ustawieniu. Ma cztery pierwotne języki, a jego lewe przedłużenie daje miejsce pełniejszemu policzkowi w ruchu.
3. Podczas przymiarki bez zasilania sprawdź swobodny ruch w dwóch osiach, okna optyki, dostęp do śrub, ugięcie i zapas długości przewodów. Zważ gotową głowę. Dodatkowa objętość ruchomych druków wynosi 34,37 cm³, czyli około 44 g przy pełnym PETG o gęstości 1,27 g/cm³. Rzeczywista masa, siła napędu i luz po wydruku pozostają do sprawdzenia.

Ponowna budowa z zapisanych parametrów dała siedem identycznych siatek, ten sam zestaw trójkątów kołnierza i różnicę próbkowanej powierzchni maski do 0,014 mm. Wyniki kontroli i widoki są przypięte do dostarczonego złożenia.

[Parametry powierzchni](portrait_geometry.py) · [Budowa i osadzenie druków](rebuild_portrait.py) · [Przekroje przejścia kołnierza](collar-return-stations.json)
