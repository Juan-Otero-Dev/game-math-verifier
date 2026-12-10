"""Load a game file: the par sheet the maker publishes and the reels the device actually ships."""
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Game:
    name: str
    par_reels: tuple    # the reel strips on the par sheet, the document the math is approved from
    device_reels: tuple  # the reel strips inside the machine, which is what players actually face
    paytable: tuple      # listed from the biggest win down, so the first line that matches is the win


def load(path):
    """Read a game file and refuse one that cannot be checked: reels that do not line up, or a paytable that names a
    symbol on no reel."""
    raw = json.loads(Path(path).read_text())
    game = Game(
        name=raw["name"],
        par_reels=tuple(tuple(strip.split()) for strip in raw["par_sheet"]["reels"]),
        device_reels=tuple(tuple(strip.split()) for strip in raw["device"]["reels"]),
        paytable=tuple(raw["paytable"]),
    )
    reels = len(game.par_reels)
    if len(game.device_reels) != reels:
        raise ValueError(f"{path}: the par sheet has {reels} reels and the device has {len(game.device_reels)}")
    symbols = {s for strip in game.par_reels + game.device_reels for s in strip} | {"*"}
    for entry in game.paytable:
        if len(entry["line"]) != reels:
            raise ValueError(f"{path}: the paytable line {entry['line']} does not cover {reels} reels")
        unknown = set(entry["line"]) - symbols
        if unknown:
            raise ValueError(f"{path}: the paytable names {sorted(unknown)}, which is on no reel")
    return game
