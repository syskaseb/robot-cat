"""Model jednej ramki na trzech JR. Wyłącznie pamięć procesu, bez zegara i urządzeń."""

import argparse
import sys


AXES = ("HY", "HP", "TY")
# Parametry fikcyjnego stanowiska, bez kalibracji MG92B.
FRAME_US = 20_000
MIN_PULSE_US = 1450
MAX_PULSE_US = 1550


class FakePwm:
    """Stan ustalony przy zasilonej logice Pi/PCA. None oznacza kanał FULL_OFF."""

    def __init__(self):
        self.oe_high = True
        self.s1_on = False
        self.registers = [None] * len(AXES)

    def jr_frame(self):
        if self.oe_high or not self.s1_on:
            return (None,) * len(AXES)
        return tuple(self.registers)


def identify(board, channel, pulse_us, *, arm_fake=False):
    if type(channel) is not int or channel not in range(len(AXES)):
        raise ValueError("Wybierz jeden kanał 0, 1 lub 2.")
    if type(pulse_us) is not int or not MIN_PULSE_US <= pulse_us <= MAX_PULSE_US:
        raise ValueError(f"W fikcyjnej próbie podaj całkowite {MIN_PULSE_US}–{MAX_PULSE_US} µs.")
    if not arm_fake:
        return None

    board.oe_high = True
    try:
        board.registers[:] = [None] * len(AXES)
        if not board.s1_on:
            raise ValueError("Fikcyjne S1 jest wyłączone. Wymagane ponowne jawne uzbrojenie.")
        board.registers[channel] = pulse_us
        board.oe_high = False
        return board.jr_frame()
    finally:
        board.oe_high = True
        board.registers[:] = [None] * len(AXES)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--channel", type=int, required=True, choices=range(len(AXES)), action="append")
    parser.add_argument("--pulse-us", type=int, required=True, action="append", help="wartość fikcyjnej próby w µs")
    parser.add_argument("--arm-fake", action="store_true", help="pokaż jedną ramkę w pamięci")
    args = parser.parse_args()
    if len(args.channel) != 1 or len(args.pulse_us) != 1:
        parser.error("Podaj jeden kanał i jedną szerokość impulsu.")
    channel, pulse_us = args.channel[0], args.pulse_us[0]
    board = FakePwm()
    board.s1_on = True
    try:
        frame = identify(board, channel, pulse_us, arm_fake=args.arm_fake)
    except ValueError as error:
        parser.error(str(error))
    print(f"OFFLINE · {AXES[channel]} / CH{channel} · {pulse_us} µs · "
          f"fikcyjny okres {FRAME_US} µs")
    if frame is None:
        print("Podgląd. Bez uzbrojenia i bez zapisu rejestrów.")
    else:
        print("Jedna modelowa ramka JR (HY, HP, TY):", frame)
        print("Koniec próby w pamięci. /OE HIGH, trzy kanały FULL_OFF. Sprzęt niesprawdzony.")


if __name__ == "__main__":
    main()
