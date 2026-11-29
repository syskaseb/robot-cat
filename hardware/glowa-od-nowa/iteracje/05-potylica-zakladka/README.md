# I5 · potylica, policzki i zakładka szyi

[Model całego kota w FreeCAD](Glowa-Oli-I5.FCStd) · [Ola, I4 i I5 w tym samym kadrze](Ola-I4-I5.png) · [Sześć stron przy trzech położeniach głowy](zakladka-w-ruchu.png) · [Dwa zmienione wydruki](STL/)

## Obrys i osadzenie

Na dolnym przekroju Z = 127,67 mm serwo pochylenia zajmuje miejsce do Y = −44,8 mm, a dalej ku tyłowi wspornik skrętu sięga do −70,3 mm. Policzki zawracają przed wspornikiem. Boczna płaszczyzna podziału ruchomej potylicy przesunęła się ku nosowi maksymalnie o 12 mm. Za nią szeroka ścianka po stronie napędu należy do tulei skrętu. Obejmuje pierwotną osłonę bez dodatkowego wydruku. W 151 przekrojach przez połączenie przy X = −152,85 mm obie ściany mają co najmniej 2,33 mm wspólnego materiału w kierunku Y. Objętość ich połączenia wynosi 629 mm³. [Przekroje bazowego złożenia](przekroje-zlozenia.png) · [Pomiary nasady](nasada.json)

| Wiersz przodu | Ola, szerokość / E | Potylica I4 / E | Potylica I5 / E |
|---|---:|---:|---:|
| 53 | 1,874 | 1,949 | 1,897 |
| 54 | 1,773 | 1,904 | 1,748 |
| 55 | 1,642 | 1,849 | 1,618 |
| 56 | 1,466 | 1,784 | 1,487 |

E oznacza rozstaw oczu w zarejestrowanym rzucie. Źródłowy przód ma E = 21 ± 2 px. Między rzędami 53 i 56 szerokość maleje o 21,78% u Oli, 8,47% w I4 i 21,61% w I5. W rzędzie 56 potylica mierzy 113,88 mm. W tym samym rzucie dalej z tyłu widać też tuleję skrętu o szerokości 2,11 E oraz stały kołnierz 2,87 E. Pomiary części i położenia ich skrajnych punktów są podane oddzielnie. [Cztery przekroje](cztery-rzedy.json)

W skosie od ToF przy neutralnej głowie odsłonięty fragment wspornika maleje z 322 do 116 pikseli, a fragment serwa rośnie z 90 do 165 pikseli w kadrze 760 × 740. Przy skręcie −20° i pochyleniu +10° są to odpowiednio 159 → 2 i 265 → 102 pikseli. To powierzchnie rzeczywistych części widoczne przez szczelinę. Pod bliższą poduszką przy x = 338 px pas brody w obu wersjach mierzy 6,47 px w świetle neutralnym i 6,07 px w bocznym. [Widoczność osprzętu](widocznosc.json) · [Broda w dwóch światłach](broda.json)

## Ruch i przymiarka

