# Zamknięcie tyłu przy zamontowanym ogonie

Do przymiarki użyć razem **nowej podstawy, tylnej tacy serwisowej i tylnej osłony**, po jednej sztuce. Aktualne trzy wiersze mają katalog `zamkniecie-tylu/STL`. W tej wersji Carling można przykręcić przed osadzeniem tacy. Oba osłonięte końce, przewody wyłącznika i cały lutowany zespół PCA–E1 mogą pozostać na swoich stanowiskach.

[Spis druków](../../../glowa-od-nowa/DRUK-PRZYMIARKA.csv) · [Złożenie FreeCAD](Zamkniecie-tylu.FCStd) · [Przekroje wydruków](Przekroje-tylu.png) · [Odbiór z pozycjami i pomiarami](odbior.json) · [Sumy plików](SHA256SUMS)

## Kolejność przymiarki bez zasilania

1. Odłączyć baterię, balanser i USB. Zostawić otwarte górne pokłady, drzwi baterii i mostek. Osadzić na podstawie napęd ogona z orczykiem, sworzniem i łożyskowaniem. Przytrzymać ogon w **−15° wokół Y**. W tej pozycji koniec ogona jest uniesiony. W układzie CAD +X wskazuje ogon, +Z górę, a oś obrotu ogona przechodzi przez (140, 0, 130) mm.
2. Przy otwartym korpusie osadzić Carling na obu podporach, z pełnymi zakończeniami LINE i LOAD, obiema podkładkami i śrubami panelowymi. Następnie zamontować cały zespół PCA–E1 i ułożyć W076 oraz W066. Wymiary śrub i zacisków podaje wcześniejsza instrukcja. W tym zestawie pomija się jej tymczasową pozycję S0 i poprzednią próbę starej tacy. [Mocowanie i zakończenia Carlinga](../mounted-e1/START_HERE.md)
3. Monitor i trudno dostępne mocowania BUS można obsadzić na zdjętej tacy. Dla kontroli przejścia uwzględniono również głośnik, jego sąsiedztwo i pełne śruby. Przedni pokład z czujnikiem dotyku założyć później. Odsunąć luźne końce od dwóch dolnych gniazd. Jedna osoba prowadzi tacę, druga podtrzymuje przewody. Złącze ogona z odczepem można przytrzymać po stronie −Y poza krawędzią tacy i ułożyć po jej osadzeniu.
4. Wprowadzać tacę **od góry i od strony ogona**, według tabeli. Nad napędem pochylić ją maksymalnie o 16° wokół Y, co unosi przód tacy. Ostatnie 20 mm opuścić pionowo. Dolną krawędź półki osadzić równocześnie w obu gniazdach U. Po stronie −Y gniazdo jest przy Y = −53 mm, po stronie +Y przy Y = +23 mm. Prawy koniec półki omija płytkę i osłonę zacisku. Nie dociągać niedosadzonej tacy osłoną.
5. Przy otwartym dachu osadzić pełną parę ogonowego JR na jej płaskiej półce. Prowadzić odczep bez naprężania lutu, z wolnym pierwszym odcinkiem przewodu. Rezystor wchodzi na podparcie **po swojej osi** od strony +X/+Y. W sprawdzonym ruchu początek wsuwu wypada 10 mm dalej w X i 12,5 mm dalej w Y od miejsca osadzenia. W tym momencie korpus złącza jest jeszcze około 16 mm nad swoim miejscem. Po ułożeniu rezystora sprowadzić złącze nad półkę i opuścić ostatnie 11,5 mm pionowo. Zamknąć uchwyty na izolacji, z dala od okien odczepów. Pozycje obu sztywnych elementów są w sekcji `harness` odbioru. Ułożyć pozostałe wiązki i oprawy, założyć przedni pokład i przednią osłonę. Podczas pierwszej przymiarki bateria pozostaje odłączona.
6. Tylną osłonę nasunąć bez obrotu. Kolejne przesunięcia (X, Z) względem pozycji zamkniętej w mm wynoszą **(60,224) → (60,180) → (48,140) → (34,85) → (12,35) → (0,12) → (0,6) → (0,0)**. Na ostatnich 6 mm wprowadzić cztery boczne języczki do gniazd. Po osadzeniu każdy opiera się na stopie. Dwa wewnętrzne ograniczniki nad półką pozostawiają 0,55 mm unoszenia tacy przy prowadzeniu wysokim na 2,65 mm.
7. Do otwarcia służą cztery boczne okienka przy X = 48 i 172 mm. Naciskać języczki ku środkowi przez okienka, po obu stronach, i równo podtrzymywać osłonę. W modelu prosta końcówka 2 × 0,9 mm dochodzi do każdego języczka przez otwór 3,4 × 1,88 mm. Jeśli trzeba, druga osoba przytrzymuje już zwolnioną stronę. Po pierwszym zamknięciu sprawdzić ręcznie osadzenie, zwalnianie i oba krańce ruchu ogona przy luźnej wiązce.

