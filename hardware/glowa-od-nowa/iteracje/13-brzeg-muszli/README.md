# I13 · Grafitowy brzeg muszli uszu

[Cały kot w FreeCAD](Glowa-Oli-I13.FCStd) · [Ola, I12 i I13](Ola-I12-I13.png) · [Rzeczywiste widoki, oba światła](widoki/) · [Dziewięć części do druku i instrukcja montażu I12](../12-plynne-policzki/README.md)

Na obu uszach przywrócono grafit na fragmencie wklęsłości od strony środka głowy. Brązowy obszar kończy się teraz wewnątrz muszli. Na dużym skosie widać grafit pomiędzy brązem a wewnętrznym bokiem bliższego ucha. Zewnętrzny bok zachowuje poprzednią szerokość pasa.

### Bliższe ucho na połowie wysokości

| Szerokość w rzucie, px planszy | Ola | I12 | I13 |
|---|---:|---:|---:|
| Cały obrys | 46,9 | 33,9 | 33,9 |
| Brązowe wnętrze | 19,0 | 21,5 | 16,6 |
| Pas od środka głowy | 16,2 | 1,3 | 6,2 |
| Pas od strony zewnętrznej | 11,7 | 11,1 | 11,1 |

Na małym froncie brązowe pole obu uszu ma teraz około 7,3 px na połowie wysokości, poprzednio 9,2 px, u Oli 6 px. Szerokości mierzone są w stałych kadrach na kotwach Zeno. Granica odczytana na źródle zależy od rozdzielczości i cienia, zwykle o 1–2 px. Bliższe ucho pozostaje w skosie węższe od wzoru. Rozwarcie czubka wynosi 49° wobec 55° u Oli, na froncie około 44° wobec 42°. Geometrię zaakceptowanego profilu zachowano. [Pomiary trzech wysokości i obu świateł](odbior.json) · [Punkty źródłowe Zeno](kotwy-Zeno.json)

### Jak pomalować wydruk

Bazą jest grafit. Na przedniej wklęsłości zastosuj ten sam przygaszony satynowy brąz co w I12 (podgląd RGB 77, 64, 51). Prowadź jeden łuk przez wewnętrzne końce pola; przy czubku i przy nasadzie obrys farby łagodnie się zamyka. Na obu stronach obowiązuje ten sam wzór odbity względem środka głowy. Punkty poniżej odnoszą się do osi Y całego złożenia. Wyrysuj linię na szablonie względem płaszczyzny symetrii modelu, następnie zamaskuj grafit przed malowaniem.

| Z złożenia [mm] | Początek brązu od środka, odległość od płaszczyzny symetrii [mm] | Zewnętrzny koniec [mm] |
|---:|---:|---:|
| 263 | 44,7 | 78,2 |
| 283 | 56,3 | 82,7 |
| 303 | 71,1 | 82,0 |

Podano trzy poziomice strony +Y. Obie strony i faktyczne granice na zapisanych trójkątach są w pomiarach. Obrys brązu można także prześledzić na modelu. Środkowa ścianka przednia mierzona wzdłuż X ma około 3,0 mm. [Przekroje i profil fizycznej muszli](../12-plynne-policzki/uszy.json)

### Zapis i integralność

Granica farby przecina 25 dotychczasowych trójkątów maski i 295 potylicy. Nowe trójkąty leżą na powierzchniach swoich poprzedników, a maksymalna odległość od ich płaszczyzn po zapisie wynosi 0,000012 mm. Sprawdzono podział pola każdej dotkniętej fasety, kierunek normalnej, obwiednię oraz samoprzecięcia. Maska ma 0 wskazań; na potylicy pozostało tych samych 7 par. Oba elementy mają po jednej zamkniętej składowej. Pozostałe siedem siatek ma identyczne wierzchołki i ściany. Wszystkie dziewięć STL zachowuje dotychczasowe sumy plików oraz ograniczenia montażu I12. [Sprawdzenie geometrii i piny wszystkich dziewięciu NPZ i STL](siatki.json) · [Ponowne otwarcie całego kota](odczyt.json)

Powtórzenie z checkoutu wymaga interpretera FreeCAD 1.1 z VTK, osobnego Pythona z NumPy, SciPy, Pillow i MeshLib oraz pustego katalogu roboczego. Uruchom w katalogu tej iteracji:

```powershell
python odtworz.py "C:/Program Files/FreeCAD 1.1/bin/python.exe" C:/Temp/Ola-I13-odtworzenie
```

Katalog odczyt-I13 zawiera dziewięć siatek w układzie złożenia. W barwy-I13 są dwa pliki RGB z kolorami w kolejności trójkątów ponownie otwartego modelu. [SHA-256 modelu i składniki zapisu](zapis.json)
