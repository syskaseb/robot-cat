# Głowa robota według projektu Oli

**Złożenie b0032e09 · 655 obiektów · cyfrowy zestaw do pierwszej przymiarki.**

[FreeCAD](whole-cat26-ola-head-portrait.FCStd) · [Indeks 13 STL](head-print-index.json) · [Porównanie z Olą](comparison/wzor-i-nowa-glowa.png) · [Osiem ujęć głowy](comparison/profile-pyszczka.png) · [Osiem ujęć robota](comparison/osiem-ujec.png)

## Wykończenie dolnego obrysu oczu

Szeroki ciemny pas zamyka się pod bursztynową obręczą. W pionowym przekroju wystawiony kołnierz wkładki kamery ma 4,47 mm szerokości w rzucie, a kołnierz czujnika 0,94 mm. W przodzie i w obu skosach matowy grafit w kolorze maski osłabia ten drugi kontur. Łączenie wkładki z policzkiem nadal widać w skosie. Zestaw wykorzystuje aktualną geometrię FreeCAD i wszystkie 13 dotychczasowych STL.

Przed włożeniem elektroniki wykończ matowym grafitem widoczny kołnierz obu wkładek od bursztynowej obręczy do maski. Środek oprawy zostaje ciemny. Osłoń powierzchnie wsuwu i oparcia. Dobierz kolor i mat do próbki wydrukowanej maski.

[Porównanie trzech ujęć przed i po zmianie wykończenia](comparison/kolnierze-oczu-w-kolorze-maski.png) · [Mapa wykończenia obu wkładek](comparison/maska-malowania-wkladek-oczu.png)

## Poduszki wąsowe

Każda poduszka wąsowa tworzy pojedyncze, łagodne wyoblenie. W przodzie i w skosach zniknęła poprzeczna fala nad poduszkami. Obie powierzchnie przechodzą miękko w policzki i oprawy, z zachowaną linią domknięcia pod nosem.

W środku obu poduszek udział próbek z krzywizną poniżej −0,015 mm⁻¹ w co najmniej jednym kierunku spadł z 30,9% do 4,4%. Typowe krzywizny główne nowego modelu w tym obszarze wynoszą 0,029 i 0,059 mm⁻¹. To pomiar powierzchni CAD na tej samej siatce i przy jednej skali 1,05 mm. Wzór Oli daje cel wizualny. [Porównanie matowe w tych samych ujęciach](comparison/porownanie-poduszek-mat.png)

Weryfikacja cyfrowa obejmuje aktualną maskę, styk brody, osadzenia i pola obu czujników. Zestaw jest przeznaczony do fizycznej przymiarki.


[Pomiary krzywizny poduszek](evidence/krzywizny-poduszek.json) · [Wykres krzywizn](comparison/krzywizny-poduszek.png)

## Broda i domknięcie z poprzedniej rewizji

Górna linia biegnie po dolnym brzegu obu poduszek pod wąsami. Drugi, niższy łuk to obrys wypukłej brody. Poduszki i broda spotykają się w jednej powierzchni maski. Na obu skosach blisko styku widać krótki cień pod poduszką. Przód styka się w jednym punkcie, a od spodu powierzchnia schodzi bez dodatkowego zawinięcia.

W sześciu przekrojach CAD cofnięcie brody przy linii pyska względem poduszek zmalało z 16,5–17,3 do 7,4–8,9 mm. W skosie przy dalszej poduszce pas mierzy około 27 px, przy około 23–25 px na zdjęciu Oli. Niewielkie zmiany kąta kamery wpływają szczególnie na najdalszy punkt przebiegu. Głębokość profilu bocznego jest rekonstrukcją z dwóch dostępnych rzutów.

[Domknięcie w obu skosach i z przodu](comparison/domkniecie-brody.png) · [Dwa łuki u Oli i w CAD](comparison/broda-dwie-krzywe.png) · [Oznaczenia na zdjęciu Oli](comparison/broda-krzywe-wzoru.png) · [Rzeczywiste przekroje maski](comparison/broda-profile.png)

Najmniejsza próbka ściany wynosi 1,20 mm. Cyfrowa dolna granica prześwitu dla zmiany w ruchu wynosi 1,54 mm przy przedniej ramie. W istniejącej orientacji maski pyskiem do góry zmiana nie dodała powierzchni skierowanej w dół o nachyleniu poniżej 45° względem stołu. Przymiarka pozostaje fizyczna.


[Pomiary aktualnej brody](evidence/broda-pod-poduszkami.json) · [Poprzedni etap żuchwy i nosa](evidence/finalna-zuchwa-i-nosek.json) · [Proporcje z wcześniejszych etapów](pomiary-proporcji.json)

## Okrągły wlot kamery

Ciemna oprawa kamery ma teraz okrągły tylny wlot i łagodne przejście w stronę bursztynowego pierścienia. Rzut osiowy całej przysłony ma średnicę około 9,05 mm. Tylny kołnierz leży za czynną powierzchnią soczewki. Oba pełne pola pozostają wolne przy marginesie modelowym 0,12 mm. W obu skosach widać rzeczywistą soczewkę. W pomiarze obu ujęć oprawa zasłania płytkę i mocowania. Nominalny luz promieniowy przy soczewce wynosi 0,27 mm. Przy przymiarce sprawdź przejście kołnierza przez soczewkę i pełne osadzenie pierścienia. [Oko z trzech stron](comparison/porownanie-oprawy-kamery.png) · [Rzut przysłony](comparison/rzut-przeslony.png) · [Przekrój z prawdziwą soczewką](comparison/przekroj-okraglej-oprawy.png)

## Przymiarka bez zasilania

1. Wsuń od przodu obie oprawy, tęczówki, nos i wkładki uszu. Zmontuj całą rzeczywistą kamerę na obu kompletach M2 wraz z ToF i wsuń nośnik od tyłu. W tym zestawie użyj **D21_Carrier.stl**.
2. Zamknij tył głowy i załóż kołnierz przy położeniu neutralnym. Sprawdź ręcznie skręt ±20° i pochylenie ±10°, pola widzenia i styk nosa. Dolne cyfrowe ograniczenie przy zachowanym kołnierzu wynosi 0,08 mm.
3. Przymierz fabryczną taśmę CSI 300 mm. Model uwzględnia 10 mm na oba końce, 290 mm wolnego odcinka i około 7 mm ślizgu w prowadnicy. Sprawdź dojście do obu złączy i swobodny przesuw w skrajnych pozach po zamknięciu.

Wszystkie 13 STL mieszczą się w polu 256 × 256 × 256 mm z rezerwą na 8 mm brimu na każdą stronę i 8 mm wysokości podpór. Obwiednia maski wynosi 187,62 × 192,79 × 99,12 mm. Kolory PETG są w indeksie. [Montaż i taśma](comparison/przekroj-optyki-i-csi.png) · [Kontrole cyfrowe](head-delta-checks.json) · [Zapis źródeł](evidence/zrodla-repozytorium.json)

[Zatwierdzony przód Oli](reference/approved-head-front-2026-11-26.jpg) · [Skos Oli](reference/ola-cat-reference.jpg) · [Sumy SHA-256](SHA256SUMS.txt) · [Odczyt native](native-head-readback.json)
