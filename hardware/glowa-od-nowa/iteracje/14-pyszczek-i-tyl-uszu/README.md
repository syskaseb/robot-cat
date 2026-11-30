# I14–I15 · Poduszki wąsowe, broda i tył uszu

[Cały robot w FreeCAD](Glowa-Oli-I14-I15.FCStd) · [Maska STL](STL/Maska.stl) · [Potylica STL](STL/Potylica.stl) · [Indeks dziewięciu części i sumy SHA-256](komplet.json) · [Kolejność montażu i siedem pozostałych STL z I11](../11-poranny-komplet/README.md)

[Ola, I13 i wersja F w pięciu rzutach](Ola-przed-po.png) · [Zbliżenie pyszczka i drugie oświetlenie](Ola-poduszki.png) · [Cały kot](widoki/caly-kot.png) · [Widok na kark](widoki/kark.png)

### Co widać

W I13 pod nosem przebiegał poziomy wałek, a na tylnej krawędzi każdej muszli profil zawracał. W F obie poduszki tworzą osobne szerokie pola. Dalsza zawraca pod nosem, bliższa kończy się łukiem nad wspólną brodą. W rzędzie 595 frontu środek jest cofnięty o 5,6 mm względem szczytu bocznego pola w tym przekroju. W bocznym świetle przy wkładce nosa zostaje krótka ostrzejsza kreska. Dolny cień poduszek wypada ok. 0,18–0,22 rozstawu oczu poniżej noska. Na ilustracji 40394 jest to 0,24 ± 0,01. Punkt rozwidlenia w CAD nadal ginie w cieniu.

Przód 40394 i duży skos na stronie 6 pochodzą z różnych ilustracji. Na porównaniu całych głów przód ustawiono według środków oczu, z jednolitą skalą obu osi. Od linii oczu do dołu noska jest ok. 0,43 rozstawu w 40394 i 0,57 w CAD. Ustawienie osprzętu pochodzi z I13. Dla przeciwskosu i tyłu plansza zawiera rzeczywiste widoki CAD. [Oba skosy w dwóch światłach](widoki/oba-swiatla.png)

### Pięć kątów w tym samym skosie 17°/4°

| Odcinek w układzie strony 6 | Ola | I13 | F |
|---|---:|---:|---:|
| Czoło, v30–35 | 48,9° | 59,7° | 59,7° |
| Czoło do nasady, v36–40 | 78,2° | 77,1° | 77,1° |
| Grzbiet przed czubkiem, v44–47 | 36,6° | 45,5° | 36,5° |
| Od noska do brody, v52–57 | 54,5° | 40,0° | 38,9° |
| Spód brody, u19–29 | 0,4° | 11,1° | 8,6° |

Spód jest bliższy poziomu, ale nachylenie nos–broda nadal odbiega od bocznego rysunku. W D ten odcinek uzyskał 53,4°, kosztem połączenia dolnych łuków w jedną półkę. Wybrano F po porównaniu obu skosów i frontu. Pomiary rzeczywistych przekrojów Y = 0 i ±12 mm oraz odczyty wszystkich prób są zapisane oddzielnie. [Profil F](katy.json) · [Porównanie prób](proby.json)

### Muszle uszu

Za każdą muszlą jest jeden łagodnie zwężający się grzbiet. W rzędach 265–365 tego samego profilu największe odsunięcie od cięciwy zmalało z 7,58 do 2,26 mm po stronie −Y i z 7,36 do 1,99 mm po stronie +Y. Każdą cięciwę wyznaczają końce jej własnego profilu. Obwiednia obu muszli ma najbardziej tylny punkt na dolnej stacji 365. Frontowe kąty rozwarcia to 43,9° na obu uszach, wobec około 42° na wzorze. W dużym skosie bliższe ucho daje 49,3°, wobec około 55° na rysunku. Obwiednia dalszego ucha w tym samym skosie daje 36,6°, a ścisły profil 26,0° po obu stronach. Wymiary fizyczne opisują CAD. Brakuje źródłowego rzutu od tyłu. [Przebieg obu tylnych krawędzi, ich końce i styczne](uszy.json)

