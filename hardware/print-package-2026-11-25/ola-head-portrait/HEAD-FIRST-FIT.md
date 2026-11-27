# Głowa robota według projektu Oli

**Złożenie 1478e6ed · 655 obiektów · cyfrowy zestaw do pierwszej przymiarki.**

[FreeCAD](whole-cat26-ola-head-portrait.FCStd) · [Indeks 13 STL](head-print-index.json) · [Porównanie pyszczka z Olą](comparison/wzor-i-nowa-glowa.png) · [Osiem ujęć głowy](comparison/profile-pyszczka.png) · [Osiem ujęć robota](comparison/osiem-ujec.png)

Nos ma jeden obły grzbiet i dwa płytsze boczne zawinięcia. Górna krawędź wyprzedza czubek o 1,81 mm, czyli o 6,54° od pionu. Oszacowanie z obu zdjęć Oli daje około 6–11°. W rzeczywistym profilu przejście maski w wymienny nos ma uskok 0,14 mm wobec wcześniejszych 0,34 mm. W najbliższym otoczeniu styku zakres zmiany kierunku stycznej spadł z 57° do 21°. Kołek i jego gniazdo są 6 mm głębiej niż w wyjściowym wariancie tej korekty.

| Pomiar w rzucie | Wzór Oli | Ten model |
|---|---:|---:|
| Szerokość nosa do wysokości na wprost | 1,43 | 1,47 |
| Szerokość w połowie wysokości na wprost względem maksymalnej | 93% | 91% |
| Kąt dolnych boków na wprost od pionu | 46° | 45° |
| Szerokość w połowie wysokości na skosie względem maksymalnej | 88% | 88% |
| Kąt dolnych boków na skosie od pionu | 52° | 39° |
| Kąt od dołu poduszki do środkowego styku na wprost | 23,8° i 23,3° | 23,1° i 22,6° |

Na skosie dolna końcówka nosa pozostaje bardziej spiczasta. Poduszki czytają się osobno, z lekkim refleksem na środku cofniętej brody w standardowym świetle. Zmierzone minimum maski pół milimetra od krawędzi wynosi 1,74 mm. Sama zwężająca się krawędź brązowej wkładki jest cienka, więc sprawdź jej wydruk i osadzenie. Minimalny sprawdzony luz osiowy wsuwania wynosi 0,135 mm. Oba pola optyczne są wolne w CAD. [Wykres proporcji oraz profilu](comparison/proporcje-nosa.png) · [Styk nosa przed i po](comparison/styk-nosa-profile.png)


[Porównanie wymiarów i kątów](pomiary-proporcji.json) · [Kontrole zmienionej powierzchni](evidence/pyszczek-27-kontrole.json) · [Przekroje i próbki grubości](evidence/pyszczek-27-przekroje.json)

Przód i skos są porównane w skali rozstawu oczu. Widoki profilu i spodu pokazują rekonstrukcję z dwóch zdjęć. Wcześniejsze przekroje żuchwy i próba maskowania szczeliny pozostają materiałem porównawczym dla bazy.

Dwa dopasowania po oczach dały na skosie około 7–9 px różnicy całego obrysu nosa i około 1,8 px po wyrównaniu środka. Położenie czubka względem oczu jest mniej pewne od zmierzonych proporcji obrysu. Niezależny odczyt granicy materiału daje dolny kąt około 43–45° z przodu i 39° w skosie. Wzór to około 46° i 52° w tych rzutach. Brak bocznego zdjęcia Oli ogranicza ocenę całego pochylenia w przestrzeni.

Próbkowanie widocznej powierzchni po odbiciu względem osi nosa dało różnicę głębokości do 0,018 mm w 95% wspólnych punktów. Największa próbka różnicy wyniosła 0,091 mm.

Gęstszy pomiar w ostatniej próbie objął środek brody i znalazł miejscową grubość 1,32 mm w wybranej masce. Próba jej dodatkowego wygładzenia dała mocniej skupiony refleks z przodu. Zostawiono gładsze w odbiorze przejście do dwóch poduszek. Przed pełnym montażem sprawdź na wydruku sztywność środka brody i osadzenie brązowej wkładki.

## Okrągły wlot kamery

Ciemna oprawa kamery ma teraz okrągły tylny wlot i łagodne przejście w stronę bursztynowego pierścienia. Rzut osiowy całej przysłony ma średnicę około 9,05 mm. Tylny kołnierz leży za czynną powierzchnią soczewki. Oba pełne pola pozostają wolne przy marginesie modelowym 0,12 mm. W obu skosach widać rzeczywistą soczewkę. W pomiarze obu ujęć oprawa zasłania płytkę i mocowania. Nominalny luz promieniowy przy soczewce wynosi 0,27 mm. Przy przymiarce sprawdź przejście kołnierza przez soczewkę i pełne osadzenie pierścienia. [Oko z trzech stron](comparison/porownanie-oprawy-kamery.png) · [Rzut przysłony](comparison/rzut-przeslony.png) · [Przekrój z prawdziwą soczewką](comparison/przekroj-okraglej-oprawy.png)

## Przymiarka bez zasilania

1. Wsuń od przodu obie oprawy, tęczówki, nos i wkładki uszu. Zmontuj całą rzeczywistą kamerę na obu kompletach M2 wraz z ToF i wsuń nośnik od tyłu. W tym zestawie użyj **D21_Carrier.stl**.
2. Zamknij tył głowy i załóż kołnierz przy położeniu neutralnym. Sprawdź ręcznie skręt ±20° i pochylenie ±10°, pola widzenia i styk nosa. Dolne cyfrowe ograniczenie przy zachowanym kołnierzu wynosi 0,08 mm.
3. Przymierz fabryczną taśmę CSI 300 mm. Model uwzględnia 10 mm na oba końce, 290 mm wolnego odcinka i około 7 mm ślizgu w prowadnicy. Sprawdź dojście do obu złączy i swobodny przesuw w skrajnych pozach po zamknięciu.

Wszystkie 13 STL mieszczą się w polu 256 × 256 × 256 mm z rezerwą na 8 mm brimu na każdą stronę i 8 mm wysokości podpór. Obwiednia maski wynosi 185,79 × 192,79 × 99,34 mm. Kolory PETG są w indeksie. [Montaż i taśma](comparison/przekroj-optyki-i-csi.png) · [Kontrole cyfrowe](head-delta-checks.json) · [Zapis źródeł](evidence/zrodla-repozytorium.json)

[Zatwierdzony przód Oli](reference/approved-head-front-2026-11-26.jpg) · [Skos Oli](reference/ola-cat-reference.jpg) · [Sumy SHA-256](SHA256SUMS.txt) · [Odczyt native](native-head-readback.json)
