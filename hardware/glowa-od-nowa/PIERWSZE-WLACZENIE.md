# Pierwsze włączenie prototypu — karta dwóch osób

Stan: procedura do wykonania, nie protokół wykonanego testu. Jedna osoba obsługuje wyłączniki, druga odczytuje i zapisuje wyniki. Nie używać tej karty jako zgody na chodzenie robota.

[Bateria, oba złącza i zdejmowany mostek — kolejność przymiarki](../print-package-2026-11-25/s0-keyless/wymiana-baterii/START_HERE.md)

1. Bez baterii, balansera i USB sprawdzić zamocowanie, polaryzację, izolację oczek i bezpieczniki według [aktualizacji Carlinga](../print-package-2026-11-25/s0-keyless/ZASILANIE.md) oraz [mapy](../print-package-2026-11-25/source/POLACZENIA.csv). BAT+ → XT60 → F0 30 A → S0 → rozdział (z POST_F0 przed S0). S0 nie zastępuje F0. Sprawdzić rozłączanie i brak zwarcia w odłączonej wiązce. Przed założeniem pokrywy wykonać [przymiarkę podstawy, tacy i tylnej osłony przy osadzonym Carlingu oraz pełny ruch ogona](../print-package-2026-11-25/s0-keyless/naroza-zadu/START_HERE.md). Po ułożeniu wiązki sprawdzić odstęp osłony LINE od E1 i MTA RR. Gdy coś nie pasuje, nie włączać.
2. Na stabilnej podporze, z odłączonymi odbiornikami, S0 i S1 wyłączone. Pierwsze zasilenie torów najlepiej wykonać z zasilacza serwisowego z ograniczeniem prądu zamiast akumulatora. Nie wpinać amperomierza równolegle do źródła. Załączyć S0 przy S1 OFF. Woltomierzem sprawdzić biegunowość i napięcie na końcu kabla Pi (W079/W080; adapter pomiarowy USB-C), nie tylko na przetwornicy. MAIN nominalnie 5,10 V. AUX nominalnie 6 V na P_AUX.2 względem GND; sprawdzić przy zasilonej odpowiedniej gałęzi, nadal bez serw. Sprawdzić, które wyjścia S1 rzeczywiście odłącza. Nie zakładać, że gasi całego robota.
3. Rozbieżna polaryzacja, nieoczekiwane napięcie, grzanie, zapach albo zadziałanie zabezpieczenia: wyłączyć i znaleźć przyczynę, nie zwiększać bezpiecznika. Odłączać źródło przed każdą zmianą połączeń.
4. Po poprawnych pomiarach uruchomić Pi przy odłączonych napędach, bez automatycznego chodu. Sprawdzić stabilny start i kamerę/ToF. Osobno uruchomić napędy z łapami nad stołem, od znanej pozycji i małego ruchu jednej osi. Osoba przy wyłączniku obserwuje wiązkę, zatrzymuje próbę przy naprężeniu, blokowaniu osi albo restarcie Pi. Próba chodzenia i nośności to osobny etap.

## Przed postawieniem na łapach

**Decyzja dla złożenia `3d4173b1`.** W nominalnej pozie na poziomym stole rzut szacowanego środka masy leży wewnątrz czterech punktów podparcia. Obciążenie najbardziej dociążonej nogi pozostaje do zmierzenia. Głowa i ogon są w położeniu neutralnym.

| Wielkość | Wynik i podstawa |
|---|---|
| Masa druków | 57 STL zgodnych z SHA w spisie, 77 sztuk z nogami. Pełny PETG przy 1,27 g/cm³ daje 2,211 kg. Scenariusz dolny 1,468 kg przy 90% pełnej masy maski, potylicy, tylnej osłony, przedniej dolnej osłony i drzwi baterii oraz 55% pozostałych części. To założenia o masie wydruku, bez pomiaru egzemplarza. |
| Masa całego kota | **3,32–4,80 kg**. Zachowany budżet wyposażenia 1,853–2,593 kg obejmuje 12 ST po robocze 69 g, 3 MG po 13,8 g, jeden pakiet GEA223S30X6GT 174 g, bazę i metal 180–400 g, płytki z chłodzeniem i audio 180–350 g oraz ochronę i wiązki 450–800 g. |
| Punkty styku w CAD | X rośnie ku ogonowi. Przednie łapy mają X = −130,49 mm, tylne +120,31 mm, obie pary Y = ±77,57 mm przy Z ≈ −168,32 mm. Prostokąt styku ma **250,80 × 155,13 mm**. Przebieg krawędzi czterech stóp i 12 tarcz serw zgadza się w próbkach z wcześniejszą geometrią WAVEGO. |
| Środek masy i margines | Dla środków przedziałów mas (4,06 kg) szacunek XYZ wynosi **(−1, +6, +83) mm**, ok. 251 mm nad stołem. Do linii przednich łap jest 129 mm, do tylnych 122 mm, do bliższej bocznej **72 mm**. |

