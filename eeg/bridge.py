"""HandPilot komut önizlemesi. Araç istemcisi, seri port veya HTTP kullanmaz."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from handpilot import config
from handpilot.controller import DriveCommand, STOP


def preview(direction: str) -> DriveCommand:
    # Tek deneme = tek karar. Eski bir hareketi sonraki denemeye taşıma.
    if direction == "GERİ":
        return DriveCommand(-1, config.SPEED_MIN, "N", "eeg_reverse")
    if direction in ("SOL", "SAĞ") and config.TURN_STARTS_FORWARD:
        turn = "L" if direction == "SOL" else "R"
        return DriveCommand(1, config.SPEED_MIN, turn, "eeg_curve")
    if direction == "İLERİ":
        return DriveCommand(1, config.SPEED_MIN, "N", "eeg_forward")
    return STOP


def describe(direction: str) -> str:
    cmd = preview(direction)
    return f"d={cmd.d}  s={cmd.speed}  t={cmd.turn}"
