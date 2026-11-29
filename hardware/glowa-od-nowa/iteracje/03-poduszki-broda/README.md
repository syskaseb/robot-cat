# I3 · Dwie poduszki i krótka broda

[Duży skos Oli, I2 i I3 w dwóch światłach](Ola-I2-I3-skos.png) · [Przód i rysunek boczny](Ola-I2-I3-front-bok.png) · [Dwa łuki i przekrój CAD](luki-i-przekroj.png) · [Złożenie FreeCAD](Glowa-Oli-I3.FCStd) · [Maska do wydruku](STL/Maska.stl)

Przy wysokości Z = 134 mm w I2 najbardziej wysunięty punkt przekroju leżał na osi pyszczka. W I3 przekrój ma dwa wierzchołki przy Y ≈ ±15 mm. Każda poduszka wystaje tam około 2,7 mm przed środek. Poniżej ich łuków widać zaokrągloną brodę. Jej granicę pokazuje światło na powierzchni maski. [Rzeczywisty przeciwskos](widoki/skos-kamera.png) · [Przeciwskos w bocznym świetle](widoki/boczne-skos-kamera.png) · [Pełny profil](widoki/bok-nos-w-lewo.png)

### Odczyt planszy

Kotwami dużego lewego rysunku ze strony 6 są oba widoczne otwory oczu i dolny czubek nosa. Rejestracja jest wspólna dla I2 i I3. Jednorodna skala wynosi 0,27224 piksela źródła na piksel renderu, a reszty na trzech kotwach 0,73–0,81 px. Współrzędne odnoszą się do całej planszy 1218 × 1292. Niepewność odczytu środka górnej krawędzi to około ±2 px, dolnej ±1 px, końców około ±3 px.

| Stacja X | Pas Oli [px] | I2 neutralne [px] | I3 neutralne [px] | I3 boczne [px] |
|---:|---:|---:|---:|---:|
| 330 | 7,00 | 15,89 | 7,93 | 8,03 |
| 334 | 5,96 | 15,46 | 7,13 | 7,03 |
| 338 | 6,24 | 15,21 | 6,47 | 6,07 |
| 342 | 6,50 | 14,39 | 9,79 | 6,79 |
| 346 | 6,77 | 13,81 | 10,33 | 7,93 |

Przy X = 338 górny ślad Oli ma Y = 194,5, a dolny 200,74 px. W I3 górny cień wypada na Y = 195,4 i 195,8 zależnie od oświetlenia. Dolny obrys maski leży na Y = 201,87. W kierunku szyi pas w neutralnym świetle pozostaje szerszy od rysunku. Górę odczytano z lokalnego minimum jasności lub początku płaskiego pasma cienia. Dół wyznacza skraj ciągłego rzutu trójkątów maski. Porównanie mierzy wygląd w rzucie. Osobny pomiar na rzeczywistej powierzchni daje przy X = 338 około 4,5 px od umownego styku geometrycznego owalu z brodą do sylwetki. [Wszystkie odczyty cienia](cien.json) · [Próbki rzeczywistego przekroju](przekroj-Z134.json)

W małym skosie 17°/4° położenia obrysu na wysokościach czoła i nosa, od wiersza 26 do 49, są takie same w I2 i I3. Na poziomie 58 dolny obrys wypada na U = 13,49 px przy 13,66 px u Oli i 14,70 px w I2. Przy spodzie w wierszu 60 pozostaje około 2 px różnicy (I3 18,43, I2 18,47, Ola 16,41). Cztery szerokości od przodu w wierszach 53–56 odpowiadają odbiorowi I1/I2. [Porównanie małych rzutów i pełnego profilu](obrysy.json)

### Model, osadzenie i ścianka

Dwie trójosiowe elipsoidy mają półosie 41 × 28,5 × 22 mm. Ich osie biegną od przyśrodkowego przodu ku bocznej części policzka. Owal brody ma półosie 22 × 13,5 × 8,6 mm i środek konstrukcyjny (−261, 0, 120,6) mm. Wspólne łagodne przejście prowadzi od muszli oczodołu przez poduszkę do spodu. Zasięg korekty przy nosie wynika z rzeczywistego trójkątnego obrysu osadzenia. Parametry i orientacje zapisano w [definicji kształtu](pole.py).

W samodzielnym FCStd zmienił się jeden z 2043 wpisów, siatka części Maska. Po ponownym otwarciu sprawdzono 91 652 trójkąty tej części, dziewięć zamkniętych wydruków i 289 osadzonych elementów korpusu. Wyeksportowana maska ma jedną spójną, zamkniętą powłokę i rozmiar 152,93 × 180,22 × 100,99 mm na stole. Maksymalna różnica względem native po odwróceniu orientacji STL wynosi 0,000008 mm. [Orientacja i objętość](STL/orientacje.json)

- W 29 położeniach wsuwu każdej oprawy, noska i rygla objętość wspólna z maską wynosiła 0 mm³. Objętość przecięcia z oboma pełnymi polami optycznymi również wynosiła 0 mm³. Kontrola lokalna objęła jarzmo, potylicę, kołnierz, tuleję, taśmę CSI i przejście przewodów ToF.
- Na poduszkach i przejściu zmierzono 488 par odpowiadających sobie próbek, w których przednia powierzchnia przesunęła się o ponad 0,1 mm. Najcieńsza próbka I3 ma 2,08 mm, w tym samym miejscu I2 miała 2,12 mm. Przy samej krawędzi otworu noska osobna krótka cięciwa wynosi 0,383 mm wobec 0,392 mm w I2. To cienki rant do oceny w przymiarce.
- FreeCAD zgłosił 16 par trójkątów jako możliwe samoprzecięcia. Ponowny test tych konkretnych par na zapisanych współrzędnych nie wykazał przecinającego odcinka ani wspólnego pola w strefie modelowania. Dwie pary na odziedziczonym szwie na Z ≈ 244 mm mają wspólne pole około 0,000000016 mm². Wcześniejsza kolizja tulei z adapterem F0 (176,6 mm³) i mały zapas taśmy przy dachu należą do warunków fizycznej przymiarki głowy. [Weryfikacja z osadzenia i pomiarów](weryfikacja.json)

### Odtworzenie

Z katalogu tej iteracji uruchom polecenia w środowisku opisanym w [instrukcji budowy głowy](../../README.md). Pierwsza komenda odczytuje wersję I2 i planszę z checkoutu, buduje maskę, zapisuje pełne złożenie, otwiera je ponownie i generuje STL oraz widoki. Podaj dwa świeże katalogi poza repozytorium.

```powershell
python odtworz.py --praca D:/I3-odtworzenie/praca --wynik D:/I3-odtworzenie/wynik --freecad-python "C:/sciezka/FreeCAD/bin/python.exe"
python pomiar_cienia.py
python plansze_wydania.py --pakiet ../.. --i2 ../02-uszy/widoki --i3 ./widoki --wynik D:/I3-odtworzenie/wynik
```

Druga komenda powtarza tabelę z zapisanych STL i PNG. Parametry zmienia się w skrypcie konstrukcyjnym i przelicza model pierwszą komendą.
