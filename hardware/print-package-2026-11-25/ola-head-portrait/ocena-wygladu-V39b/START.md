# V39b · uszy Mruczka wysunięte ku nosowi

**Wybrany model do oceny wyglądu.** W obu profilach górna połowa ucha przechodzi od nasady do czubka łagodniejszym łukiem niż w V39. Czubki obu małżowin i obu wkładek są wysunięte o 9,5 mm ku nosowi względem V38.

[Otwórz złożenie FreeCAD](V39b-uszy.FCStd) · [Portret](portret.png) · [Skos Oli i wynik](skos-z-Ola.png) · [V38, V39 i V39b w obu profilach](oba-profile-V38-V39-V39b.png) · [Porównanie przodu i obu skosów](przod-i-skosy.png)

## Zmiana widoczna w profilu

Nasady zachowują położenie. Powyżej nich wysunięcie narasta stopniowo, przez środkową część ucha prawie równomiernie. W obu bokach przedni brzeg jest prostszy, a z tyłu pozostaje niewielkie zaokrąglenie przed czubkiem.

| Pomiar | V38 | V39 | Wybrany V39b |
|---|---:|---:|---:|
| Oś czubka względem pionu, skos Oli | 20,0° | 14,4° | 14,4° |
| Ten sam skos, ręczny znacznik na czubku | 22,0° | 16,6° | 16,6° |
| Przedni brzeg, odchylenie od cięciwy w obu profilach | 0,44–0,46 mm | 0,90–0,92 mm | 0,26–0,27 mm |
| Tylny brzeg, odchylenie od cięciwy w obu profilach | 1,38–1,41 mm | 1,81–1,84 mm | 1,13–1,15 mm |

Na zdjęciu Oli ręczne punkty dają 13,8° w rzucie. W CAD pierwszą oś poprowadzono od środka najwyższych pikseli zaokrąglonego czubka do połowy widocznej nasady. Druga oś śledzi punkt wskazany ręcznie na V38. Oba pomiary używają tych samych końców nasady. Profil oceniono na obrysie rzeczywistej geometrii każdej strony między Z 220 a 237 mm, na jednakowych wysokościach. Wysokość czubków i ich rozstaw 140,64 mm pozostają takie jak w V38. Różnica obrysu na wprost w renderze 1150 × 1080 wyniosła jeden piksel.

## Trzy zmienione druki

Maska obejmuje obie zewnętrzne małżowiny i wnęki. Poniżej uszu zachowano trójkąty V38, w tym pyszczek. Do maski V39b pasują dwie odpowiadające jej wkładki V39b. Pliki STL zapisano w orientacjach stołu używanych dla tych części.

| Część | STL |
|---|---|
| Maska z oboma uszami | [Ola_Cranium](STL-zmienione/Ola_Cranium.stl) |
| Lewa wkładka | [Ola_Ear_Inlay_L](STL-zmienione/Ola_Ear_Inlay_L.stl) |
| Prawa wkładka | [Ola_Ear_Inlay_R](STL-zmienione/Ola_Ear_Inlay_R.stl) |

Sprawdzono każdą wkładkę względem wnęki z ponownie otwartego złożenia. W całym ruchu od przodu minimalny prześwit wzdłuż osi X wynosi **0,058 mm po lewej i 0,065 mm po prawej**. W 11 położeniach od −25 mm do osadzenia objętość przenikania wynosi 0 mm³. Każdy z trzech STL jest zamknięty i składa się z jednej bryły. Kontrola przecięć objęła zmienioną strefę maski z sąsiednimi trójkątami i całe wkładki w orientacji stołu. W prawej wkładce poprawiono przekątną mikroskopijnego fragmentu siatki odziedziczonego z V38. Wszystkie jego punkty brzegowe zachowano.

Złożenie FreeCAD ma 655 obiektów. Widoki wykorzystują odczytane ponownie maskę, obie wkładki i wygląd modułu Pololu z V38. **Do pierwszej przymiarki całej głowy pozostaje wskazany V35b** z commitu `c40427e6`. V39b dziedziczy z V38 lokalną ściankę policzka 0,993 mm. Podane prześwity są wynikami cyfrowymi.

[Pomiary i identyfikacja siatek](pomiary.json) · [Sumy SHA-256](SHA256SUMS.txt) · [Zachowany V39](../ocena-wygladu-V39/START.md)
