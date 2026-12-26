"""Arno Ultimate ceiling fan button codes."""

from enum import IntEnum

from ....commands.arno_fan import ArnoFanCommand


class ArnoUltimateButton(IntEnum):
    """Buttons of the Arno Ultimate remote, tried on the VX10 only.

    Values are the button byte of the frame. The remote ID is set by the four
    levers under the battery cover: 0xEF with all of them down, and 0xE7, 0xEB,
    0xED, or 0xEE with only lever 1, 2, 3, or 4 up.
    """

    DECREASE = 0xF0
    DIRECTION = 0x33
    INCREASE = 0x0F
    LIGHT = 0x55
    POWER = 0xAA
    SLEEP = 0x66
    TIMER = 0xCC

    def to_command(self, *, remote_id: int) -> ArnoFanCommand:
        """Build an Arno fan command for this button and remote."""
        return ArnoFanCommand(remote_id=remote_id, button=self.value)
