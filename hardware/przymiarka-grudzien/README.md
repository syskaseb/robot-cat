# Mruczek — kołnierz 12.12

[Złożenie do przymiarki](Mruczek-kolnierz.FCStd) zawiera [nowy stały kołnierz](Kolnierz_staly.stl).
Zastępuje wcześniejszy kołnierz w stosunku 1 do 1. Cztery otwory nad wtykiem
skrętu głowy i występami pokładu zamyka wspólna powierzchnia.
W sześciu przekrojach pionowych nad otworami grubość wynosi 1,41–2,16 mm.
Na obrzeżu obok dotyku jest lokalnie około 0,90 mm. Przy przymiarce
sprawdź osadzenie wtyku YAW, przewodu i płytki TTP223 oraz cztery zatrzaski.
Luz modelowy przy płytce to 0,247 mm. Po zamknięciu sprawdź reakcję dotyku
w ramach prób elektroniki. Skrypt `dach.py` odtwarza wersję z pliku 10.12
w katalogu z wolną nazwą wyjściową `Mruczek-kolnierz.FCStd`.

## Mruczek — cztery zamienniki do przymiarki 10.12

[Całe złożenie FreeCAD](Mruczek-grudzien.FCStd) wymaga Git LFS. Źródłem jest
`e25c4b34`, plik z ogonem członowym i cztery wiersze z
[wykazu I24](../glowa-od-nowa/DRUK-PRZYMIARKA.csv). Wymień po jednej sztuce.
Pozostałe druki, obie osie głowy, wszystkie śruby i pozycje modułów poza W044
pozostają bez zmian. **Przymiarka bez zasilania.**

| Zamiennik | Gabaryt z rezerwą X × Y × Z [mm] | Wynik w modelu |
|---|---|---|
| [24S_FrontServiceDeck](24S_FrontServiceDeck.stl) | 103,763 × 199,350 × 64,450 | TTP223 ma 0,32 mm do pokładu i 0,247 mm do kołnierza |
| [Podstawa](Podstawa.stl) | 218,571 × 235,979 × 146,014 | W044 spoczywa na mostku. Po bokach 0,15 mm, do W045 1,90 mm |
| [Taca](Taca.stl) | 222,540 × 204,105 × 134,791 | Trzy piny BUS mają co najmniej 0,787 mm przy pionowym wsuwaniu |
| [Potylica](Potylica.stl) | 216,883 × 185,763 × 119,906 | Dolna granica luzu do korpusu MG92B 3,23 mm, do ruchomego osprzętu 2,79 mm |

Wymiary zaokrąglono w górę do 0,001 mm. Pozostaw orientacje STL,
przesuń na stół bez obrotu. Doliczono łącznie 16 mm w X i Y oraz 8 mm w Z
na brim i podpory. Przed drukiem potwierdź rzeczywisty obrys z podporami w 256³ mm.
Usuń materiał podporowy szczególnie z kanału pod mostkiem i z wybrania na piny.

## Montaż i sprawdzenie na stole

1. **RL przed tacą.** Zostaw W045 na razie poza gniazdem. Przełóż jedną
   dodatkową opaskę o języku do 2,5 × 1 mm w poprzek pod mostkiem przy
   X = 79,75, Z = 49,25…50,25. W modelu na prostym odcinku zostaje 0,52 mm.
   Wprowadź W044 od góry, dźwigniami do góry. Spód złączki jest na Z = 53 mm
   (+4,8 mm), bez wycinania skośnego poszycia. Pierwsze prowadnice zachowują
   rozstaw, druga stopka jest przy X = 85…88,5. Sprawdź równomierne oparcie.
   Ułóż przewody od F_RL.in i P_REAR.3, obsłuż obie dźwignie przed spięciem.
   Opaskę poprowadź na nieruchomym środku, główkę po stronie −Y (rezerwa
   5,5 × 5,4 × 5 mm). Nie obejmuj dźwigni. Potem osadź W045.
   Sprawdź utrzymanie bez ciągnięcia za przewody. Model złączki jest prostopadłościanem.
   Sprawdzono pionowe dojście 20,1 mm ponad nią i po 15 mm przy obu wyjściach
   (okna 4 × 5 mm), bez pełnej trajektorii dźwigni. Na realnej MTA sprawdź oba
   fabryczne końce i zasięg po podniesieniu złączki. Nie przyjmuj 84,5 mm dla RL.
