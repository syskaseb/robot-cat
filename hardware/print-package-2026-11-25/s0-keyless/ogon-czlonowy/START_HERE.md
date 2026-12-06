# Ogon członowy Mruczka

[Cały kot w FreeCAD](Mruczek-ogon-czlonowy.FCStd) · [Bok](Ogon-bok.png) · [Tylny skos](Ogon-skos.png) · [Zbliżenie przegubów](Przeguby.png) · [Ruch](Ruch.gif) · [Aktualny spis do druku](../../../glowa-od-nowa/DRUK-PRZYMIARKA.csv)

MG92B obraca nasadę wokół dotychczasowej osi Y. Długie cięgło łączy nieruchomy punkt G pokrywy łożyska z punktem C środkowego członu. Drugie łączy punkt D nasady z punktem E końcówki. Zmiana TY wymusza oba kąty. Środkowa korba leży w bocznej wnęce. Z zewnątrz widać linie podziału, podkładki i część cięgła.

| TY w CAD | Nasada względem zera | Środek względem nasady¹ | Końcówka względem środka¹ | Moment od ciężaru na TY |
|---:|---:|---:|---:|---:|
| −15° | +15° | +25,75° | +22,19° | 0,232 kgf·cm |
| 0° | 0° | 0° | 0° | 0,415 kgf·cm |
| +15° | −15° | −23,35° | −15,22° | 0,483 kgf·cm |

¹ Zmiana kąta od neutralnego wygięcia, znak dodatni ku górze w rzucie XZ. Rozstawy osi cięgieł wynoszą 117,27 i 48,26 mm. Żeby przestawić cały model, otwórz FCStd, pozostaw obok `odbior.json` i wykonaj w FreeCAD [makro położenia TY](Polozenie-TY.FCMacro). Jedna wartość w stopniach ustawia człony, cięgła i ich rzeczywiste mocowania.

## Montaż bez zasilania

1. Przygotuj po jednym z [sześciu druków](STL/), sześć śrub M2×8 z łbem do Ø4 × 1,9 mm i sześć płaskich podkładek Ø2,2 × 7 × 0,5 mm. Nasada zastępuje cały sztywny ogon. Pokrywa z punktem G zastępuje poprzednią pokrywę zewnętrznej bieżni. Pozostają dotychczasowe serwo, orczyk, klucz, zabezpieczenie poprzeczne i łożyskowanie.
2. Przygotuj gwint M2 w otworach prowadzących Ø1,65 mm sześciu czopów. Każda podkładka dociska czoło czopa i zatrzymuje człon osiowo. Po dokręceniu pozostaje nominalnie 0,35 mm luzu osiowego. Sprawdź każdy przegub ręcznie przed połączeniem obu cięgieł. Zaznacz neutral na podpartej nasadzie według [instrukcji TY](../../../glowa-od-nowa/PIERWSZE-WLACZENIE.md#neutral-orczyków-mg92b-przed-sprzęgnięciem-głowy-i-ogona).
3. Na otwartej podstawie osadź nową pokrywę i napęd z nasadą. Od strony +Y nałóż długie cięgło na G i zabezpiecz. Z tej samej strony nasuń środkowy człon jednocześnie na czopy A nasady i C cięgła, załóż podkładki i śruby. Nominalne średnice czopów A/B wynoszą 6 mm, C/D/E/G 4,5 mm.
4. Przed założeniem końcówki i krótkiego cięgła podeprzyj nasadę w TY −15°. Przód i pokład przedni są otwarte. Jedna osoba prowadzi wyposażoną tacę, druga pilnuje wiązek i złącza JR. Przy **wyjmowaniu** podnieś najpierw pionowo o 20 mm. Pochylaj do 16° wokół Y według punktów toru poniżej. Na górnym odcinku wysuwaj tacę ku tyłowi już od wysokości +67 mm. Montaż przebiega w odwrotnej kolejności. Przy tym samym TY opuść tylną osłonę pionowo na cztery zatrzaski.
5. Po zamknięciu osłony podeprzyj ogon w neutralu. Nasuń końcówkę od strony −Y, a podkładkę i śrubę B załóż od +Y. Nałóż krótkie cięgło od −Y na D i E i zabezpiecz oba czopy od −Y. Przed wyjmowaniem osłony zdejmij krótkie cięgło i końcówkę. Próby ruchu prowadź ręcznie z rozłączonym napędem. Sprawdź retencję podkładek, swobodny obrót, mijanie śruby poprzecznej i rzeczywisty tor tacy z przewodami.

Tor wyjmowania podano jako (przesunięcie X ku tyłowi w mm, podniesienie Z w mm, obrót Y w stopniach) względem osadzonej tacy i osi przechodzącej przez (197, 0, 59) mm. Kolejne punkty to (0,0,0), (0; 0,55; 0), (0,20,0), (0,35,6), (0,45,6), (0,54,12), (0,62,16), (3,67,16), (13,73,16), (53,112,16), (81,172,16), (81,240,16), (81,240,0).


## Odbiór cyfrowy i granica przymiarki

Złożenie ma 454 obiekty wobec 438 w bazie `a242f9af`. Sześć STL pochodzi z ponownie otwartego modelu. Każda siatka ma jedną zamkniętą składową i zero wykrytych samoprzecięć. Spis podaje gabaryty z rezerwą 16 mm w X/Y i 8 mm w Z.

W 61 pozach co 0,5° najmniejszy zmierzony luz między powierzchniami obrotowymi członów wyniósł 0,263 mm. Po wybraniu materiału pokrywy przy obu końcach poprzecznej śruby nasady najmniejszy luz od pełnej śruby w 301 próbkach wyniósł 1,155 mm. Względem dziesięciu lokalnych nieruchomych sąsiadów zachowawcza dolna granica na całym przedziale wyniosła 0,313 mm. Przy wsuwaniu wyposażonej tacy najmniejsza próbka od ogona wyniosła 0,814 mm, dolne ograniczenie między próbkami 0,124 mm. Dla pionowego montażu osłony wartości wyniosły 1,125 i 0,247 mm. Te małe rezerwy wymagają przymiarki na rzeczywistych wydrukach. Numeryczne wyniki obejmują nominalne powierzchnie i opisane tory.

Masa części poruszanych wynosi 36,28 g przy pełnym PETG 1,27 g/cm³ i stalowych obwiedniach śrub oraz podkładek 7,85 g/cm³. Poprzedni druk ważył obliczeniowo 27,60 g. Moment na wejściu obliczono ze zmiany energii potencjalnej całego sprzężonego mechanizmu. Wspólny orczyk i piasta są poza porównaniem. Tarcie, przyspieszenie i zdolność konkretnego serwa do pracy pod obciążeniem pozostają do pomiaru. Przed próbą napędu zważyć zmontowany ogon i sprawdzić ręcznie oba krańce z podparciem.

[Punkty osi, transformacje, luzy, tor tacy i wyniki odczytu](odbior.json) · [SHA-256 plików](SHA256SUMS.txt)
