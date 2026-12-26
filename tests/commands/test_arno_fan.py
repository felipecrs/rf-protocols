"""Tests for Arno ceiling fan RF command encoding."""

import pytest

from rf_protocols import ModulationType
from rf_protocols.codes.arno.ultimate import ArnoUltimateButton
from rf_protocols.commands.arno_fan import ArnoFanCommand

_SYNC = 3807
_PREAMBLE = [-914, 1035]
_ONE = [-1370, 548]
_ZERO = [-365, 1553]
_END_GAP = -12_881


def test_arno_fan_command_rf_parameters() -> None:
    """The fan uses 433.92 MHz OOK, with the frames already in the timings."""
    cmd = ArnoFanCommand(remote_id=0xEF, button=0x55)
    assert cmd.frequency == 433_920_000
    assert cmd.modulation == ModulationType.OOK
    assert cmd.repeat_count == 0


@pytest.mark.parametrize(
    ("remote_id", "button", "bits"),
    [
        (0xEF, ArnoUltimateButton.LIGHT, "1110111101010101"),
        (0xE7, ArnoUltimateButton.POWER, "1110011110101010"),
    ],
)
def test_arno_fan_command_timings(
    remote_id: int,
    button: ArnoUltimateButton,
    bits: str,
) -> None:
    """A sync mark, 12 frames of a preamble and 16 bits MSB first, and a space."""
    frame = _PREAMBLE * 8
    for bit in bits:
        frame += _ONE if bit == "1" else _ZERO
    frame[-1] += _SYNC

    cmd = button.to_command(remote_id=remote_id)

    assert cmd.get_raw_timings() == [_SYNC, *frame * 12, _END_GAP]


def test_arno_ultimate_button_values() -> None:
    """Each button keeps the byte the remote sends."""
    assert {button.name: button.value for button in ArnoUltimateButton} == {
        "DECREASE": 0xF0,
        "DIRECTION": 0x33,
        "INCREASE": 0x0F,
        "LIGHT": 0x55,
        "POWER": 0xAA,
        "SLEEP": 0x66,
        "TIMER": 0xCC,
    }


@pytest.mark.parametrize("value", [0, 0xFF])
def test_arno_fan_command_accepts_byte_bounds(value: int) -> None:
    """Both ends of a byte are valid."""
    cmd = ArnoFanCommand(remote_id=value, button=value)
    assert (cmd.remote_id, cmd.button) == (value, value)


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"remote_id": -1, "button": 0}, "remote_id"),
        ({"remote_id": 0x100, "button": 0}, "remote_id"),
        ({"remote_id": 0, "button": -1}, "button"),
        ({"remote_id": 0, "button": 0x100}, "button"),
    ],
)
def test_arno_fan_command_rejects_invalid_parameters(
    kwargs: dict[str, int],
    message: str,
) -> None:
    """Constructor rejects values that don't fit in a byte."""
    with pytest.raises(ValueError, match=message):
        ArnoFanCommand(**kwargs)