### Zapis, pasowanie i przymiarka

Z ponownie otwartego dokumentu odczytano dziewięć siatek. Zmienione maska i potylica mają po jednej zamkniętej składowej również po eksporcie na stół. Maska ma 0 zgłoszeń samoprzecięć. Potylica ma w native te same 7 par co I13, a w STL 7 zgłoszeń. Siedem pozostałych siatek i przypisane im wydruki zweryfikowano względem pinów I13. Maska na stole zajmuje 152,9 × 175,4 × 102,1 mm, potylica 237,8 × 180,5 × 80,1 mm. Druga ma 18,2 mm łącznego zapasu w najdłuższej osi pola 256 mm. [Pozycje na stole](STL/orientacje.json) · [Ponowne otwarcie](odczyt.json)

Wszystkie siedem zgłoszeń potylicy odpowiada odcinkowi przecięcia także w I13. Dla pięciu par położenie trójkątów jest identyczne. Dla 34270/35418 odcinek zmalał z 0,1574 do 0,1535 mm, a dla 34270/35419 z 0,6501 do 0,6359 mm. Wydany STL potwierdza oba odcinki. Potylica pozostaje modelem z lokalnymi samoprzecięciami i wymaga decyzji przed drukiem. [Końce siedmiu odcinków w I13, w F i w STL](pary-tylu.json)

Luz osadzonego noska wynosi 0,140 mm. Sprawdzony cyfrowo wsuw noska wynosi 62 mm, droga rygla 16 mm w bok i 92 mm do tyłu. Oba pola widzenia, modele czujników i ich mocowania są wolne od przecięć ze zmienianą maską. Sprawdzono objętość dodaną względem I13 w ruchu ±20° skrętu i ±10° pochylenia przy wymienionych elementach szyi. Nadal obowiązują ograniczenia montażu tulei przy H19 i BR_FLANK oraz przewodów z I11. [Wsuw i rygiel](wsuw.json) · [Optyka i śruby](optyka.json) · [Zakres ruchu zmienionej objętości](funkcje.json)

Przy wkładce noska występują cienkie lokalne przekroje. Dla fasety 34652 promień po normalnej wychodzi po 0,47 mm, a przekrój osiowy tego samego miejsca ma 4,44 mm. Na bocznej ściance w pobliżu Y = −16,3, Z = 161,6 mm odczyt po normalnej wynosi 0,85 mm wobec 7,04 mm w I13. Wymaga to przymiarki wydruku. Najkrótsze promienie na mikroskopijnych fasetach trafiają także w ten sam brzeg. W rejonie tylnego grzbietu ucha osobny regularny raster po normalnych dał minimum 2,07 mm. Wynik jest cyfrowym wariantem do oceny kształtu i lokalnego dopasowania. [Przekroje w punktach minimalnych](coupes-min.json) · [Wspólne stacje ścian](test.json) · [Odczyty odpowiadających sobie trójkątów](scianki.json)

### Odtworzenie

W katalogu tej iteracji uruchom poniższe polecenie ze ścieżką do interpretera FreeCAD 1.1 z VTK i pustym katalogiem roboczym. Python uruchamiający skrypt używa NumPy, SciPy, trimesh, manifold3d i Pillow. Parametry powierzchni znajdują się w [geometria.py](geometria.py). Dwie jajowate kopuły mają środki przy Y = ±20,4 mm, półosie 18,8 × 25,5 × 18,6 mm i wspólną brodę. Przejście górnego zewnętrznego końca każdej poduszki do policzka łączy styczne między |Y| = 39 i 51,75 mm. Za uszami ten sam kubiczny odcinek z określonymi stycznymi prowadzi obie krawędzie od Z = 205 do 255 mm. Program korzysta z przypiętego całego kota I13 w sąsiednim katalogu i po zapisie ponownie otwiera wynik.

```
python odtworz.py "<FreeCAD>/bin/python.exe" "<katalog roboczy>"
```
