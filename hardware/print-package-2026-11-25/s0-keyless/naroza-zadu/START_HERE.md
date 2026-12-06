# Zwężone naroża zadu

Do przymiarki użyć razem podstawy, tacy i tylnej osłony z tego katalogu oraz ogona z `ffc3c7c1`. Układ osi ma +X ku tyłowi, +Y po stronie Carlinga i +Z w górę. [Spis do druku](../../../glowa-od-nowa/DRUK-PRZYMIARKA.csv) · [Kompletne złożenie](Zad-zwezony.FCStd) · [Przed i po](Naroza-przed-po.png)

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
2. Wprowadzić wyposażoną tacę po dotychczasowym torze nad ogonem. Posadzić obie stopki i sprawdzić oparcia oraz dostęp do przewodów. [Tor tacy i kolejność rozłączania](../zamkniecie-tylu/START_HERE.md)
3. Opuścić osłonę pionowo, utrzymując ogon przy −15°. Ostatnie 6 mm przypada na cztery języczki przy X = 48 i 172 mm. Przy zdejmowaniu zwolnić je ku środkowi przez boczne okna. [Pełna kolejność, w tym otwarcie przodu I24](../zad-i-ogon/START_HERE.md#montaż-bez-zasilania)
4. Sprawdzić ręcznie ruch ogona i zachowanie zatrzasków. Baterię, XT60 i balanser obsługiwać w dotychczasowej kolejności. Ułożenie rzeczywistych przewodów przy odpinaniu nadal wymaga próby na egzemplarzu. [Bateria i oba złącza](../wymiana-baterii/START_HERE.md)

## Odbiór cyfrowy

Po odtworzeniu położeń druków objętości przecięć każdej pary są poniżej 0,001 mm³. Obliczona dolna granica odstępu wyposażanej tacy od stałych sąsiadów na głównej drodze wynosi 0,109 mm, a najmniejsza sprawdzona próbka 0,460 mm. Dla górnej osłony na głównym odcinku pionowym dolna granica wynosi 0,102 mm. W ostatnich 6 mm zmieniony sztywny brzeg mija podstawę. Zatrzaski i ich okna leżą przed zmienionym brzegiem. W zakresie −15°…+15° wokół Y najmniejsza potwierdzona dolna granica odstępu ruchomego zespołu ogona od tych trzech druków wynosi 0,541 mm.

W próbce odpowiadających sobie miejsc o pierwotnej grubości od 1,35 do 5 mm najkrótszy odcinek po normalnej wyniósł 0,89 mm w podstawie przy X = 208 i Z = 125 mm oraz 1,04 mm w osłonie. Na istniejącej cienkiej krawędzi podstawy przy X = 212 i Z = 113 mm próbka zmieniła się z 0,31 do 0,28 mm. Obejrzeć tę krawędź oraz obszar za Carlingiem podczas przymiarki.

Ponownie otwarty model obejmuje 438 obiektów. Zmienione części mają po jednej poprawnej bryle ze ścianami trójkątnymi odtworzonymi z zarejestrowanych powierzchni druków. Wszystkie pozostałe wpisy geometrii są identyczne bajtowo z poprzednim złożeniem. [Poprzedni model z analityczną podstawą](../zad-i-ogon/Zad-ogon-bateria.FCStd) Każdy STL zawiera jedną ciągłą część materiałową i zero wykrytych par samoprzecięć. W podstawie jest również zamknięta powierzchnia dziedziczonej wewnętrznej pustki 0,296 mm³ przy X = 36–38 mm. Obie powierzchnie są zamknięte i mają przeciwne orientacje. W spisie uwzględniono 8 mm z każdej strony w XY i 8 mm w Z. [Wyniki, rejestracja i SHA-256](odbior.json) · [Sumy plików](SHA256SUMS)
