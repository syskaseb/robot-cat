# Głowa robota według projektu Oli

**Złożenie 9f88f007 · 655 obiektów · cyfrowy zestaw do pierwszej przymiarki.**

[FreeCAD](whole-cat26-ola-head-portrait.FCStd) · [Indeks 13 STL](head-print-index.json) · [Porównanie z Olą](comparison/wzor-i-nowa-glowa.png) · [Osiem ujęć głowy](comparison/profile-pyszczka.png) · [Osiem ujęć robota](comparison/osiem-ujec.png)

Pod obiema poduszkami pyszczka widać linię zamknięcia. Zaraz za nią dolna część cofa się miejscowo o 1,85 mm. Nadal jest jednym wydrukiem z maską. Efekt widać również w neutralnym macie. U Oli krawędź żuchwy ma mocniejszy kontrast. [Linia zamknięcia przed i po](comparison/linia-zamkniecia-przed-i-po.png)

W osobnej wkładce nosa zagłębienia dostały ciągły brązowy brzeg. W skosie środek bliższego jest teraz około 4,7 px od widocznej krawędzi, wcześniej 1,6 px. W szerokim odczycie najwęższy widoczny pas ma około 1,4 px. Z przodu oba środki są głębiej wewnątrz obrysu niż u Oli. [Zbliżenia nosa z trzech stron](comparison/nosek-zblizenia.png) · [Zagłębienia i pas brązowego materiału](comparison/nosek-pas-materialu.png)

Oba wydruki pozostają zamkniętymi siatkami. Za ślepymi zagłębieniami pozostaje około 4,0 mm materiału po osi. Najcieńsza próbka maski przy brodzie ma 2,14 mm, a przy policzku 1,20 mm. Minimalny cyfrowy luz wsuwania nosa to 0,135 mm. Oba pola optyczne zostały sprawdzone. Po korekcie rantu pełny test siatki nosa potwierdził zero przecinających się par trójkątów. Po wydruku sprawdź osadzenie wkładki.


[Pomiary na aktualnej powierzchni](evidence/finalna-zuchwa-i-nosek.json) · [Pomiary poprzedniego grzbietu](pomiary-proporcji.json) · [Porównanie poprzedniej korekty bocznego styku](comparison/styk-nosa-profile.png)

## Okrągły wlot kamery

Ciemna oprawa kamery ma teraz okrągły tylny wlot i łagodne przejście w stronę bursztynowego pierścienia. Rzut osiowy całej przysłony ma średnicę około 9,05 mm. Tylny kołnierz leży za czynną powierzchnią soczewki. Oba pełne pola pozostają wolne przy marginesie modelowym 0,12 mm. W obu skosach widać rzeczywistą soczewkę. W pomiarze obu ujęć oprawa zasłania płytkę i mocowania. Nominalny luz promieniowy przy soczewce wynosi 0,27 mm. Przy przymiarce sprawdź przejście kołnierza przez soczewkę i pełne osadzenie pierścienia. [Oko z trzech stron](comparison/porownanie-oprawy-kamery.png) · [Rzut przysłony](comparison/rzut-przeslony.png) · [Przekrój z prawdziwą soczewką](comparison/przekroj-okraglej-oprawy.png)

## Przymiarka bez zasilania

1. Wsuń od przodu obie oprawy, tęczówki, nos i wkładki uszu. Zmontuj całą rzeczywistą kamerę na obu kompletach M2 wraz z ToF i wsuń nośnik od tyłu. W tym zestawie użyj **D21_Carrier.stl**.
2. Zamknij tył głowy i załóż kołnierz przy położeniu neutralnym. Sprawdź ręcznie skręt ±20° i pochylenie ±10°, pola widzenia i styk nosa. Dolne cyfrowe ograniczenie przy zachowanym kołnierzu wynosi 0,08 mm.
3. Przymierz fabryczną taśmę CSI 300 mm. Model uwzględnia 10 mm na oba końce, 290 mm wolnego odcinka i około 7 mm ślizgu w prowadnicy. Sprawdź dojście do obu złączy i swobodny przesuw w skrajnych pozach po zamknięciu.

Wszystkie 13 STL mieszczą się w polu 256 × 256 × 256 mm z rezerwą na 8 mm brimu na każdą stronę i 8 mm wysokości podpór. Obwiednia maski wynosi 185,79 × 192,79 × 99,34 mm. Kolory PETG są w indeksie. [Montaż i taśma](comparison/przekroj-optyki-i-csi.png) · [Kontrole cyfrowe](head-delta-checks.json) · [Zapis źródeł](evidence/zrodla-repozytorium.json)

[Zatwierdzony przód Oli](reference/approved-head-front-2026-11-26.jpg) · [Skos Oli](reference/ola-cat-reference.jpg) · [Sumy SHA-256](SHA256SUMS.txt) · [Odczyt native](native-head-readback.json)
