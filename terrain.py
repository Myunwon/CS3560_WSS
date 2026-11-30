from dataclasses import dataclass


@dataclass(frozen=True)
class Terrain:
    name: str
    move: int
    water: int
    food: int


TERRAINS = {t.name: t for t in (
    Terrain("plains", 1, 1, 1),
    Terrain("forest", 2, 1, 2),
    Terrain("swamp", 3, 2, 2),
    Terrain("desert", 2, 3, 1),
    Terrain("mountain", 4, 2, 2),
)}

