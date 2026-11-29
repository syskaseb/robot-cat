# Iteracja 1 — dolny obrys głowy

[Porównanie Oli, bazy i iteracji](Ola-baza-iteracja-1.png) · [Złożenie FreeCAD](Glowa-Oli-I1.FCStd) · [Maska i potylica na stole](STL/) · [Pełne kadry z odczytu FCStd](widoki/) · [Pomiary i zakres kontroli](walidacja.json)

W wierszach 53–56 nowy obrys zwęża się o **8,5%**. W bazie było to 5,8%, a na planszy Oli 21,8%. W najniższym przekroju szerokość zmniejszyła się o 5,5 mm. Oba widoczne końce nadal należą do potylicy. Wymiary porównano w rozstawach widocznych środków oczu E, przy tej samej rejestracji przodu. Na źródle E wynosi 21 ± 2 px. Źródłowy bok ma lekki skos o nieznanym dokładnym kącie. [Oryginał planszy](../../referencja/oryginal-plansza.png) · [Kalibracja bazy](../../../pomiary-proporcji-glowy/README.md)

| Wiersz | Ola | Baza 088ed0fd | Iteracja 1 |
|---|---:|---:|---:|
| 53 | 1,874 E | 1,969 E | 1,949 E |
| 54 | 1,773 E | 1,930 E | 1,904 E |
| 55 | 1,642 E | 1,895 E | 1,849 E |
| 56 | 1,466 E | 1,855 E | 1,784 E |

**Poduszki i broda.** W przekroju X = −275 mm, Z = 139 mm szerokość przedniej maski zmalała z 82,25 do 72,82 mm. Na X = −270 mm środek spodu pozostał na Z = 115,54 mm. Na Y = 23 mm boczny spód wzniósł się o 1,70 mm. W skosach łuk poduszek schodzi do węższej brody. Dolna część głowy wciąż jest szersza niż na rysunku.

**Połączenie z szyją.** Próbne zwężenie do 1,46 E w ostatnim wierszu odsłoniło mechanizm i wprowadziło kolizje. W wybranej geometrii wspólny przekrój maski i potylicy zwęża policzki przed szwem. Przy dodatnim Y potylica wraca łukiem pod płaską powierzchnię ślizgową tulei. Po stronie ToF zachowano zakładkę przed napędem. Na przodzie i obu skosach liczba widocznych pikseli rzeczywistych modułów kamery, ToF i obu serw głowy pozostała taka sama jak w bazie. W skosie od kamery widać o 9 px więcej wspornika skrętu.

**Sprawdzenia montażowe.** Obie zmienione powłoki minęły obwiednie optyczne. Wsuw opraw, nosa i rygla sprawdzono w 29 pozycjach dla każdego elementu. Potylica minęła tuleję w 21 pozycjach od −10° do +10°, z najmniejszym odstępem 0,618 mm. W próbkowanych pozycjach pozostał znany styk potylicy ze stałym kołnierzem 0,00238 mm³. Oddzielnym ograniczeniem bazy jest przecięcie tulei z adapterem D20_F0, 176,6 mm³ w pozycji neutralnej. Oba te elementy mają oryginalną geometrię. Nadal obowiązują ograniczenia przewodów i przymiarki z [pakietu bazowego](../../README.md).

**Ścianki i eksport.** Najcieńszy z 82 zmierzonych odcinków normalnych na zmienionej masce wyniósł 2,066 mm. Na 99 próbkach zmienionej potylicy minimum wyniosło 1,136 mm, wobec 1,450 mm w odpowiadającym miejscu bazy. To pomiary miejscowe. Oba STL pochodzą z ponownego odczytu FCStd. Każdy ma jedną zamkniętą, spójnie skierowaną powłokę. W zmienionym zakresie poniżej Z = 158 mm FreeCAD nie zgłosił samoprzecięć. Powyżej tego poziomu nadal zgłasza pary trójkątów w bazowej geometrii. Pozostałe siedem wydruków jest w [bazowym katalogu STL](../../STL/). Ocena wytrzymałości i pasowania wymaga przymiarki fizycznej.

**Odtworzenie.** Z tego katalogu uruchomić poniższe polecenia z nową ścieżką wynikową. Pierwsze dwa używają Pythona FreeCAD 1.1.3, ostatnie zwykłego Pythona ze środowiska opisanego w bazie. Generator sprawdza SHA źródła, zmienia tylko dwa wpisy siatek w złożeniu i zachowuje wygląd kupnych części. Aby powtórzyć eksport wyłącznie tych dwóch STL, do katalogu dla ostatniego polecenia skopiować Maska.npz i Potylica.npz z odczytu.

```powershell
& $pythonFreeCAD -B ./odtworz_dol.py ../../Glowa-Oli.FCStd ./wynik/Glowa-Oli-I1.FCStd
& $pythonFreeCAD -B ../../konstrukcja/readback.py ./wynik/Glowa-Oli-I1.FCStd ./wynik/odczyt
python -B ../../konstrukcja/print_bed.py ./wynik/dwie-siatki ./wynik/STL
```

Cztery szerokości można przeliczyć z zapisanych STL poleceniem `python -B sprawdz_przekroje.py`.

[Piny plików](SHA256SUMS.txt)
