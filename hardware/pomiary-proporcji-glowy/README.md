# Pomiary głowy z planszy Oli i modelu 83691472

**Największa różnica z przodu pojawia się przy przejściu policzków w szyję.** Na poziomie największej szerokości policzków (wiersz 43) obrysy różnią się o około 1%. Niżej, pomiędzy wierszami 53 i 56, ilustracja zwęża się o 21,8%, a złożona głowa CAD o 5,8%. Na ostatnim z tych przekrojów szerokości wynoszą odpowiednio 1,47 E i 1,86 E. Sama przednia maska CAD ma tam 1,61 E. Odczyt widocznych powierzchni całego robota potwierdził, że obie boczne krawędzie tworzy część `Potylica`. [Przekrój dolnej twarzy i wykres](dol-pyszczka.png) · [Pomiary części](dol-glowy-wg-czesci.csv) · [Sprawdzenie widoczności](widocznosc-przod.csv)

## Front

E oznacza rozstaw **widocznych środków oczu**. Na planszy ma 21 ± 2 px, w renderze 218 ± 2 px. W ortograficznym widoku CAD odpowiada to 76,6 mm w rzucie. Rozstaw konstrukcyjny opraw wynosi 80 mm. Tabela przekrojów zawiera obie kalibracje CAD. Na przykład pełna szerokość na wysokości oczu wynosi 2,35 E po rejestracji obrazowej i 2,25 w jednostkach rozstawu konstrukcyjnego. Wiersze poniższej tabeli używają rejestracji obrazowej. [Plansza ze stacjami](szerokosci-front.png) · [50 wysokości i osobne przekroje uszu](szerokosci-front.csv)

| Wielkość w rzucie z przodu | Ola | Model |
|---|---:|---:|
| Łączna rozpiętość uszu na wierszu 16 | 2,34 E | 2,44 E |
| Wysokość sklepienia czoła na osi, od linii oczu | 0,94 E | 0,92 E |
| Szerokość na wysokości skroni, wiersz 29 | 2,22 E | 2,15 E |
| Szerokość na linii oczu, wiersz 39 | 2,26 E | 2,35 E |
| Szerokość na policzkach, wiersz 43 | 2,33 E | 2,35 E |
| Szerokość na wierszu 49 | 2,13 E | 2,18 E |
| Szerokość na wierszu 53 | 1,87 E | 1,97 E |
| Szerokość na wierszu 55 | 1,64 E | 1,89 E |
| Szerokość na wierszu 56 | 1,47 E | 1,86 E |
| Ciemne pole lewego / prawego oka, szerokość | 0,71 / 0,74 E | 0,61 / 0,61 E |
| Od linii oczu do dołu widocznego łuku oczodołu / rantu CAD | 0,40 E | 0,27 E |
| Szerokość noska | 0,33 E | 0,31 E |
| Wysokość samego noska | 0,17 E | 0,22 E |
| Od linii oczu do czubka noska | 0,60 E | 0,55 E |
| Jasne pole prawej poduszki, odległość środka od osi | 0,25 E | 0,45 E |

Pełny obrys czoła i obu uszu sprawdzono również na 25 pionowych liniach. Różnice wysokości czubków w pobliżu osi oddalonych o 1 E od środka mieszczą się w jednym pikselu źródła. Granica ciemnego oka na planszy obejmuje cień. Zewnętrzny łuk to oddzielny pomiar: u Oli widać tylko część oświetlonej krawędzi. Przedziały odczytu szerokości ciemnych pól oczu i noska w obu obrazach zachodzą na siebie. [25 stacji pionowych](czolo-uszy-front.csv) · [Punkty na obu twarzach](front-83691472-punkty.png)

Pod noskiem Oli można prześledzić rozdział poduszek przez 4 ± 2 px, aż do krótkiego, jaśniejszego fragmentu brody. Na froncie CAD ten rozdział zanika w cieniu i trudno wybrać odpowiadający mu koniec. Dla prawej poduszki zmiana ustawień pomiaru daje środek jasnego obszaru w zakresie 0,20–0,37 E u Oli i 0,40–0,48 E w CAD. To różnica w widocznym rozkładzie światła. Głębokość gniazd oczu i poduszek w projekcie Oli pozostaje nieustalona. [Definicje krawędzi, współrzędne i niepewności](front-83691472.json)