Masy STL przypisano do środków brył w pozycji montażowej. Bateria ma środek geometryczny (+41, +38, +63) mm. Dla ST przyjęto położenia 12 silników wewnętrznych, dla MG środki modeli. Środki grup baza/metal, elektronika i wiązka oszacowano odpowiednio z ramy, położeń modułów i punktów rozdziału na (+21, 0, +19), (+21, +30, +141) i (+35, +19, +119) mm. Przesunięcie środka każdej z tych trzech grup o ±60/35/40 mm w X/Y/Z, wraz ze zmianami mas w podanych zakresach, daje X od −29 do +32 mm, Y od −6 do +22 mm i najmniejszy margines ok. 56 mm. To próba wrażliwości na rozmieszczenie wyposażenia. [Aktualny spis STL](DRUK-PRZYMIARKA.csv) · [Złożenie](../print-package-2026-11-25/s0-keyless/naroza-zadu/Zad-zwezony.FCStd) · [Budżet części kupnych](../print-package-2026-11-25/reference19I/source-README.md)

**Granica obciążenia.** Ramiona pionowego nacisku względem kolejnych osi każdej nogi wynoszą 6,16 / 2,58 / **7,51 cm**. Dla odczytu jednej wagi `R` w kg składowa momentu od podłoża na trzeciej osi wynosi `7,51 × R` kgf·cm. W scenariuszu 4,06 kg para po stronie +Y przenosi 2,19 kg. Na mocniej obciążoną z tych dwóch łap przypada co najmniej 1,09 kg, czyli ok. 8,2 kgf·cm od podłoża na trzeciej osi. Cztery naciski nie wynikają jednoznacznie z położenia środka masy. Producent podaje dla ST3215 SKU 22414 **10 kgf·cm znamionowo przy 12 V**, a 30 kgf·cm przy zatrzymanym wale. **1,33 kg na jednej łapie** wyczerpuje 10 kgf·cm od samej pionowej reakcji. Rzeczywisty moment obejmuje także ciężar członów i siły poziome. Na pakiecie 3S napięcie znamionowe wynosi 11,1 V i spada pod obciążeniem. Próg 1,33 kg służy do zatrzymania próby, a niższy odczyt sam nie potwierdza zapasu przy danym napięciu ani temperaturze. [Geometria osi i stóp](../cad/studies/whole-cat-packaging/cp2/open-prototype/feline-enclosure/day16-whole-power-entry-and-full-CSI/rough-mass-readonly/rough-mass-and-leg-levers.json) · [Dane producenta ST3215](https://docs.waveshare.com/ST3215_Servo)

1. Zważyć zamknięty egzemplarz z osadzoną, odłączoną baterią i pełną wiązką. Przygotować cztery wytarowane wagi na jednym poziomie i podporę przechwytującą tułów.
2. Po próbie osi na podporze z pkt 4 stopniowo przenosić ciężar na łapy w nominalnym rozstawie. Zapisać cztery naciski z położeniami łap oraz napięcie magistrali przy serwie pod obciążeniem. Jeśli łapa traci kontakt, nacisk dochodzi do 1,33 kg, oś ustępuje lub się grzeje, ponownie podeprzeć tułów. Pełne obciążenie łap potwierdza suma wskazań zgodna z osobno zważoną masą w granicach dokładności wag.
3. Dla pełnego podparcia obliczyć X i Y środka jako średnie współrzędnych łap ważone ich naciskami. Zapisać najmniejszą odległość do krawędzi między sąsiednimi punktami styku. Pomiar kwalifikuje wyłącznie badaną pozycję statyczną.

| Zapis z egzemplarza | Wynik |
|---|---|
| Izolacja LINE/E1, F0, ciągłość i działanie S0/S1 | nie sprawdzono |
| MAIN na wtyku Pi / polaryzacja | nie zmierzono |
| AUX na P_AUX / polaryzacja | nie zmierzono |
| Start Pi / pierwszy ruch na podporze | nie wykonano |
| Masa z baterią / cztery naciski (położenia łap) / margines XY / napięcie ST pod obciążeniem | nie zmierzono |
