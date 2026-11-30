# Głowa N · krótsze uszy i dwa łuki poduszek

[Otwórz całego kota w FreeCAD](Glowa-Oli-N.FCStd) · [Ola, F i N przy wspólnych oczach](Ola-F-uszy.png) · [Porównanie pyszczka](Ola-poduszki.png) · [Pełne widoki N](widoki/)

N zachowuje dwie szerokie poduszki F i ich krótki pionowy podział pod noskiem. Uszy mają niższe, szerzej rozwarte wierzchołki według dużego frontu `40394.jpg`. Zmianie towarzyszą podparcie maski od wnętrza i miejscowa naprawa potylicy. SHA-256 dokumentu to `34e8673a61398f4a4cb62b0db4fb449067e2f38f0a2bfd0f7ce9104e0ea69fb4`.

## Dziewięć części złożenia

- Aktualne [Maska.stl](STL/Maska.stl) i [Potylica.stl](STL/Potylica.stl) pochodzą z ponownie otwartego N.
- Pozostałe siedem to [nos](../11-poranny-komplet/STL/Nos.stl), [rygiel](../11-poranny-komplet/STL/Rygiel_nosa.stl), [oprawa kamery](../11-poranny-komplet/STL/Oko_Cam.stl), [oprawa ToF](../11-poranny-komplet/STL/Oko_ToF.stl), [jarzmo](../11-poranny-komplet/STL/Jarzmo.stl), [osłona skrętu](../11-poranny-komplet/STL/Oslona_Yaw.stl) i [kołnierz stały](../11-poranny-komplet/STL/Kolnierz_staly.stl). Ich siatki porównano po otwarciu N ze stanem F, a każdy przypisany STL sprawdzono po SHA-256. [Indeks i wyniki siatek](komplet.json)
- Maska na stole zajmuje 157,48 × 175,42 × 102,32 mm, a potylica 201,55 × 176,19 × 80,09 mm. Obie mieszczą się na stole 256 mm również z rezerwą 8 mm z każdej strony w płaszczyźnie stołu. [Orientacje i odchyłki eksportu](STL/orientacje.json)

## Co widać w porównaniu

Rozstaw środków oczu oznaczono przez E. Duży front zarejestrowano na obu oczach ze wspólną skalą poziomą i pionową. Strona 6 jest osobną ilustracją. Posłużyła do sprawdzenia łuków pyszczka i profilu. Widoki tyłu pochodzą wyłącznie z CAD. W całym robocie za głową wystaje element ogona E19_KeyedTail. [Obie ilustracje i N](Ola-przed-po.png) · [Sama głowa od przodu](widoki/sama-glowa-front.png) · [Cały kot](widoki/caly-kot.png)

| Miara z dużego frontu | Ola | N |
|---|---:|---:|
| Środki oczu do czubków | ok. 1,26 E | 1,26 E |
| Środki oczu do korony | ok. 0,97 E | 0,965 E |
| Korona do czubka | ok. 0,30 E | 0,30 E |
| Szerokość ucha w połowie wysokości nad koroną | 0,43–0,44 E | 0,423–0,424 E |
| Rozwarcie na 32–80% tej wysokości | 69–72° | 69,06° / 69,10° |

W obu ścisłych profilach tylny bok schodzi ku nasadzie jednym przebiegiem. Na froncie utrzymuje się boczne zwężenie pod nasadą. Na poziomach −0,65, −0,40 i −0,32 E półszerokości jednego boku N wynoszą 1,147, 1,035 i 1,077 E wobec 1,082, 1,061 i 1,048 E u Oli. Próby P i Q zbliżyły te trzy punkty, ale w obu skosach uwydatniły kanciastą nasadę i pasy światła między nią a okiem. Do wydania wybrano N. [Pomiary frontu i obu skosów](uszy-40394.json) · [Lewy profil](widoki/bok-nos-w-lewo.png) · [Prawy profil](widoki/bok-nos-w-prawo.png) · [Kark](widoki/kark.png)

Na obu skosach poduszki mają osobne dolne łuki nad krótką brodą. W skali dużego frontu dolny cień wypada 0,18–0,22 E poniżej czubka nosa wobec około 0,24 E u Oli. Dokładne miejsce rozwidlenia w N pozostaje słabo rozróżnialne w cieniu. Środki oczu dzieli od dolnego punktu nosa około 0,57 E w modelu i 0,43 E na dużym froncie. Rejestracja zachowuje tę różnicę. [Oba światła](widoki/oba-swiatla.png)