### Wprowadzenie tacy nad zamontowanym ogonem

Przesunięcia są względem osadzonej tacy. Obrót wykonywać wokół osi równoległej do Y, przez punkt (197, 0, 59) mm na wysokości dolnej półki, następnie zastosować przesunięcie. Sąsiednie pozycje łączyć płynnie. Przy zdejmowaniu odwrócić kolejność, uprzednio uwalniając wiązki.

| X [mm] | Z [mm] | Pochylenie [°] |
|---:|---:|---:|
| 71 | 224 | 0 |
| 71 | 175 | 0 |
| 54 | 135 | 8 |
| 43 | 120 | 9 |
| 34 | 110 | 12 |
| 25 | 100 | 16 |
| 13 | 80 | 16 |
| 3 | 67 | 16 |
| 0 | 62 | 16 |
| 0 | 54 | 12 |
| 0 | 45 | 6 |
| 0 | 35 | 6 |
| 0 | 20 | 0 |
| 0 | 0 | 0 |

## Wynik cyfrowy

| Para w pozycji zamkniętej | Poprzednie druki [mm³] | Nowe FCStd [mm³] | Nowe druki [mm³] |
|---|---:|---:|---:|
| Taca / podstawa | 2779,69 | 0 | 0,000079 |
| Taca / osłona | 4514,46 | 0 | 0 |
| Podstawa / osłona | 55,25 | 0 | 0,000055 |

STL porównano po cofnięciu przesunięcia na stół. Powtórzenie pomiaru źródła po dodatkowym zapisie współrzędnych STL daje 2779,70 mm³. Drobne wartości na gotowych wydrukach wypadają na powierzchniach styku. W ponownie otwartym FCStd są 644 obiekty. Zmieniły się trzy bryły, każda jest pojedyncza i poprawna. Po ponownym odczycie wszystkie trzy druki są zamknięte, spójnie zorientowane i mają zero wykrytych par samoprzecięć.

Na drodze ponad gniazdami najmniejszy próbkowany odstęp tacy wyniósł **0,46 mm**, a osłony przed wejściem języczków **0,34 mm**. Dolne granice dla całych odcinków wynoszą odpowiednio **0,13 i 0,12 mm**. Osadzenie na stopach i ruch języczków sprawdzono oddzielnie. Przy ugięciu końców o 1,42 mm obwiednia czterech języczków przechodzi przez gniazda. Po wyprostowaniu próba sztywnego podniesienia o 1,3 mm trafia we wszystkie cztery zaczepy. Ten wynik sprawdza tor i zazębienie, a siłę, odkształcenie i trwałość języczków określi przymiarka wydruków.

Dla ogona z jego ruchomą stalą w zakresie **−15° do +15°** najmniejszy próbkowany odstęp wyniósł **1,23 mm do tacy** i **1,89 mm do osłony**. Dolna granica odstępu od całej trójki druków w ciągłym ruchu wynosi **0,66 mm**. W zamknięciu przewody W066 i W076 mają do tacy odpowiednio 8,44 i 2,92 mm. Wybranie obok śruby PCA daje 0,60 mm. Przy monitorze pozostały oba oparcia M2, a nowa odnoga daje 0,45 mm do przestrzeni zajętej przez moduł.

**Do przymiarki** pozostają tolerancje wydruku, rzeczywiste ugięcie zatrzasków, luźne prowadzenie obu przewodów ogona i miejsce na dostarczoną oprawę MTA RR przy stali BUS. W modelu obok aktualnej oprawy istnieje starsza rezerwa `NIGHT_MTA0100335_UNKNOWN_3`, która zachodzi na śrubę BUS o 0,22 mm³. Na półce rezystora i przy podkładce monitora pozostały źródłowe styki siatek poniżej 0,003 mm³. Przyjąć luz przewodów i siłę zamykania dopiero po ręcznej przymiarce z pełnymi końcami. Odbiór dotyczy tylnego zamknięcia.
