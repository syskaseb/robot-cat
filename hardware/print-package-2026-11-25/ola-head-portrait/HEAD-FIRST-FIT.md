# Głowa robota według projektu Oli

**V35b · złożenie f588ca5a · 655 obiektów · 13 STL do pierwszej przymiarki.**

[FreeCAD](whole-cat26-ola-head-portrait.FCStd) · [Indeks wydruków](head-print-index.json) · [Zdjęcia Oli i model](comparison/wzor-i-nowa-glowa.png) · [Osiem widoków głowy](comparison/profile-pyszczka.png) · [Osiem widoków robota](comparison/osiem-ujec.png)

## Policzki i dolny brzeg otworu kamery

Szeroka powierzchnia V35 prowadzi światło od opraw przez policzki do obu poduszek. Przy nosie największy obrót stycznej na milimetr w badanych przekrojach zmalał po stronie kamery z 23,1 do 3,5°, a po stronie ToF z 16,7 do 4,3°. [Porównanie V34 i V35](comparison/V34-V35-standard.png) · [Przekroje](comparison/przekroje-policzka-V35.png)

W V35b na krótkim odcinku pod kamerą płat łączy się z odsłoniętym licem przy wsuwanej wkładce. Wewnętrzny koniec nowego profilu leży 0,44 mm poza obrysem wsuwu. Po obu końcach odcinka profil przejmuje pozycję, nachylenie i krzywiznę sąsiedniej powierzchni. Przemieszczenie osiowe zmienionych wierzchołków wynosi od −0,428 do +0,246 mm. W skosie 1150 × 1080 wskazany punkt leży 2.27 mm poza rzutem wkładki. Na kolumnie 567 głębokości dla rzędów 788–792 wynoszą kolejno 46,012 → 46,087 → 46,157 → 46,225 → 46,290 mm. Krótki jasny ślad ustąpił. Widoczny podział przy czarnym pierścieniu odpowiada stykowi dwóch drukowanych części.

[Zbliżenie przed i po](comparison/slad-pod-kamera-V35b.png) · [Trzy pozy w macie](comparison/V35-V35b-mat.png) · [Światło boczne](comparison/V35-V35b-boczne.png) · [Światło standardowe](comparison/V35-V35b-standard.png)

## Montaż i weryfikacja cyfrowa

Wsuń obie wkładki od przodu i osadź pierścienie. Przed zamknięciem sprawdź oparcie, ruch i widok przez oba oczy. W modelu 168 badanych promieni trafiło w odpowiednie elementy. Sprawdzenie przyrostu materiału dało wolny tor wsuwu i zachowane pola optyki. W obszarze poprawki najmniejsza zmierzona grubość po normalnej wynosi 2.351 mm. Na całym szerszym płacie V35 poprzednie minimum pomiarowe wynosiło 1.240 mm. Próba z wydrukami pozostaje do wykonania.

Widoki pokazują rzeczywiste powierzchnie modułu Pololu 3417. Wygląd przypisano do 921 ścian modelu dostawcy. Na zamocowanej płytce obszary optyczne leżą jeden nad drugim. <https://www.pololu.com/product/3417/resources>

[Pomiary najnowszego odcinka](evidence/pomiary-V35b.json) · [Indeksy zmienionych trójkątów](evidence/zmienione-trojkaty-V35b.npz) · [Pomiary szerszej powierzchni](evidence/pomiary-V35.json) · [Sumy plików](SHA256SUMS.txt)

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