Pięć kątów na tych samych stacjach profilu w lekkim skosie wyniosło w N kolejno 59,65°, 77,12°, 36,52°, 38,90° i 8,64°. Na str. 6 odczyt wynosi 48,92°, 78,23°, 36,61°, 54,53° i 0,37°. Największa różnica pozostaje na zejściu od nosa ku brodzie. [Stacje i przekroje 3D](katy.json)

## Siatka, ścianki i montaż

W potylicy próby I jeden długi trójkąt występował we wszystkich 29 916 parach. W tym miejscu scalono wierzchołki o identycznych zapisanych współrzędnych. Odpadło 59 826 trójkątów z powtarzającym się wierzchołkiem. Cztery pozostałe pary usunięto, zachowując pięć wierzchołków na obwodzie szarego fragmentu i zastępując jego 43 trójkąty trzema. Wzajemne odchyłki powierzchni na próbkach wyniosły maksymalnie 0,309 i 0,267 mm. Zwykły front i oba skosy I i N są identyczne piksel w piksel. [Porównanie powierzchni i dziewięciu ujęć](naprawa-wachlarza.json)

Siedem starszych przecięć potylicy F naprawiono w trzech miejscach. Największy ruch jednego z pięciu wierzchołków wyniósł 0,0247 mm. Każdy ze sprawdzonych odcinków przecięcia ma po naprawie długość 0 mm w native i w wydanym STL. Zarówno maska, jak i potylica dały jedną zamkniętą, spójnie zorientowaną składową oraz **0 par samoprzecięć** w obu formatach. Maksymalna różnica współrzędnych po odwróceniu transformacji na stół wyniosła 0,000008 mm. [Dowody dla starych par i eksportów](komplet.json)

Zewnętrzne fasety przy dwóch sprawdzonych cienkich miejscach noska zachowały położenie. W pierwszym promień po normalnej do materiału wzrósł z 0,469 do 2,836 mm, w drugim z 0,847 do 10,505 mm. Krótsze promienie przy samych załamaniach trafiają również w przylegający brzeg. Osobny raster całego badanego pyszczka nadal daje najkrótszą próbkę około 0,363 mm. Przednia ścianka uszu na pustych odcinkach przekrojów 25%, 50% i 75% wysokości dała po normalnej minimum 1,66 mm. [Stacje przy nosku](nos-scianka.json) · [Przekroje uszu](przekroje-uszu.json) · [Lokalne styki i raster](test.json)

Kolejność składania obejmuje zamocowanie fabrycznych sensorów na otwartym jarzmie, połączenie CSI i ToF, osadzenie obu opraw, wsunięcie nosa przy otwartym ryglu, zamknięcie rygla, następnie montaż maski i potylicy na jarzmie. Luz osadzonego noska wynosi 0,140 mm, sprawdzony wsuw 62 mm. Rygiel wychodzi 16 mm w bok i 92 mm do tyłu. Zmienione części mają zerową wspólną objętość z oboma polami optycznymi. Sprawdzono także nowy materiał względem stałych i ruchomych elementów szyi w zakresie ±20° skrętu i ±10° pochylenia. [Wsuw i rygiel](wsuw.json) · [Czujniki i mocowania](optyka.json) · [Ruch dodanego materiału](funkcje.json)

Do przymiarki pozostają pasowanie noska i zakładki, przejście tulei przy H19 i BR_FLANK oraz przewody. Dziedziczone jarzmo ma 3/3 wskazania samoprzecięć w native/STL, kołnierz stały 62/75, zgodnie z kontrolą I11. Wynik N dotyczy dwóch zmienionych wydruków. [Ograniczenia pozostałych części i montażu](../11-poranny-komplet/README.md)

## Odtworzenie

W środowisku Pythona używanym przez konstrukcję, z bibliotekami NumPy, SciPy, manifold3d, trimesh i Shapely, uruchom `python odtworz.py <python-FreeCAD> <nowy-katalog-roboczy>`. Skrypt bierze I13 i F z tego checkoutu, odtwarza kształt, przenosi wykończenie faset, otwiera zapisany model i eksportuje oba STL. Sprawdza ich SHA-256 przed renderowaniem. Pozycje przekrojów i przebieg wysokości są w [definicji uszu](alternatywa.py), a współczynniki dla dużego frontu w [parametrach](duze-uszy.json). [Zestawienie pomiarów ocenionych wersji](porownanie-prob.json) · [Powrót do wydania F](../14-pyszczek-i-tyl-uszu/README.md)
