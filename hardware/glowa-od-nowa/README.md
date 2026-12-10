# Głowa Mruczka według planszy Oli

[**Całe złożenie z ogonem członowym**](../przymiarka-grudzien/Mruczek-grudzien.FCStd) · [Aktualny kołnierz](../print-package-2026-11-25/s0-keyless/naroza-zadu/START_HERE.md#przejście-grzbietu-w-kark) · [Montaż szyi i tulei yaw](iteracje/24-montaz-szyi/README.md) · [Aktualny spis STL](DRUK-PRZYMIARKA.csv)

Do druku zastosuj [potylicę z wybraniem na serwo](../przymiarka-grudzien/Potylica.stl). Poniższe iteracje zachowano dla porównania.

[**Kopuła · zaokrąglona potylica i komplet dziewięciu STL**](iteracje/23-kopula-potylicy/README.md) · [Kopuła i przekroje](iteracje/23-kopula-potylicy/widoki/kopula-i-przekroje.png)

[**Punkt powrotu Łuk · poduszki V1b na czaszce P, nasady uszu i dziewięć STL**](iteracje/22-poduszki-V1b-i-nasady/README.md) · [Ola, P i Łuk w tym samym skosie](iteracje/22-poduszki-V1b-i-nasady/widoki/uszy-i-wasy.png)

[**Punkt powrotu P · cały robot i dziewięć STL**](iteracje/21-powrot-policzka/README.md) · [Ola i zmiana głowy w obrocie](iteracje/21-powrot-policzka/widoki/Ola-V1b-P.mp4)

[**Punkt powrotu V1b · model kota, obrót MP4 i dziewięć STL**](iteracje/18-platek-noska/README.md) · [Ola, C i V1b · przód i skos](iteracje/18-platek-noska/Ola-C-V1b-sama-glowa.png) · [Punkt powrotu U3](iteracje/17-pyszczek-uszy-i-rowki/README.md)

[Przekrój połówkowy I13](pomiary/profil-pyszczka-I12/Polowa-glowy-I13.png) · [Porównanie pięciu kątów pyszczka Oli z modelem I13](pomiary/profil-pyszczka-I12/Przekroj-polowkowy-i-katy-I13.png)

[**I13 · cały kot, wykończenie uszu i części do druku**](iteracje/13-brzeg-muszli/README.md) · [I12 · policzki](iteracje/12-plynne-policzki/README.md) · [Punkt powrotu I11](iteracje/11-poranny-komplet/README.md) · [Ola oraz CAD przed i po nocnych zmianach](widoki/Ola-przed-noca-i-rano.png)

Poniżej opisano model wyjściowy.

[Cały robot w FreeCAD](Glowa-Oli.FCStd) · [Ola, V45 i nowy profil](widoki/Ola-V45-nowa-glowa.png) · [Przód i bok z Olą](widoki/Ola-i-CAD.png) · [Obrys na oryginale](widoki/obrys-Ola-CAD.png) · [Kark w ruchu](widoki/kark-i-ruch.png) · [Dziewięć STL](STL/)

**Wzór i wynik.** Jedynym źródłem proporcji jest panel „Wymiary” na stronie 6 projektu Oli. Kotwy to środki oczu i wysokość uszu. Rozstaw 21 px odpowiada 80 mm. W skosie 17°/4° średnia odległość obrysu czoło–nos–broda od śladu na planszy wynosi 1.06 px. W profilu 0°/0° wynosi 3.08 px. Kąt oryginalnej kamery i głębokość policzków są przybliżone. W wierszach 14 i 16 wewnętrzny brzeg uszu wypada 11,93 i 10,72 px od osi. Zagłębienie muszli za cięciwą rantu wynosi tam 7,0 i 9,8 mm. [Plansza źródłowa](referencja/plansza-wymiarowa.png) · [Dwa światła](widoki/oba-swiatla.png)

**Geometria.** Główne promienie rysunku wynoszą 78,79, 64,58 i 59,35 mm. Czoło, grzbiet nosa i spód mają około 53°, 44° i 4° do poziomu, ucho w profilu 7° do pionu. Pary stycznych łuków prowadzą przekroje owalne. Dwie poduszki mają półosie 44,0 × 30,2 × 22,1 mm i przechodzą we wspólny spód. Sześć szkiców w FCStd dokumentuje konstrukcję. [Środki, promienie i kąty w mm i stopniach](pomiary/geometria-mm.csv) · [Przekroje pyszczka](widoki/przekroje-pyszczka.png)

**Kąty widoczne w bocznym ujęciu.** Dla pięciu punktów na planszy (C, G, N, B, K) dobrano najbliższe punkty widocznego obrysu CAD w ujęciu 17°/4°. Tabela podaje nachylenie prostych łączących te punkty względem poziomu. Największa różnica obrysu przypada tuż przed okiem i wynosi 2,73 piksela rysunku źródłowego. [Punkty obu obrysów](widoki/obrys-odczyt.json)

| Odcinek | Plansza Oli | Rzut nowej głowy |
|---|---:|---:|
| Czoło (C–G) | 52,7° | 58,3° |
| Grzbiet nosa (G–N) | 43,8° | 39,1° |
| Nos do przodu brody (N–B) | 41,7° | 44,8° |
| Spód brody (B–K) | 4,1° | 4,0° |

**Przymiarka.** Nałożyć stały kołnierz z góry przed montażem ruchomego zespołu. Przy 2 mm wsuwu pozostaje kontakt z oryginalnymi zatrzaskami D24 około 12 mm³. Na otwartym jarzmie zamocować kompletne płytki ze śrubami, podłączyć i odciążyć przewody. Wsunąć oprawy wzdłuż ich osi i nosek od przodu, a rygiel poprzecznie od wnętrza. Osadzić maskę na jarzmie i dołożyć potylicę. Sprawdzić ugięcie zatrzasków, dostęp do nakrętek oraz pętlę przewodów przed zamknięciem. [Osadzenie i pola optyczne](pomiary/osadzenie.json) · [Pionowy wsuw](pomiary/kolejnosc-kolnierza.json)

**Weryfikacja cyfrowa.** Ponowne otwarcie potwierdziło dziewięć zamkniętych części i 289 osadzonych elementów korpusu. Kołnierz ma jedną składową po krawędziach. Największy wymiar pojedynczego STL wynosi 237.8 mm na stole 256 mm, z rezerwą na brim i podpory. Lokalne pomiary ścian wynoszą 2.52–3.36 mm. W pozycji neutralnej tuleja skrętu i adapter D20_F0 nachodzą na siebie o **176.6 mm³**. Na tym samym adapterze pierwotna tuleja miała 176.8 mm³ przecięcia. Pełny ruch pozostaje warunkowy. [Pomiar na niesimplifikowanym modelu](pomiary/dokladne-styki.json). Przez szczeliny ruchowe miejscami widać osprzęt, m.in. serwo pochylenia (90 px w skosie neutralnym 760 × 740). [Orientacje STL](STL/orientacje.json) · [Ściany](pomiary/probki-sciany.json) · [Osłony](pomiary/przeswity-oslon.json) · [Widoczność części](pomiary/widocznosc-w-szczelinach.json)

**Do sprawdzenia bez zasilania.** CSI ma 300 mm, w tym 290 mm wolnej taśmy. Przy −20°/+5° odstęp od modelowanej obwiedni 16,8 × 1,8 mm wynosi 0.002 mm. Tu potrzebna jest rzeczywista przymiarka. Zmierzyć oddzielnie EXT011–014 do JP3. Projekt z końcami wymaga około 656, 644, 657, 641 mm. Cztery izolacje w modelu mijają klips CSI o co najmniej 0.338 mm. Przy +20°/−10° żyły EXT013 i EXT014 przecinają tylny brzeg stałej osłony. Największe przecięcie wynosi 19.7 mm³ na EXT013. Przy przymiarce sprawdzić też prowadzenie w tym miejscu. [Cztery rzeczywiste średnice przy osłonie](pomiary/zyly-przy-kolnierzu.json). [CSI przy dachu](pomiary/csi-przy-dachu.json) · [Przewody ToF](pomiary/ToF-przebieg.json)

**Granica gotowości.** Głowę można ocenić wizualnie i przymierzyć bez zasilania. Wycięcie miejsca na nieruchomy uchwyt bezpiecznika F0 otworzyło tuleję na łuku 62,5°. Przy skrajnym położeniu dodatkowe miejsce dla przewodu EXT013 zostawiło 0,23 mm z początkowych 2,21 mm ścianki kołnierza. Z tego powodu dołączony model zachowuje pełne ścianki. Przed montażem ruchomym trzeba zmienić wzajemne położenie uchwytu i tulei oraz sposób przeprowadzenia dwóch żył obok kołnierza. [Przekroje obu miejsc](widoki/przekroj-tulei-i-kolnierza.png) · [Pomiary próby](pomiary/proba-przeswitu-tulei.json)

## Odtworzenie z checkoutu

Wymagany jest Python z NumPy 2, SciPy, VTK, trimesh, manifold3d, Pillow i matplotlib oraz Python dołączony do FreeCAD 1.1.3. W katalogu pakietu podać własną ścieżkę instalacji i dwa oddzielne katalogi robocze.

```powershell
python -B .\konstrukcja\odtworz.py --freecad-python "D:\FreeCAD\bin\python.exe" --praca D:\glowa-praca --wynik D:\glowa-wynik
```

Generator czyta wyposażenie z [wersjonowanego V45](../print-package-2026-11-25/ola-head-portrait/ocena-wygladu-V45/V45-profil.FCStd). Zmiana wymiarów odbywa się w [definicji profili](konstrukcja/head_profiles.py), [przekrojach powierzchni](konstrukcja/form.py) i [gniazdach](konstrukcja/head_parts.py). Następnie przeliczyć model generatorem. Edycja szkicu w otwartym FCStd wymaga osobnej regeneracji skorupy.

SHA-256 FCStd `75bea10342882ad59646ef52d0dc2501fc14e208c93bf865c378ef933f077f57`. [Sumy kontrolne całego pakietu](SHA256SUMS.txt)
