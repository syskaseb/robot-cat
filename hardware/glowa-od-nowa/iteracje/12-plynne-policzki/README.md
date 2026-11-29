# I12 · Poduszki i policzki

[Cały kot w FreeCAD](Glowa-Oli-I12.FCStd) · [Nowa maska STL](STL/Maska.stl) · [Pozostałe osiem części i kolejność montażu I11](../11-poranny-komplet/README.md) · [Indeks dziewięciu właściwych STL z sumami](pliki.json)

[Ola, I11 i I12](Ola-I11-I12.png) · [Przód, oba skosy i profil w porównaniu](Policzki-dwa-swiatla.png) · [Rzeczywiste kadry I12](widoki/) · [Ola i uszy I12](Ola-I12-uszy.png)

## Policzek

Na skosie od ToF w I11 spod oka ku zewnętrznej stronie poduszki biegnie wąski ukośny refleks. W przekroju przez jego środek styczna wykonywała większość obrotu na krótkim odcinku. W I12 szeroki pas światła przechodzi przez bok bliższej poduszki. Ukośny kierunek pozostaje czytelny w bocznym świetle. W przeciwskosie efekt jest subtelniejszy. Z przodu obie wypukłości zamykają się nad małą brodą. Ocenę wyrazu twarzy umożliwia plansza obok dużego rysunku Oli.

Dla każdej stacji na policzku dopasowano do głębokości istniejącej powierzchni po wysokości jedną krzywą trzeciego stopnia metodą najmniejszych kwadratów. Przy górnej i dolnej granicy krzywa łączy się z oryginałem przejściem o zerowej pierwszej i drugiej pochodnej wagi. Ten sam przebieg zastosowano lustrzanie po obu stronach. Wstępny wariant oparty jedynie na stycznych końcowych dał dziewięć przecięć siatki i został odrzucony. W wydaniu zmieniło położenie 13 699 ze 134 286 trójkątów, maksymalne przesunięcie wierzchołka wyniosło 2,2083 mm.

Na środkowej stacji największa różnica kątów dwóch kolejnych stycznych w kroku 2 mm spadła z 32,05° do 19,23° od ToF i z 31,99° do 19,45° od kamery. Na stacji 6 mm dalej ku policzkowi było to odpowiednio 37,69° → 14,80° i 37,28° → 14,62°. Każdy z dziesięciu sprawdzonych przekrojów ma łagodniejszy największy obrót. Początek poziomej osi stacji to X = −283 mm i |Y| = 33 mm, jej kierunek to (0,6; 0,8) po odbiciu strony ujemnej. Głębokości i styczne podano co 2 mm od Z = 138 do 164 mm. [Odczyt i przekroje](odbior.json)

Dolny obrys w dużym skosie na dziesięciu stacjach oraz przednie przekroje rozdziału pod noskiem przy Y = 0 i ±7 mm pokrywają się z I11. Światła, materiały i rejestracja względem rysunku pochodzą z porównania I11. [Odczyt konturu](kontur.json)

## Uszy i profil

Zmierzono obie rzeczywiste muszle po otwarciu pliku. Stacje leżą na ¼, ½ i ¾ odległości w pionie od zarejestrowanej nasady I2 do czubka. W tych przekrojach całą muszlę wyznacza potylica. Szerokość przód–tył oznacza rozpiętość całego przekroju wzdłuż osi X. Głębokość niecki to największa odległość przedniej powierzchni w osi X za cięciwą łączącą dwa najbardziej wysunięte grzbiety po obu stronach środka. Szerokość ramienia to odległość w Y od obrysu zewnętrznego przekroju do właściwego grzbietu. [Sześć pełnych obrysów XY, szerokości ramion i położenia stacji](uszy.json)

| Stacja | Z [mm] | Szerokość ucha [mm] | Przód–tył [mm] | Głębokość niecki [mm] | Ramiona wewn. / zewn. [mm] |
|---|---:|---:|---:|---:|---:|
| ¼ | 262,6 | 64,2 | 40,5 | 9,6 | 10,2 / 10,8 |
| ½ | 282,7 | 45,7 | 29,6 | 6,0 | 7,9 / 8,6 |
| ¾ | 302,7 | 26,9 | 19,6 | 0,8 | 7,0 / 7,6 |

Tabela podaje średnie stron. W ścisłym profilu kąty prostych dopasowanych do przedniego brzegu, tylnego brzegu i ich osi w tym przedziale wynoszą odpowiednio 2,6°, 29,5° i 17,0° ku nosowi od pionu. Są to kąty środkowego odcinka wysokości. W widoku czołowym, na sześciu poziomach v9–18 oryginału, zewnętrzny i wewnętrzny bok dają 1,6° / 42,3° w CAD oraz 4,1° / 38,5° u Oli. Mały rysunek boczny ma lekki skos. Nie daje samodzielnego odczytu głębokości muszli w mm. Geometrię obu uszu zachowano do porównania z niezależnym pomiarem wzoru.

## Weryfikacja i powtórzenie

Baza wyglądu i montażu to I11 z `b833920a`. W archiwum FCStd zmienił się wyłącznie binarny zapis siatki maski. Wszystkie osiem pozostałych odczytów siatek jest zgodnych bajtowo. Maska ma jedną zamkniętą składową, poprawną orientację STL i 0 wykrytych par samoprzecięć w odczycie natywnym oraz na stole. Wymiary na stole to 152,93 × 175,42 × 101,75 mm. Najmniejsza z 140 próbek ścianki po normalnej w porównywanych przekrojach wynosi 2,299 mm w obu wersjach. Sprawdzone pola widzenia mają 0 mm³ przecięcia z maską. Luz noska wynosi 0,140 mm, opraw kamery i ToF około 0,079 mm. Pasowanie i ruch nadal wymagają przymiarki opisanej w I11.

Skrypt [odtworz12.py](odtworz12.py) uruchamia przebudowę z I11, powtórny odczyt FreeCAD, eksport maski, sprawdzenie siatek i kadry w dwóch światłach. Przyjmuje ścieżkę interpretera FreeCAD 1.1 oraz nowy pusty katalog poza repo. Główny Python wymaga pakietów wymienionych w instrukcji I11. Źródło powierzchni to [wygladz.py](wygladz.py). Pełne sumy odczytanych geometrii znajdują się w [pliki.json](pliki.json).