- Na dolnym interfejsie potylica–tuleja wykonano 401 odczytów co 0,05° w całym zakresie pochylenia ±10°. Najmniejszy odstęp wynosi 0,145 mm przy +10°. Po uwzględnieniu maksymalnego przemieszczenia powierzchni między odczytami dolne oszacowanie wynosi 0,117 mm. Wzajemny skręt obu osłon jest zerowy, gdyż tuleja i głowa obracają się razem wokół osi skrętu. Tak mały odstęp wymaga przymiarki wydruków. [Styk i odstępy](styk.json)
- Dodany materiał względem serwa, wspornika, elementów łożyska i śrub oceniono w ich własnych układach, a względem stałego kołnierza, adaptera F0, ramy H19 i dolnej osłony D24 również przy skręcie ±20°. Podział zakresu na przedziały uwzględnia maksymalne możliwe przemieszczenie między położeniami. Dwie podkładki D22_Back leżą na płaszczyźnie oparcia w obu modelach. Zmierzona różnica objętości przecięcia jest poniżej 0,000001 mm³. Wsuw maski sprawdzono w ośmiu położeniach do 32 mm. Oba pola optyczne mają 0 mm³ przecięcia ze zmienionymi częściami. [Zakres i sprawdzone części](ruch.json)
- Na nowym powrocie 500 promieni normalnych dało minimum 1,00 mm i medianę 2,45 mm. Na odpowiadających sobie powierzchniach potylicy wykonano 923 pomiary. Piąty percentyl wzrósł z 1,24 do 1,30 mm, mediana spadła z 2,52 do 2,33 mm. Przy końcu istniejącej cienkiej krawędzi na Y = +76,24 mm najkrótszy promień nadal mierzy zaledwie 0,062 mm (I4 0,055 mm). Wyniki opisują próbki. [Pomiary ścian](sciana.json)
- Cały ruch robota pozostaje warunkowy. Tuleja w neutralnej pozie nadal przecina adapter D20_F0 o 176,56 mm³, identycznie jak w I4. CSI przy −20°/+5° ma 0,00192 mm odstępu od obwiedni w modelu i wymaga rzeczywistej przymiarki. Przy +20°/−10° obowiązuje wcześniejsze ograniczenie dla EXT013/014 i stałego kołnierza. [CSI przy dachu](csi-przy-dachu.json) · [Porównanie obwiedni I4/I5](wiazki.json) · [Żyły przy stałym kołnierzu](../../pomiary/zyly-przy-kolnierzu.json)

Do przymiarki służą [Potylica](STL/Potylica.stl) i [Osłona skrętu](STL/Oslona_Yaw.stl) w orientacjach stołu. Po otwarciu FCStd oraz STL każda z tych siatek jest zamknięta i ma jedną składową. Kontrola wskazań przecięć w zmienionej strefie zwraca dla potylicy zero, dla tulei jedno nowe wskazanie długości 0,00067 mm. Największa różnica współrzędnych po odwrotnym przeliczeniu wydruków do układu modelu wynosi 0,000008 mm. Dokument zawiera dziewięć wydruków i 289 osadzonych elementów korpusu. W stosunku do I4 różnią się dwa wpisy siatek w archiwum FCStd. Pozostałe wydruki i kolejność montażu są dostępne w pakiecie bazowym i przyjętych iteracjach. [Odczyt w FreeCAD](odczyt.json) · [Siatki](siatka.json) · [Orientacje wydruków](STL/orientacje.json)

## Odtworzenie

Źródłem jest zatwierdzony model I4 w sąsiednim katalogu z tego checkoutu. Parametry przebiegu podziału zawiera `zakladka.py`, profil wewnętrznej ścianki potylicy `material.py`, a szyny i przekroje powrotu tulei `powrot.py`. Wymagane są Python z NumPy, SciPy, trimesh, manifold3d, VTK, Pillow, matplotlib i meshlib-core==3.2.0.75 oraz Python FreeCAD 1.1 z VTK, NumPy i Pillow. Z katalogu tej iteracji podać dwa własne katalogi poza repozytorium i ścieżkę do Pythona FreeCAD.

```powershell
python odtworz.py --praca C:/Temp/I5-praca --wynik C:/Temp/I5-wynik --freecad-python C:/FreeCAD/bin/python.exe --montaz
```

Opcja `--montaz` odtwarza dodatkowo przekroje osprzętu, pełną scenę I4, testy ruchu i planszę skrajnych położeń. Porównanie starszych obwiedni wiązek można powtórzyć przez `wiazka.py`, podając odczyt I4, katalog odtworzenia pakietu bazowego zawierający `miejsce` i `ruch` oraz katalog dwóch nowych siatek w układzie świata. [Sumy plików](SHA256SUMS.txt)
