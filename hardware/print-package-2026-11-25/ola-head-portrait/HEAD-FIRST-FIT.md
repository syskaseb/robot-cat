# Głowa robota według projektu Oli

**Złożenie 36768583 · 655 obiektów · cyfrowy zestaw do pierwszej przymiarki.**

[FreeCAD](whole-cat26-ola-head-portrait.FCStd) · [Indeks 13 STL](head-print-index.json) · [Porównanie z Olą](comparison/wzor-i-nowa-glowa.png) · [Osiem ujęć głowy](comparison/profile-pyszczka.png) · [Osiem ujęć robota](comparison/osiem-ujec.png)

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

Wszystkie 13 STL mieszczą się w polu 256 × 256 × 256 mm z rezerwą na 8 mm brimu na każdą stronę i 8 mm wysokości podpór. Obwiednia maski wynosi 187,62 × 192,79 × 99,34 mm. Kolory PETG są w indeksie. [Montaż i taśma](comparison/przekroj-optyki-i-csi.png) · [Kontrole cyfrowe](head-delta-checks.json) · [Zapis źródeł](evidence/zrodla-repozytorium.json)

[Zatwierdzony przód Oli](reference/approved-head-front-2026-11-26.jpg) · [Skos Oli](reference/ola-cat-reference.jpg) · [Sumy SHA-256](SHA256SUMS.txt) · [Odczyt native](native-head-readback.json)
