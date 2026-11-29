# I2 · Uszy względem oka

[Ola, I1 i I2 w tej samej skali](Ola-I1-I2.png) · [Widoki I2 z sześciu stron](I2-dookola.png) · [Dokładnie od tyłu](widoki/tyl.png) · [Złożenie FreeCAD](Glowa-Oli-I2.FCStd) · [Maska](STL/Maska.stl) · [Potylica](STL/Potylica.stl)

W obu uszach zmieniłem przebieg od nasady po czubek. Proste boki są styczne do zaokrąglonej końcówki. Dolne łuki prowadzą je w czaszkę. Zmiana sięga obu części po dwóch stronach rozbieralnego szwu. I1 jest punktem powrotu w sąsiednim katalogu.

### Co widać na planszy

| Pomiar w pikselach oryginału | Ola | I1 | I2 |
|---|---:|---:|---:|
| Pozioma współrzędna bliższego czubka w skosie | 40,50 | 47,64 | 40,57 |
| Pozioma współrzędna dalszego czubka w skosie | 28,00 | 35,44 | 28,37 |
| Pionowa współrzędna bliższego / dalszego czubka w skosie | 7,50 / 8,00 | 7,70 / 4,93 | 7,86 / 5,08 |
| Środek widocznej bliższej nasady w skosie, poziomo / pionowo | 43,50 / 31,50 | 45,63 / 31,87 | 43,01 / 31,06 |
| Szerokość obu uszu od zewnątrz z przodu, rząd 14 | 48,93 | 51,38 | 49,01 |
| Przerwa między wewnętrznymi bokami, rząd 18 | 16,28 | 19,51 | 15,75 |

Przyjęto rejestrację 088ed0fd. W bocznym rysunku oko leży w (24, 41), a porównawczy CAD ma skręt 17° i wzniesienie kamery 4°. Piksel odpowiada 3,95 mm w płaszczyźnie rzutu CAD. Przód wyrównano na widocznych ciemnych oprawach, rozstaw 218 px renderu odpowiada 21 px źródła. W sześciu poziomicach od 9 do 18 średni bezwzględny błąd zewnętrznej szerokości zmalał z 2,40 do 0,30 px. Oba czubki przesunęły się w modelu o około 28,9 mm ku nosowi.

Nasadę w CAD wyznacza środek cięciwy między skrajnymi widocznymi punktami przejścia, tam gdzie muszla i czaszka mają równy udział w powierzchni. W źródle jej środek wyznaczono z rysunku z niepewnością około ±2 px. Z przodu nasady I2 wypadają w (16,94; 24,53) i (43,04; 24,50) przy odczytach Oli (15,5; 25) i (45; 25). W skosie widać tylko fragment dalszej nasady. Przedni i tylny koniec bliższej nasady wypadają odpowiednio około 4 px wyżej i 3,5 px niżej niż umowne końce na planszy. Dolna granica muszli ma miękkie przejście, którego położenie zależy też od światła.

Pozostaje różnica w wysokości dalszego czubka. Przy tej samej rejestracji poziomej i kamerze 17°/0° jego współrzędna pionowa zmienia się z 5,08 na 7,31 px. Oryginał ma 8 ±1 px. Przód i skos pokazują widoki źródłowe o ograniczonej rozdzielczości. [Pomiary, obie końcówki i wpływ kamery](porownanie.json)

### Montaż i stan wydruków

Ponowne otwarcie całego FCStd potwierdziło dziewięć zamkniętych siatek wydruków i 289 osadzonych części korpusu. Do wymiany są dwa STL. Oba po ponownym wczytaniu mają jedną zamkniętą, spójnie zorientowaną powłokę. Powrót z położenia na stole do modelu odtwarza współrzędne z błędem maksymalnym poniżej 0,00001 mm. Poniżej Z=175 mm zbiory wierzchołków maski i potylicy odpowiadają I1 z odchyłką 0 mm w obu kierunkach. Archiwum zachowuje materiały, pozycje i pozostałe części z I1.

W 12 położeniach wysuwu maski ku nosowi, od 0 do 16 mm, objętość przecięcia z potylicą wynosi 0 mm³. Najmniejsza z 72 próbek ścianki mierzonych po normalnej na obu uszach i przejściach wynosi 2,58 mm (I1 2,55 mm). W cyfrowym zakresie zbadano obie oprawy, jarzmo, kołnierz i tuleję w strefie zmiany. Dla modelowanej taśmy CSI o szerokości 16,8 mm i grubości obwiedni 1,8 mm we wszystkich 25 położeniach objętość przecięcia z obiema częściami wynosi 0 mm³. Najmniejszy obliczony odstęp potylicy to 0,00192 mm przy −20°/+5°, taki sam jak w I1. To wymaga sprawdzenia z fizyczną taśmą. Powiększone obwiednie przestrzeni zajętej przez mechanizm i wiązkę są opisane osobno w danych.

FreeCAD zgłasza w I2 pięć mikroskopijnych odcinków samoprzecięć maski (najdłuższy 0,0044 mm) i dwa potylicy (do 0,00005 mm). W I1 zgłaszał odpowiednio dziewięć i trzy. Istniejąca kolizja tulei z adapterem D20_F0 wynosiła 176,6 mm³. Obie te części mają identyczną geometrię i pozycję jak w I1. Pełny ruch fizycznego mechanizmu pozostaje warunkowy. [Wyniki kontroli](weryfikacja.json) · [Orientacje na stole](STL/orientacje.json)

### Odtworzenie

Parametry figur są w [definicji uszu](nowe_uszy.py). Trzy szkice FreeCAD i [wykaz promieni, środków i kątów](prowadnice.json) dokumentują prowadnicę zewnętrzną, wewnętrzną i nominalną półgłębokość. Zaokrąglenia końcowe mają R6,0 mm w płaszczyźnie czołowej i R6,6 mm dla półgłębokości. W nasadzie dodatkowa para stycznych łuków prowadzi tylną stronę od oryginalnego przekroju Z209 do prostego boku w Z233. Przekroje owalne obejmują miskę ucha. Zagłębienie i rzeczywiste półgłębokości obu stron oblicza funkcja `ear_field`. Skorupa przelicza się po uruchomieniu skryptu. Szkice w FCStd służą do odczytu konstrukcji.

Z tego katalogu, w środowisku opisanym w [instrukcji pakietu głowy](../../README.md), podaj dwa świeże katalogi poza repo i rzeczywistą ścieżkę Pythona FreeCAD. Skrypt odczytuje z checkoutu bazowe złożenie I1, źródłowy panel Oli i osprzęt.

```powershell
python odtworz.py --praca D:/odtworzenie-I2/tmp --wynik D:/odtworzenie-I2/wynik --freecad-python "C:/sciezka/FreeCAD/bin/python.exe"
python sprawdz.py
```

Druga komenda mierzy czubki oraz sześć poziomic bezpośrednio na opublikowanych STL I1 i I2, po odwróceniu ich przekształceń na stół. Parametr `--i2` przyjmuje także katalog STL uzyskany z nowego odtworzenia.
