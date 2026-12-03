# Montaż szyi na głowie Kopuła · iteracja 24

[Cały kot w FreeCAD](Glowa-Oli-Szyja.FCStd) · [Komplet dziewięciu STL i macierze na stół](komplet.json) · [Scalony spis do przymiarki](../../DRUK-PRZYMIARKA.csv) · [Przekroje montażowe](montaz-szyi.png) · [Odczyty ruchu i wsuwu](montaz.json)

Do pierwszej przymiarki wymienić **Oslona_Yaw** oraz **Kolnierz_staly** z iteracji 23. W katalogu [STL](STL/) są również pozostałe siedem części głowy. Ich pliki są bajtowo identyczne z drukami Kopuły. Zamienników druków korpusu lub mechanizmu jest **zero**. Pozostają dotychczasowe H19, dolna osłona D24, siodło D19D, pokrywa E19, adapter, oba serwa oraz fabryczne złącza. Gniazdo HP jest częścią tulei. Do montażu dochodzą trzy opaski.

## Kolejność pierwszej przymiarki bez zasilania

1. Ustawić szyję w pozycji neutralnej. Na ramie pozostają siodło yaw z serwem pitch i pełnymi śrubami, dolna osłona D24, uchwyt POST, pokrywa E19 i dotyk TTP223. Zapewnić dostęp od góry przed osadzeniem jarzma z głową i założeniem stałego kołnierza.
2. Przy otwartej tulei przeciągnąć język opaski przez okno 4,2 × 1,5 mm pod gniazdem. Połączyć fabryczne wtyki HP. Wprowadzić parę od tyłu (+X) **4 mm powyżej** położenia końcowego, a następnie opuścić między ograniczniki. Najmniejszy odstęp na tych odcinkach wyniósł odpowiednio 0,35 i 0,15 mm. Główkę opaski ułożyć nad wtykiem, bliżej osi robota. Sprawdzona obwiednia ma 6,5 × 6,5 × 5 mm, język 3,6 × 1,2 mm. Od +X jest 20 mm prostego dojścia dla końcówki 4 × 3 mm. Odciążyć obudowę wtyku i pozostawić oba wyjścia przewodów swobodne.
3. Opuścić tuleję na dwa ramiona oryginalnego siodła. Dwa mostki opierają się na ramionach przy Y = −40 oraz +25 mm. Przełożyć opaski przez poprzeczne kanały nad każdym ramieniem i zamknąć pętlę pod ramieniem. Dla tych dwóch opasek sprawdzono język 3,2 × 1,06 mm i główkę w obwiedni 4,34 × 5,6 × 4,9 mm. Sprawdzić docisk, kołysanie i próbę uniesienia tulei przed założeniem kołnierza. Obciążenie pochylanej głowy przechodzi przez dotychczasowe jarzmo i łożyskowanie.
4. Ułożyć przewody, po czym nasunąć stały kołnierz od góry. Cztery języki wchodzą w dotychczasowe gniazda D24 po obu stronach, przy X = −77 i −27,5 mm. W ostatnich 6 mm wsuwu ustępują ku osi robota. W próbkach co 0,25 mm potrzebne było do 0,50 i 0,20 mm odchylenia. Po dociśnięciu sprawdzić powrót wszystkich języków, odporność na uniesienie i brak pękania. Sprawdzona cyfrowo obwiednia wsuwu poza czterema zatrzaskami jest wolna. Sprężystość druku wymaga próby.
5. Osadzić zespół pochylany i domknąć głowę zgodnie z [kolejnością Kopuły](../23-kopula-potylicy/README.md). Ręcznie przeprowadzić złożenie przez oba skrajne skręty i pochylenia. Sprawdzić ślady ocierania przy H19 oraz na zakładce z potylicą, docisk opasek, luz obu wiązek i wejście taśmy do kamery.

## Ruch i jakość siatek

Yaw obraca tuleję, złącze HP i **korpus** serwa pitch wokół osi Z przez (−130, 0, 127) mm. Pitch obraca siedem druków głowy wokół osi Y przez (−159, 0, 121) mm w obracającym się układzie yaw. Przebadano pełne bryły z odczytu złożenia, z podziałem przedziałów kąta według maksymalnego przemieszczenia punktu. Wyniki w tabeli to najbliższe **próbki**. Dodatnie dolne oszacowania dla całych przedziałów podaje plik z pomiarami.

| Interfejs | Kopuła | Iteracja 24 |
|---|---|---|
| Tuleja i H19 przy skręcie | 212,33 mm³ przecięcia przy −10° | 0,40 mm odstępu w próbce przy −20° |
| Złącze HP i stały uchwyt POST | 84,26 mm³ przecięcia w neutralnej | Złącze ponad uchwytem w zakresie ±20° |
| Potylica i stały kołnierz | Zakładka do przymiarki | Około 1,01 mm w próbce przy −20° yaw, +10° pitch |
| Kołnierz, samoprzecięcia w tym samym liczniku MeshLib | 62 pary w natywie, 75 w wydanym STL | 0 par w obu |
| Tuleja i kołnierz po opuszczeniu | Wsuw na H19 zablokowany | Dodatni odstęp podczas wsuwu, najmniejsza próbka około 0,23 mm |

