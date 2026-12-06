# Zwężone naroża zadu

Do przymiarki użyć razem podstawy, tacy i tylnej osłony z tego katalogu oraz ogona z `ffc3c7c1`. Układ osi ma +X ku tyłowi, +Y po stronie Carlinga i +Z w górę. [Spis do druku](../../../glowa-od-nowa/DRUK-PRZYMIARKA.csv) · [Kompletne złożenie](Zad-zwezony.FCStd) · [Przed i po](Naroza-przed-po.png)

## Przejście grzbietu w kark

W aktualnym złożeniu wydrukuj [ten stały kołnierz](STL/Kolnierz_staly.stl) w miejsce kołnierza I24. Kolejność osadzania szyi podaje [instrukcja I24](../../../glowa-od-nowa/iteracje/24-montaz-szyi/README.md#kolejność-pierwszej-przymiarki-bez-zasilania). W oryginalnym profilu klin nad grzbietem znika po ukryciu `Kolnierz_staly`. Nowa górna ścianka zakręca przy otworze ruchomej szyi, a szczyt stałej części obniżył się z 213,39 do 202,44 mm. W tylnym skosie wciąż widać obrzeże otworu. [Izolacja części](Kark-izolacja.png) · [Cały kot z boku](Kark-bok.png) · [Cały kot w tylnym skosie](Kark-skos.png)

| Kołnierz względem | Neutralnie | Najmniejsza próbka | Skręt / pochylenie | Dolna granica w zakresie dla siatek |
|---|---:|---:|---:|---:|
| Tulei yaw | 2,495 mm | 0,922 mm | −20° / dowolne | 0,846 mm |
| Potylicy | 3,740 mm | 1,057 mm | −20° / +10° | 0,721 mm |

Pomiar obejmuje 109 brył i elementów ruchomych w zakresie skrętu ±20° oraz pochylenia ±10°. Obrót wokół lokalnej osi Y poprzedza skręt wokół osi Z korpusu. W każdym przedziale kątów od odległości między trójkątami w środku odjęto maksymalne przesunięcie od obu obrotów i 0,001 mm na numerykę. Przedziały bliskie kontaktu zagęszczono. Wspólna dolna granica wynosi 0,72 mm dla badanych powierzchni. Druki sprawdzono na ich natywnych siatkach, elementy BRep po triangulacji z parametrem 0,12 mm. [Osie, pomiary każdej pary i pozycje](kark.json)

Podczas pionowego opuszczania o 245 mm zneutralizowano skręt i uwzględniono kolejność montażu z głową zakładaną później. Między zmienioną powierzchnią a już osadzonym osprzętem najmniejszy odczyt wyniósł 3,270 mm przy tulei, z dolną granicą 2,923 mm na drodze. Cała zmiana trójkątów leży powyżej Z = 156,58 mm. Cztery języki przy X = −77 i −27,5 mm oraz ich dolne ścianki zachowują geometrię I24. W 37 pionowych przekrojach górnego poszycia odczytano 3,198–6,328 mm materiału. Kołnierz w ponownie otwartym FCStd i STL ma jedną zamkniętą składową i zero par samoprzecięć. Po wydruku sprawdź zatrzaśnięcie wszystkich języków i ręczny ruch przy złożonych skrajnych kątach, z przewodami na miejscu.

Model zawiera 438 obiektów. W stosunku do wersji o SHA-256 `e4bb7b9f…abcdaa761` zmieniła się wyłącznie zawartość siatki kołnierza. Poniższe widoki zadu w `po/` i pomiary `odbior.json` dokumentują wcześniejszą korektę naroży.

## Obrys i granice wyposażenia

W przekroju przez tylne zatrzaski przy X = 172 mm szerokość zewnętrzna trzech druków wynosi nadal 218,4 mm. Przy X = 211 mm zmalała z **202,7 do 184,7 mm**. Wolniejszy spadek po stronie +Y wynika z wyłącznika. Przy X = 196 mm korpus Carlinga dochodzi do Y = 103,90 mm, podkładka do 109,80 mm, a łeb śruby do 112,34 mm. Dolny odcinek tej strony zaczyna się zwężać za korpusem, od X = 201,6 mm. Po przeciwnej stronie łuk zaczyna się za tylnym zatrzaskiem przy X = 175,8 mm. Przekroje zawierają rzeczywiste krawędzie podstawy, tacy i osłony. W rzucie całego robota przy śrubie widać również jej łeb.

Najbardziej cofnięta podkładka mocowania BUS na tacy sięga X = 194,82 mm. Wybranie fartucha zaczyna się przy X = 207,19 mm. Drzwi i mostek baterii leżą w przednim odcinku podstawy, przed początkiem zmiany przy X = 175,8 mm.

Z wolnego końca fartucha tacy po stronie −Y ubyło 0,617 cm³. Cięcie przechodzi przez pełną grubość istniejącej płyty. Najbliższym elementem wyposażenia tacy względem usuniętego materiału jest `Monitor_MOD05015`, w odległości 17,23 mm. Stopki oraz gniazda w podstawie pozostają przy swoich punktach montażowych.

| Rzut | Poprzedni komplet | Zwężone naroża |
|---|---|---|
| Góra | [Przed](../zad-i-ogon/po/gora.png) | [Po](po/gora.png) |
| Tył | [Przed](../zad-i-ogon/po/tyl.png) | [Po](po/tyl.png) |
| Tylne trzy czwarte | [Przed](../zad-i-ogon/po/tylny-skos.png) | [Po](po/tylny-skos.png) |
| Zbliżenie zadu | [Przed](../zad-i-ogon/po/zad-skos.png) | [Po](po/zad-skos.png) |
| Bok | [Przed](../zad-i-ogon/po/bok.png) | [Po](po/bok.png) |
| Cały robot | [Przed](../zad-i-ogon/po/caly.png) | [Po](po/caly.png) |

## Kolejność przymiarki

1. Przy otwartym przodzie i zdjętym przednim pokładzie osadzić rzeczywisty zespół ogona oraz Carling. Przytrzymać ogon przy −15° wokół osi Y.
2. Korpus MG92B jest zamocowany do podstawy. Jego fabryczny przewód 250 mm i osobny JR 586761 (300 mm) pozostają po stronie korpusu podczas ruchu ogona wokół Y. Przed wsuwaniem tacy wyprowadzić koniec serwa po stronie −Y. Wprowadzić wyposażoną tacę nad ogonem. Druga osoba podtrzymuje końce poza krawędzią tacy i jej gniazdami. Po osadzeniu obu stopek, przy otwartym dachu, połączyć MG z JR. Na półce po stronie −Y osadzić najpierw podparty rezystor R9 po stronie JR, potem korpus sparowanego złącza. Uchwyty zamknąć na izolacji, z wolnym odcinkiem przy wyjściu serwa i bez naprężania odczepu R9. [Tor tacy i kierunek wsuwu R9 oraz złącza](../zamkniecie-tylu/START_HERE.md#kolejność-przymiarki-bez-zasilania) · [Obie jednostki i odczep R9](../../ELECTRICAL_ASSEMBLY.md#całe-przewody-mg-i-jr)
3. Przed zamknięciem obserwować oba przewody podczas ręcznego ruchu od −15° do +15° wokół Y. Zapas ułożyć i zabezpieczyć na nieruchomej stronie, poza orczykiem, nasadą ogona i krawędzią dolnego otwarcia osłony. Przewód ani złącze nie powinny podążać za ogonem. Opuścić osłonę pionowo, utrzymując ogon przy −15°. Ostatnie 6 mm przypada na cztery języczki przy X = 48 i 172 mm. Przy zdejmowaniu zwolnić je ku środkowi przez boczne okna. [Pełna kolejność, w tym otwarcie przodu I24](../zad-i-ogon/START_HERE.md#montaż-bez-zasilania)
4. Po założeniu osłony powtórzyć ruch i po jej zdjęciu sprawdzić izolację przy krawędzi. Do rozpięcia MG–JR zdjąć tylną osłonę i zwolnić uchwyty od góry. Przed podniesieniem tacy uwolnić parę i odczep z półki. Chwytać za obudowy wtyków i podtrzymywać odczep. Dostęp palców, zapas i ślady przyciśnięcia sprawdzić na egzemplarzu. [Bateria i oba złącza](../wymiana-baterii/START_HERE.md)

## Ścianka za tacą przy X = 212 mm

W `f37d99e3` punkt (212,00; +89,82; 113,00) mm leży na zewnętrznej stronie tylnej ścianki podstawy, za fartuchiem tacy po stronie Carlinga. Dwie przeciwległe powierzchnie mają w tym miejscu niemal równoległe płaszczyzny styczne. Promień poprowadzony do wnętrza po normalnej trafia w drugą stronę materiału po **0,284 mm**. Przy Z = 113 mm grubość była mniejsza niż 0,5 mm od Y = 58,0 do 96,6 mm. Przy Y = 89,82 mm taki sam wynik utrzymywał się od Z = 99,4 do 120,5 mm. Oba odcinki zmierzono niezależnie co 0,1 mm. Cienki był rozległy fragment ścianki osłaniającej tacę.

Pogrubienie biegnie od wnętrza wzdłuż obu bocznych końców tej samej ścianki. W ponownie odczytanym STL w punkcie kontrolnym jest **1,625 mm**. Na całym wcześniej cienkim odcinku 38,6 mm w poziomie najmniejsza z 387 próbek wynosi **1,045 mm**. Przy Y = 89,82 mm pełna ścianka przechodzi w krótkie zakończenie pod górną osłoną. Ostatnia próbka poniżej 0,5 mm wypada przy Z = 120,50 mm, a górny brzeg przy około 120,65 mm. Z zewnątrz obowiązują widoki z `f37d99e3`. [Przekroje, taca i oba przebiegi grubości](Przekroj-X212.png)

## Odbiór cyfrowy i przymiarka

Źródłem korekty jest `f37d99e3`. W spisie zmienia się jeden druk, **Podstawa.stl**. Dodana objętość wynosi 3,924 cm³. Oparcia tacy, mocowanie Carlinga i strefę zatrzasków porównano w tych samych współrzędnych. Największa różnica wierzchołków tych powierzchni jest mniejsza niż 0,00001 mm. W całym badanym zakresie ruchu tacy najmniejszy próbkowany odstęp od pogrubienia wynosi 0,336 mm, a potwierdzona dolna granica przekracza 0,085 mm. Dla pionowego ruchu osłony wartości wynoszą odpowiednio 0,151 mm i ponad 0,078 mm. Dodany materiał mija korpus Carlinga o 5,92 mm. Od zakresu Y ruchomego zespołu ogona dzieli go co najmniej 15,25 mm podczas pitch ±15°. Przy osadzeniu objętości przecięć podstawy z tacą oraz podstawy z pokrywą pozostają poniżej 0,001 mm³. Na wydruku sprawdzić przejście fartucha i swobodne zapięcie osłony według sekwencji powyżej.

Porównanie pełnych złożeń `ffc3c7c1`, `f37d99e3` i końcowego pliku daje te same **438 obiektów** i **421 aktywnych wpisów z geometrią**. W grupie Druki jest ich 9, Optyka 34, Mechanizm 89, Robot 289. Szkice są ukryte. Zgodne bajtowo dokumenty z listami obiektów, powiązaniami, położeniami i ustawieniami widoku potwierdzają tę samą obsadę. Względem `f37d99e3` różni się wyłącznie bryła podstawy. Pozostałe 420 wpisów BRep i wszystkie 11 osadzonych siatek są identyczne. Względem `ffc3c7c1` różnią się trzy uprzednio wskazane druki zadu.

Po ponownym otwarciu FCStd podstawa jest jedną poprawną bryłą. STL odtworzył wszystkie 165 870 skierowanych trójkątów w położeniu do druku. Odczyt wykazał jedną część materiałową, zachowaną zamkniętą pustkę 0,296 mm³ i zero par samoprzecięć. Spis zachowuje dotychczasową orientację podstawy oraz 218,57 × 235,98 × 146,01 mm z rezerwą. [Pomiary i piny źródeł](odbior.json) · [Sumy plików](SHA256SUMS)
