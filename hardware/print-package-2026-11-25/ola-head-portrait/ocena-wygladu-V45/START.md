# Mruczek V45 · profil do oceny

[Plansza boczna Oli z nakładką V44 i V45](01-bok-Ola-V44-V45.png) · [Późniejszy złotooki skos](02-skos-Ola-V45.png) · [Rzeczywiste kadry obu modeli i dodatkowe źródła](03-pozostale-ujecia.png)

[Model FreeCAD V45](V45-profil.FCStd) · [Jedyna zmieniona część do druku](Ola_Cranium.stl) · [Pomiary i współrzędne](pomiary.json)

V45 to odwracalny wariant wyglądu. Osobnym punktem powrotu jest D:/Mruczek-V44/V44-glowa.FCStd. W V45 grzbiet nosa i przednia część czoła cofają się płynnie do 3,50 mm, a dolna część przejścia w brodę do około 0,55 mm. Powierzchnia wygasa po obu stronach pyska. Nosek, jego pozycja, optyka i uszy pochodzą z V44. Pierwsza próba wysunięcia nosa pogorszyła ogólny błąd i została odrzucona.

## Rzeczywisty bok i pozostała różnica

Wcześniejsza plansza autorki pochodzi z dokumentu „ROBOT - KOT”, strona 6, panel „Wymiary”, obraz 86. Wycinek 71 × 80 sprawdzono piksel po pikselu z obrazem osadzonym w PDF. Ślad ma 33 przecięcia poziome od czoła do dolnej części pyska i 17 pionowych na spodzie. Zmiana progu odczytu przesuwa linię do 0,32 px.

Rejestracja utrzymuje środek widocznego oka. Skalę i obrót obrazu dopasowano wspólnie do przejścia czoła w dalsze ucho, dolnej nasady bliższego ucha oraz czubków. Wagi tych czterech odcinków od oka wynoszą odpowiednio 1, 0,6, 0,27 i 0,27. Rzut nominalny ma kąt 73° od przodu w stronę ToF i zerową elewację przed obrotem obrazu. Druga małżowina pozostaje widoczna. Błąd kontrolny wynika także z różnego osadzenia uszu na obu projektach. Obu modelom przypisano tę samą kamerę i jednakową skalę w pionie i poziomie. Żadna część mierzonego pyszczka nie ustalała położenia kamery.

W pełnym śladzie średni błąd bezwzględny zmalał z 2,50 do 2,24 px, a RMS z 3,07 do 2,75 px. W 294 z 305 ustawień z kompletem przecięć V45 uzyskał mniejszy średni błąd. Zbadano 400 ustawień. W 95 skrajnych ustawieniach obrys modelu nie przecinał wszystkich 50 linii pomiarowych. Są to próby wrażliwości, bez interpretacji probabilistycznej.

Największa pozostała różnica dotyczy czoła. W wybranym rzucie jego zarys wystaje średnio o 3,60 px. Wcięcie grzbietu na odcinku od wiersza 33 do 49 ma głębokość 0,58 px wobec 2,58 px na planszy. W wierszu 29 punkt maski musiałby cofnąć się wzdłuż osi X o 14,37 mm, aby dojść do obrysu odniesienia. Przy zachowaniu bieżącej wewnętrznej powierzchni materiał kończy się po 3,53 mm. W wierszu 32 korpus wkładki kamery sam wyprzedza linię Oli o 2,9 px, a w wierszu 44 istniejący nosek o 3,4 px. Nominalny nadmiar brody wynosi 1,38 px. Przesunięcie odczytu oka i nasady w przeciwnych kierunkach o 1 px daje od −0,77 do +3,56 px przy tej samej pozie. To uzasadnia pozostawienie V45 jako częściowej korekty.

## Złotooki skos

Oryginalny skos i przyjęte zdjęcie na wprost przedstawiają inne ujęcia niż starsza plansza. W złotookim skosie środek bliższej i dalszej obręczy odczytano z dopasowania elips do złotych pikseli. Dają (951,06; 363,26) i (1082,80; 340,88) w oryginale 1280 × 960. Użyto orientacji roboczej 32° od przodu i 15° z góry. Położenie, jednolitą skalę i obrót dopasowano do faktycznie widocznych obręczy renderu. Pozostały błąd ich centrów wynosi mniej niż 0,04 px. Szacunki odczytu dalszej obręczy różnią się o kilka pikseli, a sama dokładność numeryczna dopasowania nie rozstrzyga głębokości pyska. Test obejmował yaw 28–42°, elewację 7–20°, dwie odległości perspektywiczne i rzut równoległy. Tył głowy na tle tułowia i zasłoniętą część dalszej poduszki pominięto przy odczycie źródła.

## Zapis i sprawdzenia lokalne

Po ponownym otwarciu FreeCAD złożenie zawiera 655 obiektów. Zmieniła się tylko siatka czaszki. Kadry porównawcze z ponownego odczytu zgadzają się pikselowo z kadrami próby geometrycznej. STL jest zamkniętą pojedynczą bryłą, zgodną z siatką złożenia po transformacji na stół. W zmienionych trójkątach i ich sąsiedztwie oba układy współrzędnych dały zero samoprzecięć. W cyfrowym sprawdzeniu całego wsuwu noska najmniejszy luz osiowy wyniósł 0,135 mm. Kontrola optyczna potwierdziła 168 z 168 widocznych punktów i kierunków. W dwóch badanych cienkich obszarach policzka uzyskano minima około 1,65 mm. Fizyczna przymiarka pozostaje otwarta.

[Sumy kontrolne plików](SHA256SUMS.txt)
