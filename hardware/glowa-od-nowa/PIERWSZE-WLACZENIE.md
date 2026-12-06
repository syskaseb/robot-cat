# Pierwsze włączenie prototypu — karta dwóch osób

Stan: procedura do wykonania, nie protokół wykonanego testu. Jedna osoba obsługuje wyłączniki, druga odczytuje i zapisuje wyniki. Nie używać tej karty jako zgody na chodzenie robota.

[Bateria, oba złącza i zdejmowany mostek — kolejność przymiarki](../print-package-2026-11-25/s0-keyless/wymiana-baterii/START_HERE.md)

1. Bez baterii, balansera i USB sprawdzić zamocowanie, polaryzację, izolację oczek i bezpieczniki według [aktualizacji Carlinga](../print-package-2026-11-25/s0-keyless/ZASILANIE.md) oraz [mapy](../print-package-2026-11-25/source/POLACZENIA.csv). BAT+ → XT60 → F0 30 A → S0 → rozdział (z POST_F0 przed S0). S0 nie zastępuje F0. Sprawdzić rozłączanie i brak zwarcia w odłączonej wiązce. Przed założeniem pokrywy wykonać [przymiarkę podstawy, tacy i tylnej osłony przy osadzonym Carlingu oraz pełny ruch ogona](../print-package-2026-11-25/s0-keyless/zamkniecie-tylu/START_HERE.md). Po ułożeniu wiązki sprawdzić odstęp osłony LINE od E1 i MTA RR. Gdy coś nie pasuje, nie włączać.
2. Na stabilnej podporze, z odłączonymi odbiornikami, S0 i S1 wyłączone. Pierwsze zasilenie torów najlepiej wykonać z zasilacza serwisowego z ograniczeniem prądu zamiast akumulatora. Nie wpinać amperomierza równolegle do źródła. Załączyć S0 przy S1 OFF. Woltomierzem sprawdzić biegunowość i napięcie na końcu kabla Pi (W079/W080; adapter pomiarowy USB-C), nie tylko na przetwornicy. MAIN nominalnie 5,10 V. AUX nominalnie 6 V na P_AUX.2 względem GND; sprawdzić przy zasilonej odpowiedniej gałęzi, nadal bez serw. Sprawdzić, które wyjścia S1 rzeczywiście odłącza. Nie zakładać, że gasi całego robota.
3. Rozbieżna polaryzacja, nieoczekiwane napięcie, grzanie, zapach albo zadziałanie zabezpieczenia: wyłączyć i znaleźć przyczynę, nie zwiększać bezpiecznika. Odłączać źródło przed każdą zmianą połączeń.
4. Po poprawnych pomiarach uruchomić Pi przy odłączonych napędach, bez automatycznego chodu. Sprawdzić stabilny start i kamerę/ToF. Osobno uruchomić napędy z łapami nad stołem, od znanej pozycji i małego ruchu jednej osi. Osoba przy wyłączniku obserwuje wiązkę, zatrzymuje próbę przy naprężeniu, blokowaniu osi albo restarcie Pi. Próba chodzenia i nośności to osobny etap.

| Zapis z egzemplarza | Wynik |
|---|---|
| Izolacja LINE/E1, F0, ciągłość i działanie S0/S1 | nie sprawdzono |
| MAIN na wtyku Pi / polaryzacja | nie zmierzono |
| AUX na P_AUX / polaryzacja | nie zmierzono |
| Start Pi / pierwszy ruch na podporze | nie wykonano |
