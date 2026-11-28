# Głowa robota według projektu Oli

**Wersja V34 · złożenie 43797f91 · 655 obiektów · 13 STL do pierwszej przymiarki.**

[Złożenie FreeCAD](whole-cat26-ola-head-portrait.FCStd) · [Indeks i pozycje druku](head-print-index.json) · [Zdjęcia Oli i model](comparison/wzor-i-nowa-glowa.png) · [Osiem ujęć głowy](comparison/profile-pyszczka.png) · [Osiem ujęć robota](comparison/osiem-ujec.png)

## Części do wymiany

Względem V30 wymień maskę i wkładkę kamery. Użyj wersji obu części z tego samego indeksu. Wkładka ToF pochodzi z V30. Zaokrąglenie dolnej oprawy kamery i przyległy policzek mają wspólną prowadnicę. W osi dolnej oprawy różnica wysunięcia zmalała z 9,92 do 0,41 mm. Szew pozostaje widoczny na skosie. Po stronie ToF zachowano więcej materiału przy bocznym końcu gniazda. Tam nadal widać głębsze przejście.

Poduszki mają łagodniejszy powrót do policzków. Na obu przekrojach przez wcześniejszą ukośną fałdę krzywizna utrzymuje jeden znak. Niżej przy bocznym brzegu pozostaje słabe załamanie, wyraźniejsze od strony ToF. Przekroje przez grzbiet nosa i środkowy styk ust pokrywają się z V30 w granicach dokładności obliczeń.

[Wspólne światło i trzy pozy](comparison/twarz-V30-V34.png) · [Trzy pozy w macie](comparison/twarz-V30-V34-mat.png) · [Światło boczne](comparison/twarz-V30-V34-boczne.png) · [Przekroje połączeń](comparison/przekroje-opraw-i-poduszek.png) · [Dolny brzeg obu poduszek](comparison/dolna-krawedz-poduszek.png)

## Przymiarka i optyka

Wsuń od przodu wkładki, a następnie pierścienie. Sprawdź pełne oparcie od tyłu, swobodę wejścia i widok przez oba oczy. W cyfrowej próbie zmieniona geometria pozostawia wolną drogę montażu i oba modelowane pola optyczne. Najmniejsza zmierzona odległość na zmienionej podpartej ściance wynosi 1,53 mm. Dolna granica prześwitu względem H19 w zachowanym zakresie ruchu wynosi 1,539 mm. Działanie czujników i dopasowanie wydruków wymagają próby na sprzęcie.

Widoki i plik FreeCAD pokazują rzeczywiste powierzchnie modułu Pololu 3417. Na zamocowanej płytce obszary optyczne leżą jeden nad drugim. Kolory pochodzą z dopasowania 921 ścian modelu producenta. Dokumentacja dostawcy jest dostępna pod adresem <https://www.pololu.com/product/3417/resources>.

[Wyniki pomiarów i wsuwu](evidence/pomiary-V34.json) · [Indeksy zmienionych trójkątów FreeCAD](evidence/zmienione-trojkaty-V34.npz) · [Sumy plików](SHA256SUMS.txt)

## Prowadnice grzbietu nosa w poprzedniej rewizji V30

Przebudowana powierzchnia łączy dolne czoło, grzbiet nosa, policzki i górę poduszek wąsowych. Trzy pionowe prowadnice ograniczają nawrót profilu nad nosem. W trzech stałych przekrojach CAD, od jednej strony przez środek do drugiej, nadmiar obrotu stycznej na odcinku Z126–151 mm spadł z 83°, 42° i 121° do 27°, 10° i 34°. Wzór Oli i CAD zachowują około 41° od środka oka do końca nosa w rzucie od przodu. Pomiary przekrojów dotyczą modelu 3D.

[Korekta grzbietu w matowym świetle z obu stron](comparison/wygladzenie-twarzy-mat.png). Krótki próg nad noskiem i skos pod kamerą nadal są widoczne. W V30 wymieniono maskę. Osadzenia obu wkładek, oba pola optyczne i wewnętrzna ścianka pozostały zgodne w kontrolach cyfrowych. Pierwsza przymiarka obejmuje pełne wsunięcie wkładek i ruch głowy.

[Przekroje](comparison/przekroje-wygladzenia-twarzy.png) · [Mapa krzywizn](comparison/krzywizna-twarzy-przed-i-po.png) · [Wyniki pomiarów](evidence/wygladzenie-twarzy.json)

## Wykończenie dolnego obrysu oczu w poprzedniej rewizji

Szeroki ciemny pas zamyka się pod bursztynową obręczą. W pionowym przekroju wystawiony kołnierz wkładki kamery ma 4,47 mm szerokości w rzucie, a kołnierz czujnika 0,94 mm. W przodzie i w obu skosach matowy grafit w kolorze maski osłabia ten drugi kontur. Łączenie wkładki z policzkiem nadal widać w skosie. Plansza pokazuje test samej barwy na masce b0032e09.

Przed włożeniem elektroniki wykończ matowym grafitem widoczny kołnierz obu wkładek od bursztynowej obręczy do maski. Środek oprawy zostaje ciemny. Osłoń powierzchnie wsuwu i oparcia. Dobierz kolor i mat do próbki wydrukowanej maski.

[Porównanie trzech ujęć przed i po zmianie wykończenia](comparison/kolnierze-oczu-w-kolorze-maski.png) · [Mapa wykończenia obu wkładek](comparison/maska-malowania-wkladek-oczu.png)

## Poduszki wąsowe w poprzedniej rewizji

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

Wszystkie 13 STL mieszczą się w polu 256 × 256 × 256 mm z rezerwą na 8 mm brimu na każdą stronę i 8 mm wysokości podpór. Obwiednia maski wynosi 187,62 × 192,79 × 99,09 mm. Kolory PETG są w indeksie. [Montaż i taśma](comparison/przekroj-optyki-i-csi.png) · [Kontrole cyfrowe](head-delta-checks.json) · [Zapis źródeł](evidence/zrodla-repozytorium.json)

[Zatwierdzony przód Oli](reference/approved-head-front-2026-11-26.jpg) · [Skos Oli](reference/ola-cat-reference.jpg) · [Sumy SHA-256](SHA256SUMS.txt) · [Odczyt native](native-head-readback.json)
