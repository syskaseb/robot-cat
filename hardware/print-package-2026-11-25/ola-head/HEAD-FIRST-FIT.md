# Głowa według projektu Oli

[Złożenie FreeCAD](whole-cat26-ola-head.FCStd) · [Wzór Oli i dwa złożenia CAD](comparison/porownanie-skos.png) · [Przód](comparison/przod.png) · [Profil](comparison/profil.png) · [Drugi profil](comparison/lewy.png) · [Tylny skos](comparison/kark.png) · [Osiem widoków robota](comparison/osiem-ujec.png) · [Indeks części](head-print-index.json)

W jednej grafitowej masce uformowano czoło zwężające się ku nosowi, skronie, policzki, dwie poduszeczki pyska z rynienką pod nosem oraz cofnięty podbródek. Płytkie równoległe nacięcia pod nosem zostały usunięte. Zagłębienia uszu mają osobne ciepłobrązowe wkładki. Za dwoma bursztynowymi pierścieniami pozostają rzeczywiste urządzenia. Od przodu kamera znajduje się po lewej stronie obrazu, a moduł ToF po prawej.

**Kark ma trzy współpracujące powierzchnie.** Krótki okap stanowi część tyłu czaszki i porusza się z jej pochyleniem. Pod nim biegnie łuk zespolony z osłoną siodła obrotu, z miejscem dla pełnej taśmy CSI. Zewnętrzna nasada schodzi na grzbiet i jest jednym wydrukiem z przednim poszyciem, mocowanym na czterech oryginalnych sprężystych językach. Z lewej strony to samo przednie poszycie zawija się ku tyłowi policzka i osłania sworzeń oraz korpus serwa. Fabryczny przewód biegnie po wewnętrznej stronie powrotu. Profil wybrania uwzględnia jednoczesny obrót o ±20° i pochylenie o ±10°.

W zestawieniu ukośnym oczy CAD mają bardziej okrągły obrys niż oczy Oli. Z bliska widać prostokątne lica sensorów oraz podział między maską, tyłem głowy i osłoną karku. Z tylnego skosu widać cienką krawędź lewej osłony, a pod jej dolną krawędzią pozostaje wąski prześwit ruchowy. Od dołu pozostaje dostęp montażowy do zawieszenia głowy. Pojedyncze ujęcie Oli daje podstawę do porównania proporcji widocznej twarzy. Drugi bok i kark opracowano dla rzeczywistego mechanizmu.

### Części do przymiarki

Indeks obejmuje **11 zamienników w miejsce 13 wcześniejszych druków**. Wymienia nazwy starych części, materiały, orientacje i sumy SHA-256. Maska zastępuje również oba dawne osobne uszy. Pozostają oryginalny nośnik optyki, zaczep parkowania taśmy i komplet mocowań. Najszersze poszycie z karkiem zajmuje **205,91 × 230,11 × 110,32 mm** po doliczeniu 8 mm brimu na stronę i 8 mm na wysokość podpór. Pliki STL zawierają bryły w orientacji do przymiarki.

1. Na otwartym korpusie osadź ruchomą osłonę na oryginalnym siodle yaw. Przeprowadź pełne fabryczne wtyki przed zamknięciem siodeł. Włóż wał oraz jego poprzeczne mocowanie od dołu, przed zamontowaniem optyki. Zostaw przednie poszycie zdjęte na czas dostępu do napędu i śrub.
2. Na stole przymierz od przodu obie ciemne oprawy, bursztynowe pierścienie, wkładki uszu i nos z kołkiem. Od tyłu wsuń nośnik z zamontowanymi urządzeniami i pełnymi śrubami. Skontroluj oba otwory ToF oraz położenie soczewki kamery. Oczyść gniazda nakrętek i podkładek.
3. Nałóż tył głowy po osi X. Zastosuj istniejące boczne i osiowe zestawy M2×16, zachowując dostęp narzędzia i źródłową kolejność przy łożyskowaniu. Przed zamknięciem tyłu wprowadź całą taśmę CSI do kamery i ułóż ją w dotychczasowym prowadzeniu. Zamontuj zespół na mechanizmie. Przy głowie w położeniu neutralnym opuść przednie poszycie z nasadą karku na jego cztery języki.
4. Do ponownego dostępu do napędu najpierw zdejmij przednie poszycie razem z boczną osłoną. Bez zasilania sprawdź swobodne zakładanie i zdejmowanie poszycia, przesuw taśmy, faktyczne luzy w załamaniach obu osi oraz osadzenie opraw. Punktowe klejenie wkładek wykonaj po przymiarce, poza polami optycznymi. Optykę w wydrukowanej głowie trzeba sprawdzić również podczas późniejszego uruchomienia.

Najciaśniejszy zmierzony odstęp maski od nowego łuku siodła wynosi 0,31 mm. Na istniejącym styku osłony yaw z poszyciem odległości w neutralnym i w skrajnych skrętach wynoszą 0,18–0,19 mm. Dokładność druku i ugięcie mocowań mogą zużyć ten luz. Przy ręcznej przymiarce najpierw sprawdź właśnie te dwa miejsca.

Przy porównaniu pełnego materiału PETG o gęstości 1,27 g/cm³ ruchome druki na osi pochylenia mają około 338 g wobec 262 g w wersji `2eab1e8a`. Dla pochylenia −10° daje to około 1,48 wobec 1,11 kgf·cm od samych druków. Nieruchomą nasadę nosi korpus. Rzeczywista masa wydruków, moment pod obciążeniem, luzy łożyskowania, taśmy i przekładni oraz wytrzymałość języków wymagają fizycznej przymiarki.

[Sprawdzenie złożenia i obrazów](native-head-readback.json) · [Ruch, optyka i obciążenie](head-delta-checks.json) · [Drogi montażu](head-bench-assembly.json) · [Widoczność szczelin](head-seam-rays.json)
