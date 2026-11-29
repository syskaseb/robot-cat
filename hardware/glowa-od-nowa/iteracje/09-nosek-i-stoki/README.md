# I9 · Boki grzbietu nosa, wkładka i gniazdo

[Bieżące złożenie FreeCAD](Glowa-Oli-I9.FCStd) · [Ola, I8 i I9 w jednym kadrze](Ola-I8-I9.png) · [Przód i oba skosy w dwóch światłach](Oba-skosy-i-front.png) · [Dwa ścisłe profile](Oba-profile.png) · [Cały kot](widoki/caly-kot.png)

W I8 piksel **(340, 465)** w skosie od ToF trafiał w maskę przy **(−266,61, −10,85, 180,94) mm**. Na przeciwległym stoku występował podobny nawrót normalnej. Osobną przyczyną ostrego brązowego stopnia była wkładka wystająca przy górnych narożach przed poszycie. W I9 szerokie przekroje poprzeczne maski przechodzą od przyjętej osi do wewnętrznego obrzeża oczodołu. Z tej samej powierzchni wyznaczono położenie wlotu gniazda i brzeg wkładki. Kąciki nozdrzy są skośnymi zagłębieniami w materiale. Grafitowo-brązowy kolor całej wkładki odpowiada matowemu filamentowi albo pomalowaniu jej zewnętrznego czoła przed montażem. Zapisany kolor to RGB 57, 48, 43. W przekrojach obu nozdrzy przy Y = ±5,95 mm głębokość osiowa względem cięciwy wynosi 3,38 mm. [Wkładka w dwóch światłach](Wkladka-I8-I9.png) · [Przekroje przez nozdrza](nozdrza.json)

| Pomiar ze złożenia | I8 | I9 |
|---|---:|---:|
| Nadmiar obrotu stycznej na stoku od ToF, Y = −11 mm | 76,6° | 5,1° |
| To samo po stronie kamery, Y = +11 mm | 81,2° | 4,5° |
| Styczna w płaszczyźnie środkowej przy Z = 179 / 187 / 192 mm | 48,5° / 50,6° / 51,9° | 48,5° / 50,5° / 51,9° |
| Kąt nasada–czubek w skosie 17°/4°, u Oli 42,23° | 40,68° | 41,03° |
| Różnica osiowa między dwiema próbkami przy górnym boku wkładki, przekrój 35° | 19,44 mm | 6,54 mm |

Nadmiar obrotu oznacza sumę bezwzględnych zmian kąta pomniejszoną o zmianę od początku do końca. Pomiar obejmuje Z = 174,5–189 mm przy kroku 0,5 mm i cięciwie 1 mm. Światło przy oku prowadzi się płynniej do nosa. Bliżej samej oprawy, przy Y = ±13 mm, w bocznym świetle nadal widać krótkie przejście. Na dużym rysunku Oli granica jest ostrzejsza. Rejestrację obrazu wyznaczają oba otwory optyczne i dół nosa. Głębokości w tabeli pochodzą z CAD. [Przekroje i jasność rzeczywistych PNG](Przekroje-i-swiatlo.png) · [Normalne, punkty i kąty](profil-i-normalne.json)

## Przymiarka noska

1. Pracuj na zdjętej masce z otwartym tyłem. Wsuń nosek od przodu wzdłuż prostego trzpienia. Sprawdzony ruch 62 mm obejmuje całą wkładkę. Najmniejszy odstęp po osadzeniu to **0,140 mm**.
2. Wprowadź rygiel od tyłu po stronie dodatniego Y, z przesunięciem bocznym **16 mm** względem położenia zaryglowanego. Po dojściu do wysokości szczeliny przesuń go poprzecznie do oporu. Przy demontażu najpierw wysuń rygiel o 16 mm w bok, a następnie wyjmij do tyłu. Sprawdzony prosty odcinek tylny ma 92 mm. Kontrola objęła maskę, trzpień i obie oprawy. Prosty ruch wyłącznie w bok na 24 mm zahacza o policzek.
3. Przy osiowej próbie wyciągnięcia noska o 0,20 mm rowek trzpienia zaczyna opierać się na ryglu. Przy 0,35 mm wspólnego wysunięcia rygiel napotyka opór maski. Weryfikacja dotyczy geometrii zaryglowania. Siła trzymania i luz po wydruku wymagają fizycznej przymiarki. [Montaż, osadzenie i pełne przebiegi](montaz.json)

Dawne **0,383 mm** odtworzono jako krótką cięciwę od powierzchni do boku otworu przy Y = 4 i Z = 151 mm w układzie wsuwu. I9 ma w tym miejscu zaokrąglone wejście. Normalna na wejściu przecina materiał skośnie, więc do oceny podparcia zastosowano osobny przekrój promieniowy. W 36 kierunkach, 3 mm za lokalnym wlotem, najmniejsza zmierzona szerokość materiału wynosi **1,86 mm**. Na prowadnicy trzpienia zmierzono **1,58 mm** w pionie i **1,97 mm** po bokach. W 1123 odpowiadających sobie próbkach zmienionych policzków najcieńsza ścianka I9 ma **2,27 mm** wobec 2,13 mm w I8. [Pomiary ścianek](scianka.json)

## Pliki do druku i odtworzenie

[Maska STL](STL/Maska.stl) i [nosek STL](STL/Nos.stl) pochodzą z ponownie otwartego pliku I9. Obie siatki są zamknięte i każda tworzy jedną bryłę. Kontrola plików do druku wykazała zero par samoprzecinających się trójkątów. Objętość wspólna obu zmienionych elementów z polami kamery i ToF wynosi 0 mm³. [Macierze natywne](macierz-osadzenia.json) · [Orientacje na stole](STL/orientacje.json) · [Macierz wierzchołków i ścian noska](odczyt/Nos.npz) · [Sprawdzenie modułów](moduly.json) · [Integralność złożenia](zgodnosc.json)

Źródłem jest sąsiedni [pakiet I8](../08-gotowosc-montazu/README.md), commit `d5632309549f`. Tam opisano otwarte ograniczenia montażu szyi. Siedem pozostałych siatek do druku, korona, uszy, kolory opraw, osie i wyposażenie pochodzą z tego zapisu. Do edycji kształtu służą [prowadnice przekrojów](panel.py), [powierzchnia wkładki i tylne oparcie](stok.py) oraz [zaokrąglenie wejścia](wejscie.py). Wymagane są środowiska Pythona i FreeCAD z [instrukcji bazowej](../../README.md) oraz MeshLib. Polecenie uruchamia się z tego katalogu w checkoutcie, w dwóch osobnych katalogach poza repozytorium.

```powershell
python odtworz.py --praca C:/Temp/Ola-I9-praca --wynik C:/Temp/Ola-I9-wynik --freecad-python C:/FreeCAD/bin/python.exe
```

[Sumy SHA‑256 plików](SHA256SUMS.txt)
