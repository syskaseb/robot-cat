# Carling S0 — podstawa do przymiarki przy E1

[Pełne złożenie mocowania FCStd](Carling-E1.FCStd) · [Tylna podstawa STL, 1 szt.](STL/24S_RearBase_Carling_E1.stl) · [Spis druków](../../../glowa-od-nowa/DRUK-PRZYMIARKA.csv) · [Pomiary i pozycje](odbior.json)

Punktem odniesienia jest złożenie Carlinga z pakietu 25, w rewizji `9cac3c6b`. Plik FCStd służy do montażu S0. Wyłącznik, oba kompletne zakończenia TE 8-35109-0 i dwie śruby panelowe przesunięto o 2,90 mm w +Y, ku zewnętrznej stronie panelu. Obie podpory są częścią jednej tylnej podstawy. Do przymiarki pobierz tylko jeden wskazany STL podstawy.

| Odstęp w ponownie otwartym FCStd | Przed | Po |
|---|---:|---:|
| Osłona LINE do obrysu obsadzonej E1 | 0,238 mm | 3,138 mm |
| Osłona LOAD do tego samego obrysu | 4,000 mm | 6,900 mm |
| Osłona LINE do MTA RR po drugiej stronie | 5,992 mm | 3,128 mm |

**Ograniczenie zamknięcia korpusu.** Przymierzyć pustą tacę `24S_RearServiceDeck` do pustej podstawy przed montażem osprzętu. W zarejestrowanych pozycjach dwa opublikowane druki zajmują wspólnie 2779,69 mm³ przy tylnej ścianie (X od 211,09 do 216,85 mm). Poprzednia para zajmowała wspólnie 2780,04 mm³ w tym samym miejscu. Przy oporze przerwać osadzanie. Odbiór całego zamkniętego korpusu pozostaje otwarty.

## Przymiarka wyłącznika bez zasilania

1. Odłączyć baterię, balanser i USB. Zdjąć tylną osłonę. Zostawić dostęp do płyty i tacy od góry. Na stole osadzić oba oczka ze śrubami i izolacją, dźwignię skierować ku ogonowi. Przeciwne końce przewodów pozostawić swobodne na czas manewru.
2. Przy pustej zatoce opuścić wyłącznik 8 mm w kierunku przodu i 18 mm do wewnątrz względem końcowego położenia. Przytrzymać na wysokości osi otworów. W tej pozycji opuszczana taca mija końcówkę LOAD o 5,04 mm. Przy przykręconym wcześniej wyłączniku jej krawędź trafia w śrubę i osłonę LOAD. Najmniejszy obliczony odstęp przy wprowadzaniu wyłącznika do tej pozycji wynosi 1,36 mm od tulejki LINE do płytki PCA9685.
3. Po osadzeniu tacy przesunąć wyłącznik 8 mm ku ogonowi, potem 18 mm na zewnątrz, aż oprze się na obu podporach i dźwignia wyjdzie przez otwór. Założyć od zewnątrz obie podkładki 0,52 mm i dwie śruby #6-32 UNC × 3/8″. Od czoła korpusu do podkładki jest 5,38 mm, nominalne wkręcenie wynosi 3,625 mm. Każda podkładka opiera się na 27,03 mm² w CAD i 26,97 mm² na płaskiej powierzchni gotowego STL.
4. Ułożyć W076 od LINE do POST_F0 i W066 od LOAD do P_SYS.1, następnie osadzić pozostałe wyposażenie i przyłożyć osłonę. Minimalny wewnętrzny promień modelowanych przewodów Ø4,2 mm wynosi 25,2 mm. Na egzemplarzu sprawdzić ułożenie osłon po poruszeniu przewodami, odległość od E1 i MTA RR, oba położenia dźwigni i dostęp do XT60. Długości do cięcia ustalić po przymiarce. [Połączenia zasilania](../ZASILANIE.md)

Gotowy STL sprawdzono po ponownym odczycie. Siatka jest zamknięta i spójnie zorientowana, z zerem wykrytych par samoprzecięć. W orientacji podstawą na stole zajmuje z rezerwą 218,57 × 235,98 × 146,01 mm. Ruch dźwigni w modelu ±30° ma co najmniej 2,23 mm odstępu od osłon. Pomiary dotyczą nominalnego modelu wyłącznika i osłon zacisków.