2. **BUS.** Przed wstawieniem tacy opuść płytkę prosto na cztery zachowane
   punkty mocowania. Trzy końcówki wchodzą nad wspólne wybranie X = 176,3…184,1,
   Y od 45,35, dno Z = 161,6. Pozostaje 1,55 mm materiału pod wybraniem.
   Sprawdź, czy PCB siada płasko bez docisku nakrętkami. Porównaj luty i wysokość
   pinów z egzemplarzem. Szczególnie sprawdź sąsiedni pin przy X ≈ 193,
   Y ≈ 47,4. Jego luz do niezmienionego zaokrąglonego mocowania wynosi
   tylko **0,179 mm**. Przejście ostatnich 20 mm wszystkich 116 brył obsady
   względem tacy daje co najmniej 0,072 mm w teście obwiedni. Wewnętrzne nakładanie obsady i PCB w źródle pozostało.
   [Tor tacy](../print-package-2026-11-25/s0-keyless/ogon-czlonowy/START_HERE.md)
   przy TY −15°, ostatnie 20 mm pionowo. Dla tego odcinka sama taca ma co
   najmniej 10 mm od W044. Dalej na torze dolna granica Z tacy to 74,22 mm. Obserwuj wiązki na całej drodze.
3. **Dotyk.** Osadź pokład. Otwór przechodzi przez płytę, a mostek po stronie
   −Y utrzymuje odcinek, który po prostym wycięciu byłby luźny.
   Sprawdź boczną ściankę uchwytu pary YAW przy Y = −30,32
   (nominalnie ok. 0,79 mm do wtyku). Osadź TTP223 w oryginalnym gnieździe
   kołnierza powierzchnią dotykową do góry. Przed opuszczeniem zespołu
   przeprowadź przewód Grove poza językami. Sprawdź powrót zatrzasków i brak
   docisku płytki lub przewodu. Model TTP223 ma 25 × 20 × 8 mm.
4. **Głowa.** Zachowaj [kolejność I24](../glowa-od-nowa/iteracje/24-montaz-szyi/README.md).
   Dolny wewnętrzny brzeg potylicy kończy się teraz na X = −151 w pasie
   |Y| ≤ 28 mm. Ubyło 1137 mm³, najniższe Z wzrosło z 85 do 85,8 mm.
   Poza tym miejscem zachowano siatkę osłony. Sprawdź ręcznie podpartą
   głowę w kombinacjach ±20° skrętu i ±10° pochylenia, z CSI, ToF i JR.
   Przerwij przy tarciu, napinaniu przewodu albo poluzowaniu mocowania.

## Odtworzenie z katalogu pakietu

Python 3.14, cadquery-ocp 8.0.1.0.0, manifold3d 3.5.2, trimesh 5.0.0,
NumPy 2.5.2 i SciPy 1.18.1. Potrzebne lokalne obiekty Git rewizji źródłowej.
Odtworzenie nadpisuje lokalne wyniki. Pośrednie trzy pliki BRP i head.bms
są potrzebne tylko między pierwszym a drugim poleceniem.

```sh
python -B build.py
python -B pack.py
python -B check.py
```

Do samego sprawdzenia gotowego pakietu wystarczy ostatnie polecenie.
Dodatkowo uruchom `python -B native.py` interpreterem z katalogu bin FreeCAD 1.1.3.
Test otwiera dokument bez GUI. Zapis BRep jest odczytywany z położeniem XML
zamiast podwójnego przesunięcia. W044 ma zgodne położenie w obu zapisach.
STL powstają z oryginalnych siatek druku, bryły z oryginalnych BRep tymi
samymi operacjami. Różnica ok. 4 mm³ pokładu między formatami występowała
już w źródle. W podstawie pozostaje pierwotna zamknięta pustka 0,296 mm³
po przeciwnej stronie. Każdy wydruk ma jedną dodatnią bryłę.

### Zakres decyzji LL18

Cel obejmował cztery zamienniki w jednym złożeniu z zachowaniem mocowań,
przewodów i ruchu. Pierwszym testem były przecięcia z 9.12 według
[opisu źródła](../README.md) i przekroje wspólnych przestrzeni.
Przyczyny to płyta w gnieździe dotyku, skośne poszycie pod RL,
trzy piny w podporze i dolny brzeg przy mechanizmie. Dlatego tylko RL
zmienia wysokość, pozostałe poprawki dotyczą druków w miejscu kolizji.

`motion.py` sprawdza pustą przestrzeń w obu odczytach potylicy.
FreeCAD 1.1.3 odczytał 454 obiekty i zamknięte 303 166 trójkątów potylicy.
Suma z tych trójkątów w podwójnej precyzji wynosi 141 855,857 mm³, tak jak
w STL. Wbudowane Mesh.Volume wskazuje 141 891,234 mm³.

Test ruchu odwraca ruch dla naroży obwiedni części serwa, orczyka, kluczy i śrub.
Wokół Z stosuje punkt (−130, 0, 127), wokół lokalnej Y (−159, 0, 121).
Od dolnego oszacowania odejmuje możliwe przemieszczenie do połowy kroku
0,5° na każdej osi. Wyniki dotyczą całych przedziałów dla tych brył.
Nie stanowią odbioru przewodów, sprężystości, wytrzymałości ani całego robota.
