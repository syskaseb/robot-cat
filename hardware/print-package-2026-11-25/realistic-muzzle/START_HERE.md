# WAVEGO — głębszy pyszczek

[Złożenie FreeCAD](whole-cat25-realistic-muzzle.FCStd) · [Profil przed i po](before-after-profile.png) · [Ujęcie ukośne przed i po](before-after-three-quarter.png) · [Przód przed i po](before-after-front.png)

Głębokość pyszczka rośnie od okolic mostka do nosa. Czubek nosa wysunięto o 6,2 mm, obie poduszeczki o ok. 5,9 mm w środkowym przekroju. Kamera i ToF pozostały w dotychczasowych oczach. W zmienionych fragmentach CAD sprawdzono oba modelowe pola widzenia i pięć położeń głowy. [Pomiary i sprawdzenia](MUZZLE-RECEIPT.json)

## Dwa wydruki razem

| Część | Plik | Orientacja |
|---|---|---|
| Maska | [25_RealisticFace.stl](STL/25_RealisticFace.stl) | Tylne obrzeże na stole, twarz do góry |
| Nos | [25_RealisticNose.stl](STL/25_RealisticNose.stl) | Stopa trzpienia na stole |

Te części zastępują `22_Face.stl` i `22_Nose.stl`. Największy wymiar z rezerwą na brim i podpory to 192,5 mm. W podglądzie warstw maski sprawdź mostki nad dwiema zachowanymi komorami. Resztę wykonaj według [pakietu 25](../PRINT.csv) i [rewizji z wyłącznikiem](../s0-keyless/mounted/START_HERE.md). [Indeks wydruków](muzzle-print-index.json)

Przed klejeniem na sucho przymierz maskę, nos i wkładki oczu. Sprawdź widoczność obiektywu i obu okien ToF przez apertury oraz ręczny ruch głowy. W FreeCAD aktywne wydruki to `Muzzle25_Face_Print` i `Muzzle25_Nose_Print`. Dawne bryły maski i nosa są zachowane jako schowane odniesienie.

[Przód](views/front.png) · [Tył](views/rear.png) · [Lewy bok](views/left.png) · [Prawy bok](views/right.png) · [Góra](views/top.png) · [Spód](views/bottom.png) · [Przedni skos](views/front-three-quarter.png) · [Tylny skos](views/rear-three-quarter.png)
