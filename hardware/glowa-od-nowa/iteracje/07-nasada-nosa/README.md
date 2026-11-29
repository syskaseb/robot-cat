# I7 · Nasada nosa w profilu

[Cały kot w FreeCAD](Glowa-Oli-I7.FCStd) · [Ola, I6 i I7 oraz powiększenia obu profili](Ola-I6-I7-nasada.png) · [Obie optyki i pyszczek w dwóch światłach](Ola-I6-I7-skosy.png)

W I6 przy (257, 433 px) widoczny kontur tworzyła maska powyżej osobnego noska. W przekroju środkowym przy Z = 179, 187 i 192 mm nachylenie zmieniało się z 60,7° do 25,3° i z powrotem do 66,8°. W I7 w tych samych miejscach wynosi **48,5°, 50,6° i 51,9°**. Na obu powiększeniach zniknął odcinek przypominający półkę.

| Pomiar | I6 | I7 | Ola |
|---|---:|---:|---:|
| Kąt nasada–czubek nosa, skos 17°/4° | 40,86° | 40,68° | 42,23° |
| Średni błąd przedniego obrysu v26–61 w tym skosie | 0,869 px | 0,866 px | — |
| Głębokość na wysokości v42 | 38,97 px | 38,47 px | 42,90 px |
| Kąt nasada–czubek w ścisłym boku CAD | 42,73° | 41,00° | brak ścisłego boku |

Rysunek boczny ma 71 × 80 px i pokazuje kawałek dalszego ucha. Rejestracja używa tej samej bliższej oprawy i skali co I6. Poprawa dotyczy miejscowego przebiegu stycznej. Głębokość na wysokości v42 oddaliła się od wzorca o 0,50 px. W części bocznej panelu, przy Y = ±9 mm, krótkie odcinki przekroju nadal wykazują wahania nachylenia. Suma dodatkowych obrotów na cięciwach 1 mm jest tam większa niż w I6. W środku, między Z = 178 i 193 mm, spadła z 72,5° do 4,2°. [Przekroje i obrys](profil.json)

## Powierzchnia i osadzenie

Zakres prowadzenia to Z = 165,5–199,5 mm. Na 29 stacjach półszerokości zmierzono odpowiadające przekroje obu boków I6. Dolny łuk, łagodny łuk środkowy i przejście w czoło dzielą styczne na złączach. W osi promienie wynoszą 34,90 / 291,08 / 25,30 mm. Wpływ prowadnic maleje przy krawędzi oczodołu. Po wewnętrznej stronie rozłożono podparcie według par pomiarów ścianki po normalnej. W tablicy łuku położenie środka podano jako (Z, X), a następnie promień, kąt początkowy i końcowy. [Wymiary łuków](prowadnice.json)

- W 792 odpowiadających sobie próbkach najmniejszy pomiar ścianki zmienił się z 2,77 do **2,51 mm**. Mediana wzrosła z 3,31 do 3,37 mm. Wyniki opisują badany grzbiet. Odziedziczony rant noska 0,383 mm nadal wymaga przymiarki.
- Oba pola optyczne, osprzęt obu sensorów, oprawy, jarzmo, potylica, nosek i rygiel mają 0 mm³ przecięcia ze zmienioną maską. Sprawdzono 25 położeń na każdym z dwóch torów wsuwu. W całym zakresie ±20° skrętu i ±10° pochylenia przyrost materiału nie wchodzi w badane grupy szyi. Jego przecięcie z obwiedniami CSI i ToF wynosi 0 mm³. [Montaż i ścianka](montaz.json) · [Moduły i mocowania](moduly.json) · [Ruch i wiązki](ruch.json)
- Po ponownym otwarciu różni się tylko wpis siatki maski w FCStd. Zmieniono 5022 wierzchołki i 10 753 trójkąty. Jedyny nowy [STL maski](STL/Maska.stl) ma wymiary na stole 152,93 × 175,42 × 101,85 mm. Zawiera jedną zamkniętą bryłę, test przecinających się par ścian zwrócił zero. Ponowne wygenerowanie maski dało te same współrzędne i trójkąty co odczyt z dostarczonego FCStd. [Odczyt](odczyt.json) · [Kontrola eksportu i odbicia](sprawdzenie.json) · [Orientacja na stole](STL/orientacje.json)

## Oględziny

[Sama ruchoma głowa w dziewięciu rzutach](glowa-dziewiec-rzutow.png) · [Cały kot w tych samych kierunkach](kot-dziewiec-rzutow.png) · [Pełny kot w skosie](widoki/caly-kot.png) · [Kamery i skład scen](kamery.json)

Plansza samej głowy obejmuje 59 widocznych elementów ruchomych z optyką i jarzmem. Plansza robota obejmuje 421 widocznych elementów zapisanego złożenia. Z tyłu wyjętej głowy widać miejsce połączenia z szyją. Na obu skosach złożonego kota widać poduszki, krótki obrys brody i różne moduły wewnątrz opraw. F0 nadal przecina tuleję o 176,56 mm³ w pozie neutralnej, luz zakładki wynosi 0,145 mm, a w części póz przez dolną szczelinę widać osprzęt. Ograniczenia mechanizmu opisano przy [I5](../05-potylica-zakladka/README.md).

## Odtworzenie

Bazą jest sąsiedni model I6 o SHA-256 `b13abc410826fe167a619db5eaa31c048cddc6d075aa5902002b21d8f6e24fd6`. Edycję prowadnic wykonuje się w `prowadnica.py`, zakresu i przekrojów w `grzbiet.py`. Generator przelicza powierzchnię oraz podparcie od strony wnętrza. Zależności są takie jak w [I6](../06-profil/README.md). W katalogu tej iteracji podaje się dwa oddzielne katalogi poza repozytorium.

```powershell
python odtworz.py --praca C:/Temp/I7-praca --wynik C:/Temp/I7-wynik --freecad-python C:/FreeCAD/bin/python.exe
```

Opcja `--obwiednie` wskazuje katalog odtworzenia bazowego z podkatalogami `miejsce` i `ruch` do porównania dodatkowego materiału z obwiedniami przewodów. [Sumy SHA-256](SHA256SUMS.txt)