Dodatkowy test pionowego graniastosłupa obejmującego całą nakrętkę z obustronnym naddatkiem 0,25 mm dał 0 mm³ przecięcia z tuleją. Każdy z dziewięciu STL sprawdzono względem siatki po otwarciu finalnego FCStd i po obrocie na stół. Rezerwa gabarytowa do kontroli stołu 256 mm wynosi łącznie 16 mm w X i Y oraz 8 mm w Z.

## Przewody HP i wspólne przejście przy szyi

Środek pełnej pary **BR_FLANK_HP_PAIR** znajduje się w (−111, −45, 177) mm. Środki wyjść wypadają w (−126, −45, 177) mm dla MG92B i (−96, −45, 177) mm dla osobnego JR. Kierunki wynikają z obróconego o 180° obiektu fabrycznej pary. Wymiary obwiedni pary wynoszą 30 × 14 × 10 mm. Główka, język i pierwszy odcinek obu wiązek zostały sprawdzone wobec całych sztywnych sąsiadów.

- **MG92B 250 mm** biegnie od korpusu serwa do gniazda na tej samej stronie yaw. Przy wtyku wypuścić przewód w kierunku −X. W przymiarce ułożyć nadmiar po stronie siodła, tak aby przewód nie przechodził przez zawias pitch. Historyczne rozliczenie jednostki obejmowało 11,45 mm przy serwie, 15 mm zakończenia i 223,55 mm odcinka swobodnego. Zapas rzeczywistego przewodu zmierzyć po ułożeniu całej jednostki.
- **JR 300 mm** wychodzi ku +X i przechodzi z yaw na nieruchomy korpus. Miarą manewru jest odcinek od płaszczyzny wyjścia do wspólnego punktu na nieruchomej stronie (−48, −51, 148) mm. W pięciu położeniach yaw mierzył 57,5–74,7 mm. Ten punkt wyznacza przekrój kontrolny. Zachować wybrane zakończenia jednostki i sprawdzić dalsze dojście do instalacji HP. Przy obu krańcach zmierzyć, ile przewodu można jeszcze przesunąć bez ciągnięcia za wtyk. Wartość fizycznego zapasu pozostaje otwarta.
- **Wspólne przejście JR i czterech EXT** sprawdzono tam, gdzie ilustracyjne osie przewodów zbliżają się do siebie. Przy +20° yaw i +10° pitch stacja wynosi w przybliżeniu (−58,1, −40,8, 159,1) mm. Wolny promień do sztywnej tulei wynosi co najmniej 7,61 mm, do modelowanej taśmy CSI co najmniej 8 mm. Mieści się tam walec Ø9 × 10 mm. Cztery koszulki Ø2,1 mm w dwóch rzędach i płaski JR 3,5 × 1,8 mm mieszczą się obok siebie w przekroju 6,8 × 4,5 mm przy szczelinie 0,5 mm. W dziewięciu pozach obwiednie CSI i EXT omijają nowe gniazdo, opaskę i sztywne części zmienionego przejścia. Wcześniejszy model nieruchomych odcinków EXT wskazywał przecięcia przy adapterze F0 i pokrywie. Przed zamknięciem poprowadzić tam rzeczywiste żyły w wolnym korytarzu i sprawdzić oba końce. Poza mierzoną stacją ułożenie, tarcie, promienie gięcia, zapas na nieruchomym odcinku i brak nacisku na CSI sprawdzić na fizycznie zapiętym komplecie. [Przekrój i miejsce na wiązki](montaz-szyi.png)

## Masa i odbiór napędu

Siedem pochylanych druków ma przy pełnym PETG 1,27 g/cm³ **438,1 g** i środek masy (−218,13, 1,22, 186,78) mm. Moment grawitacyjny samych druków wynosi około **2,59 kgf·cm poziomo i 3,05 kgf·cm przy −10°**. Obie zmienione osłony oraz opaski należą do grupy stałej lub yaw. Przy przymiarce zważyć **kompletną** część pochylaną z kamerą, ToF, przewodami i śrubami oraz zmierzyć ramię środka masy względem osi pitch. TowerPro podaje 3,5 kgf·cm przy 6 V dla zatrzymanego MG92B. Nośność ciągła, tarcie, nagrzewanie i zapas podczas ruchu pozostają do potwierdzenia na egzemplarzu. [Specyfikacja MG92B](https://towerpro.com.tw/?product=mg92b)

[Sumy kontrolne pakietu](SHA256SUMS.txt)
