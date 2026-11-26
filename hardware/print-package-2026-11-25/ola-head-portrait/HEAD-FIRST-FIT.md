# Poprawiona twarz według projektu Oli

[Złożenie FreeCAD](whole-cat26-ola-head-portrait.FCStd) · [Porównanie 3/4, przód i profil](comparison/porownanie-twarzy.png) · [Osiem widoków](comparison/osiem-ujec.png) · [Przekroje optyki](comparison/przekroj-optyki.png) · [Przekroje ucha](comparison/przekroje-ucha.png) · [Indeks STL](head-print-index.json)

Geometria twarzy wyrasta z pełnej kopuły. Zewnętrzne łuki uszu i ich oś są ukształtowane niezależnie od kierunku wlotu. Brązowe wkładki leżą we wklęsłych wnękach. Zewnętrzna część wlotu schodzi o około 3,1 mm niżej względem 7f4853ef i o około 8,5 mm niżej względem c07941ad. Pozycje czubków pozostają takie same. Zewnętrzny obrys wznosi się płynniej wzdłuż dalszego ucha. Płytkie, szerokie przejście na czole zbiega ku mostkowi. Ciemna górna powieka łagodniej zwęża się przy nosie, a jej dolny brzeg przechodzi w policzek. Grafitowy policzek prowadzi do dwóch zaokrąglonych części pyska i krótkiej żuchwy. W czarnych środkach oczu są rzeczywiste urządzenia, kamera po lewej stronie obrazu od przodu i ToF po prawej.

Złożenie wykorzystuje mechanikę, przednią osłonę i kark z [wersji d12b930e](../ola-head/whole-cat26-ola-head.FCStd). Zdjęcie Oli i oba modele zestawiono z podobnego kierunku, w przybliżeniu wyrównując rozstaw środków oczu i położenie nosa. W środku planszy jest odebrana wersja 7f4853ef. Ujęcie odniesienia wyznacza kształt w rzucie. W widoku CAD wlot bliższego ucha nadal kończy się nieco wyżej niż na wzorze Oli. Obrys wokół rzeczywistych sensorów jest okrąglejszy. Widać też prostokątne okna sensorów, krawędzie osobnych opraw i mocowania mechanizmu.

Do zestawu przewidziano matowy ciemny grafit neutralny na maskę, prawie czarny grafit na oprawy oczu, ciepły brąz prawie czarny na małżowiny, przygaszony złotobrązowy bursztyn na tęczówki i ciemny brąz z odcieniem brązu metalicznego na nos. Barwy w pliku FreeCAD i podglądach pokazują zamierzoną relację jasności. Odcień filamentu zależy od partii tworzywa i wykończenia wydruku.

Największy nowy wydruk, maska, z przyjętym zapasem na brim i podpory zajmuje 183,10 × 181,69 × 98,01 mm.

1. Przygotuj części według indeksu. W porównaniu z 7f4853ef zmieniły się maska i dwie wkładki uszu. Odcienie oraz geometria opraw, tęczówek i nosa pochodzą z 7f4853ef. Pozycje odziedziczone z d12b930e wskazują pliki źródłowe. Oczyść gniazda opraw, wkładek i tylnego osadzenia maski.
2. Na stole włóż ciemne oprawy od przodu i przymierz w nich bursztynowe tęczówki. Przymierz nos i wkładki. Wsuń od tyłu oryginalny nośnik z pełną kamerą i ToF. Sprawdź oba okna ToF i otwór kamery przed klejeniem elementów dekoracyjnych.
3. Zamknij głowę na oryginalnych mocowaniach zgodnie z [kolejnością montażu poprzedniej wersji](../ola-head/HEAD-FIRST-FIT.md). Przy głowie w neutralnym położeniu załóż istniejące poszycie. Bez zasilania sprawdź ruch ±20° w skręcie i ±10° w pochyleniu oraz przejście taśmy CSI i fabrycznych przewodów.
4. Obserwuj położenie przewodów przy uchylaniu głowy oraz osadzenie czujników w oczach. Bliski odcinek fabrycznego przewodu serwa porusza się z siodłem skrętu. Sprawdzenie obejmuje odstęp od tego odcinka oraz miejsca zajęte przez taśmę CSI w pięciu ustawieniach źródłowych. Wolny odcinek przewodu między siodłem a korpusem wymaga przymiarki ugięcia i zapasu długości. Zważ gotową głowę z wyposażeniem przed próbą napędu. Zastosowanie pełnego PETG w porównaniu mas jest wspólnym założeniem obliczeń.

[Weryfikacja geometrii i ruchu](head-delta-checks.json) · [Odczyt złożenia](native-head-readback.json)
