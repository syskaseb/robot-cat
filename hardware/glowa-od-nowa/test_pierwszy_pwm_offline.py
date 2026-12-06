import unittest
from unittest.mock import patch

from pierwszy_pwm_offline import FakePwm, identify


class FirstPwmTests(unittest.TestCase):
    def setUp(self):
        self.board = FakePwm()
        self.board.s1_on = True
        self.board.registers[:] = [1470, 1490, 1530]

    def test_preview_and_invalid_inputs_preserve_registers(self):
        self.assertIsNone(identify(self.board, 0, 1475))
        for channel, pulse in ((-1, 1500), (3, 1500), (False, 1500), (1, 1449),
                               (1, 1551), (1, 1500.5)):
            with self.subTest(channel=channel, pulse=pulse), self.assertRaises(ValueError):
                identify(self.board, channel, pulse, arm_fake=True)
        self.assertEqual(self.board.registers, [1470, 1490, 1530])
        self.assertTrue(self.board.oe_high)

    def test_each_channel_alone_despite_stale_registers(self):
        for channel, pulse in enumerate((1450, 1480, 1550)):
            with self.subTest(channel=channel):
                self.board.registers[:] = [1470, 1490, 1530]
                expected = [None, None, None]
                expected[channel] = pulse
                self.assertEqual(identify(self.board, channel, pulse, arm_fake=True), tuple(expected))
                self.assertTrue(self.board.oe_high)
                self.assertEqual(self.board.registers, [None, None, None])

    def test_arming_with_s1_off_does_not_queue_a_command(self):
        self.board.s1_on = False
        with self.assertRaises(ValueError):
            identify(self.board, 2, 1475, arm_fake=True)
        self.board.s1_on = True
        self.assertTrue(self.board.oe_high)
        self.assertEqual(self.board.jr_frame(), (None, None, None))

    def test_interrupted_frame_disarms_in_model(self):
        with patch.object(self.board, "jr_frame", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                identify(self.board, 1, 1475, arm_fake=True)
        self.assertTrue(self.board.oe_high)
        self.assertEqual(self.board.registers, [None, None, None])

    def test_unobserved_s1_cycle_can_restore_old_pulse_before_cleanup(self):
        self.board.registers[:] = [None, 1475, None]
        self.board.oe_high = False
        self.board.s1_on = False
        self.assertEqual(self.board.jr_frame(), (None, None, None))
        self.board.s1_on = True
        self.assertEqual(self.board.jr_frame(), (None, 1475, None))


if __name__ == "__main__":
    unittest.main()