## Bok i lekki skos

Punktem wspólnym jest bliższe widoczne oko. Poziome odległości podano w pikselach bocznego rysunku Oli, którego wycinek ma 71 × 80 px. Dzięki temu można porównać ten sam poziom czoła czy nosa w różnych widokach. W skosie CAD kamera jest obrócona w poziomie o 17° i podniesiona o 4°. Rejestrację boczną opisano w [danych pomiarowych](pomiary-bok.json).

| Wielkość na wysokości obrazu | Ola | CAD w skosie 17°/4° |
|---|---:|---:|
| Wysunięcie dolnego czoła przed oko, wiersz 39 | 7,95 px | 6,20 px |
| Wysunięcie nasady nosa przed oko, wiersz 42 | 8,73 px | 7,37 px |
| Wysunięcie grzbietu nosa przed oko, wiersz 45 | 12,33 px | 9,71 px |
| Wysunięcie czubka na wierszu 49 | 16,02 px | 15,41 px |
| Głębokość od przodu do tyłu na wierszu 42 | 42,90 px | 37,49 px |
| Głębokość od przodu do tyłu na wierszu 45 | 46,57 px | 40,40 px |
| Położenie czubka bliższego ucha za okiem, poziomo | 16,50 px | 23,64 px |

W tej rejestracji oba czubki uszu wypadają o około 7 px dalej ku tyłowi. Ich wzajemny poziomy odstęp wynosi 12,0 px u Oli i 12,2 px w CAD. Początek prawie poziomego spodu brody wypada w CAD o 2,5 px dalej do tyłu, a różnica wysokości w tym miejscu wynosi około 0,1 px. Poniżej wiersza 46 tył głowy na planszy zlewa się z szyją. [Nakładki dla obu ustawień kamery](bok-Ola-83691472.png) · [12 wysokości, w tym prawdziwy profil CAD](stacje-bok.csv)

Kąty cięciw wyznaczono z punktów rozpoznanych **oddzielnie** w każdym widoku. Dla przejścia czoło–nos przyjęto przecięcie prostych dopasowanych do dwóch odcinków profilu. Początek spodu brody oznacza początek odcinka o nachyleniu co najwyżej 10°. Na łagodnych łukach wybór punktu może się przesunąć o 1–2 px.

| Nachylenie do poziomu | Ola | CAD 17°/4° | CAD dokładnie z boku |
|---|---:|---:|---:|
| Od przejścia czoło–nos do czubka nosa | 42° | 31° | 36° |
| Od czubka nosa do początku spodu brody | 49° | 45° | 44° |
| Od oka do czubka bliższego ucha | 64° | 55° | 58° |

**Co zmienia kamera.** Na wysokości czubka nosa CAD wygląda na cofnięty o 3,13 px w prawdziwym profilu i o 0,61 px w skosie. W 15 wariantach lekkiego skosu (12–22° w poziomie, od −2° do +6° w pionie) odchyłka wynosi od −0,03 do +1,39 px. Osobno sprawdzono zmianę skali o ±4% i położenia kotwy oka o ±1 px. Wnioski o tym, jak daleko przesunąć sam nos lub całe uszy w milimetrach, byłyby zbyt mocne. [Wrażliwość na kamerę i skalę](pomiary-bok.json)

**Co warto zmienić w następnej iteracji.** Najpierw zwężenie dolnego obrysu złożonej głowy i przejście poduszki–broda. Z boku należy porównać położenie uszu względem oka i głębokość głowy przy nasadzie nosa, zanim zmieni się długość całego pyszczka. Ten pomiar odnosi się do [modelu 83691472](../glowa-od-nowa/Glowa-Oli.FCStd) i [oryginału ze strony 6](../glowa-od-nowa/referencja/oryginal-plansza.png).
