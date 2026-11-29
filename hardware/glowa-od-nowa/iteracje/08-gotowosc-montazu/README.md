# Głowa Oli I8 — osłona przy adapterze F0 i wyjście przewodów

I8 usuwa kolizję ruchomej osłony z adapterem F0 oraz bezpiecznikiem. Poprawia prowadzenie przewodów przy stałym kołnierzu. Pełny montaż i ruch głowy nadal ograniczają rama H19 i wyposażenie opisane poniżej.

[Złożenie FreeCAD](Glowa-Oli-I8.FCStd) · [Jedyny zmieniony STL](STL/Oslona_Yaw.stl) · [Ola, I7 i I8](Ola-I7-I8.png) · [Przekroje przez rzeczywiste części](Przekroje-I7-I8.png) · [Cały kot](widoki/caly-kot.png)

## Co zmieniono w osłonie

Na wysokości 132,75 mm w przekroju pod kątem 24° stara tuleja zajmowała promienie 75,82–78,14 mm wewnątrz adaptera. W tym miejscu otwarto dolny obwód. Wyżej ściana wraca do środka i kończy się wywiniętym brzegiem. Przy Z = 163,50 mm jej przekrój ma promienie 66,75–69,87 mm. Osłona nadal opiera się na szynach i dachu. Objętość wspólna z siodłem w neutralnej pozie wynosi w obu wersjach 0,443 mm³. Sztywność pod obciążeniem wymaga przymiarki.

Stałą zakładkę pozostawiono w dotychczasowym kształcie. Szersza stała przesłona wchodziła w tor ruchomego policzka. Część zasłaniania przejmuje brzeg tulei. W lewym profilu przy skręcie −20° i pochyleniu +10° widoczny obszar serwa pochylenia spadł ze 117 do 11 pikseli. W części poz nadal widać serwo, a przez otwarty sektor pod pewnymi kątami widać ramę H19. Na froncie i obu skosach powierzchnie twarzy i optyki dają ten sam obraz co I7 w dwóch światłach. [Widoczność](widocznosc.json) · [Prześwit obserwowany od zewnątrz](krycie.json) · [Dwa światła](widoki/oba-swiatla.png)

| Para części | Pomiar ze złożenia |
|---|---|
| Tuleja – F0 | Neutralnie 176,56 → 0 mm³. Dolna granica luzu 6,77 mm w całym skręcie ±20°. |
| Tuleja – bezpiecznik FHAC / ReSpeaker / kołnierz | Dolne granice odpowiednio 2,735 / 1,011 / 0,729 mm. |
| Nowy wywinięty brzeg – H19 | Co najmniej 1,283 mm w całym skręcie. Inny fragment tulei nadal zahacza o H19. |
| Tuleja – potylica | Przy pochyleniu ±10° najmniejsza próbka 0,146 mm, dolna granica 0,090 mm. Luz wymaga sprawdzenia na wydruku. |
| Tuleja – pola kamery i ToF | Objętość wspólna 0 mm³ dla każdego z dwóch pól. |

[Pełny zakres sztywnych części](ruch.json) · [Przekroje, mocowanie i odtworzenie](zlozenie.json)

## Przewody i kolejność składania

Cztery przewody EXT011–014 prowadzi się przez wspólne zaokrąglone przejście ukształtowane w tulei. Ich pętla zawraca poniżej stałego kołnierza. Obsadzona płytka BUS leży o co najmniej 150,5 mm dalej w osi X. Projektowe wolne długości wynoszą kolejno 258,5 / 251,5 / 258,5 / 251,5 mm. Oba końce każdego przewodu zachowują pozycję źródłową. W dziewięciu pozach najmniejszy odstęp koszulki od kołnierza wyniósł 7,945 mm. W miejscu wcześniejszej kolizji pozostało 2,208 mm materiału kołnierza. Osobna kontrola lokalnego przejścia objęła cztery żyły w 55 pozach. Dla taśmy CSI przyjęto 290 mm wolne z 300 mm. Rzeczywiste długości i zapas przewodów pozostają do pomiaru. [Wiązka i CSI](przewody.json) · [Przelotka](przelotka.json)

Prosty pionowy wsuw na odcinku 90 mm mija adapter i bezpiecznik. Przy próbie nasunięcia tulei na **już złożony** zespół zatrzymują ją kołnierz i rama H19. Również podczas pracy pozostają odziedziczone przecięcia z H19 (212,33 mm³ przy skręcie −10°) oraz BR_FLANK_HP_PAIR (222,90 mm³ przy +20°). Po stronie nieruchomych końców przewody nadal przecinają m.in. adapter i pokrywę. Pełna kolejność montażu i swobodny ruch wymagają rozstrzygnięcia tych styków. [Wsuw względem F0](wsuw-F0.json) · [Wsuw w złożenie](wsuw.json) · [Pozostałe przecięcia I7 i I8](przeciecia.json)

## Plik do przymiarki i odtworzenie

STL w orientacji stołu ma **128,71 × 163,09 × 98,03 mm**. Po ponownym otwarciu dokumentu porównano STL z osłoną. Maksymalna różnica wyniosła 0,000008 mm. Obie siatki mają po 45 412 trójkątów, jedną zamkniętą bryłę i zero wykrytych samoprzecięć. Dostęp do spodniej strony dachu przez otwór pozwala usunąć podpory. W przymiarce bez zasilania trzeba sprawdzić krawędzie styku z koszulkami Ø2,1 mm. [Odczyt FreeCAD](model.json) · [Orientacja STL](STL/orientacje.json)

Bazą jest [model I7](../07-nasada-nosa/Glowa-Oli-I7.FCStd) z commitu `2103a7de`. W archiwum FreeCAD zmieniła się wyłącznie siatka osłony. Tor przewodów jest podany w [definicji pętli](petla.py) dla kolejnych położeń głowy. Zapisane położenia wyposażenia pochodzą z I7.

Do odtworzenia służy Python z NumPy, SciPy, trimesh, manifold3d, MeshLib, VTK, matplotlib i Pillow oraz interpreter FreeCAD 1.1 z modułami projektu. Uruchom z katalogu tej iteracji w pełnym checkoutcie, podając dwa osobne katalogi robocze poza repozytorium. Parametry tulei i jej wywinięcia są w [definicji osłony](oslona.py).

```powershell
python odtworz.py --praca C:/Temp/ola-i8-robocze --wynik C:/Temp/ola-i8-wynik --freecad-python "C:/Program Files/FreeCAD 1.1/bin/python.exe"
```

[Sumy SHA-256 wszystkich plików wydania](SHA256SUMS.txt)
