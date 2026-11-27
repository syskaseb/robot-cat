# Głowa robota według projektu Oli

**Złożenie 01255fd7 · 655 obiektów · cyfrowy zestaw do pierwszej przymiarki.**

[FreeCAD](whole-cat26-ola-head-portrait.FCStd) · [Indeks 13 STL](head-print-index.json) · [Porównanie z Olą](comparison/wzor-i-nowa-glowa.png) · [Osiem ujęć głowy](comparison/profile-pyszczka.png) · [Osiem ujęć robota](comparison/osiem-ujec.png)

| W rzucie | Ola | CAD |
|---|---:|---:|
| Policzki 0,10–0,40 rozstawu pod oczami, kąt od pionu | 12,17 / 12,41° | 12,13 / 12,15° |
| Żuchwa 0,50–0,73 rozstawu, kąt od pionu | 45,71 / 45,99° | 45,33 / 45,35° |
| Kąt rozwarcia uszu z przodu | 71,82 / 71,28° | 70,82 / 71,07° |
| Szerokość i wysokość widocznego nosa na wprost | 0,304 / 0,195 | 0,296 / 0,198 |
| Bliższa poduszka w skosie, szerokość | 0,781 | 0,707 |
| Łuk brody w skosie, amplituda na wspólnym odcinku | 0,188 | 0,105 |

Największa różnica pełnej szerokości w 14 przekrojach przodu wynosi 1,69 mm w skali rozstawu oczu 80 mm. W skosie łuk brody jest czytelniejszy. Poduszka bliższa i łuk brody nadal odbiegają od wzoru. Dalsza wkładka ucha jest szerzej odsłonięta. Na styku nosa i maski pozostaje drobna szczelina. Analiza trafień wykazała w jej osi głębszą ścianę. Próba ukrytego zakrycia poprawiła wyłącznie wygląd na wprost. Profile i spód są rekonstrukcją z dwóch źródeł fotograficznych. [Miary i niepewność](pomiary-proporcji.json) · [Styk nosa w zbliżeniu](evidence/styk-nosa-proba-odrzucona.png) · [Przekroje żuchwy](comparison/przekroje-zuchwy.png)

## Okrągły wlot kamery

Ciemna oprawa kamery ma teraz okrągły tylny wlot i łagodne przejście w stronę bursztynowego pierścienia. Rzut osiowy całej przysłony ma średnicę około 9,05 mm. Tylny kołnierz leży za czynną powierzchnią soczewki. Oba pełne pola pozostają wolne przy marginesie modelowym 0,12 mm. W obu skosach widać rzeczywistą soczewkę. W pomiarze obu ujęć oprawa zasłania płytkę i mocowania. Nominalny luz promieniowy przy soczewce wynosi 0,27 mm. Przy przymiarce sprawdź przejście kołnierza przez soczewkę i pełne osadzenie pierścienia. [Oko z trzech stron](comparison/porownanie-oprawy-kamery.png) · [Rzut przysłony](comparison/rzut-przeslony.png) · [Przekrój z prawdziwą soczewką](comparison/przekroj-okraglej-oprawy.png)

## Przymiarka bez zasilania

1. Wsuń od przodu obie oprawy, tęczówki, nos i wkładki uszu. Zmontuj całą rzeczywistą kamerę na obu kompletach M2 wraz z ToF i wsuń nośnik od tyłu. W tym zestawie użyj **D21_Carrier.stl**.
2. Zamknij tył głowy i załóż kołnierz przy położeniu neutralnym. Sprawdź ręcznie skręt ±20° i pochylenie ±10°, pola widzenia i styk nosa. Dolne cyfrowe ograniczenie przy zachowanym kołnierzu wynosi 0,08 mm.
3. Przymierz fabryczną taśmę CSI 300 mm. Model uwzględnia 10 mm na oba końce, 290 mm wolnego odcinka i około 7 mm ślizgu w prowadnicy. Sprawdź dojście do obu złączy i swobodny przesuw w skrajnych pozach po zamknięciu.

Wszystkie 13 STL mieszczą się w polu 256 × 256 × 256 mm z rezerwą na 8 mm brimu na każdą stronę i 8 mm wysokości podpór. Obwiednia maski wynosi 185,79 × 192,79 × 104,20 mm. Kolory PETG są w indeksie. [Montaż i taśma](comparison/przekroj-optyki-i-csi.png) · [Kontrole cyfrowe](head-delta-checks.json) · [Zapis źródeł](evidence/zrodla-repozytorium.json)

[Zatwierdzony przód Oli](reference/approved-head-front-2026-11-26.jpg) · [Skos Oli](reference/ola-cat-reference.jpg) · [Sumy SHA-256](SHA256SUMS.txt) · [Odczyt native](native-head-readback.json)
