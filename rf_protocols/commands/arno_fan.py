"""Encoder for Arno ceiling fan RF remotes.

433.92 MHz OOK, tried on an Arno Ultimate VX10 only. A press is a sync mark, the
same frame repeated, and a closing space. A frame is 8 preamble pairs and then 16
bits, the first byte being the ID of the remote and the second the button.
Preamble pairs and bits are a space followed by a mark: a long space and a short
mark is a one, a short space and a long mark is a zero. The sync mark of the next
frame is part of the mark of the last bit.
"""

from __future__ import annotations

from typing import override

from . import ModulationType, RadioFrequencyCommand

_FREQUENCY = 433_920_000
# The fan counts a long press of the remote once, so extra frames are a margin for
# a weak signal and don't toggle twice.
_FRAME_COUNT = 12


class ArnoFanCommand(RadioFrequencyCommand):
    """Encode one press of a button of an Arno ceiling fan remote."""

    remote_id: int
    button: int

    def __init__(self, *, remote_id: int, button: int) -> None:
        """Initialize the command with an 8-bit remote ID and button code."""
        if not 0 <= remote_id <= 0xFF:
            raise ValueError("remote_id must be in range 0..255 (8-bit)")
        if not 0 <= button <= 0xFF:
            raise ValueError("button must be in range 0..255 (8-bit)")

        super().__init__(frequency=_FREQUENCY, modulation=ModulationType.OOK)
        self.remote_id = remote_id
        self.button = button

    @override
    def get_raw_timings(self) -> list[int]:
        """Compute the sync mark, all the frames and the closing space.

        The frames are part of the timings, so no transmitter adds a gap between
        them.
        """
        sync_us = 3807
        # The length of the closing space the fan was tried with
        end_gap_us = 12_881
        preamble = [-914, 1035]
        one = [-1370, 548]
        zero = [-365, 1553]

        word = self.remote_id << 8 | self.button
        frame = preamble * 8
        for shift in reversed(range(16)):
            frame += one if word >> shift & 1 else zero
        frame[-1] += sync_us

        return [sync_us, *frame * _FRAME_COUNT, -end_gap_us]
