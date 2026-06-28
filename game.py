from pathlib import Path
from enum import Enum
from dataclasses import dataclass
from itertools import batched
from rich.table import Table



type BullPositionType = tuple[int, int] # row idx, col idx
type BullpenSolutionType = list[BullPositionType]
type NoSolutionType = None
type BullpenMapType = list[list[BullpenSquare]]


class BullpenGameDifficulty(Enum):
    EASY = 0
    HARD = 1
    EXTREME = 2
    
class BullpenTileCover(Enum):
    EMPTY = 0
    ROCK = 1
    @classmethod
    def from_str(cls, s: str):
        match s:
            case '.':
                return cls.EMPTY
            case 'x':
                return cls.ROCK
            case _:
                raise ValueError("Illegal Tile Cover")
    
@dataclass
class BullpenSquare:
    tile_color: int
    tile_cover: BullpenTileCover
    

class BullpenSolutionCheckFailureMode(Enum):
    INCORRECT_BULLS_IN_ROW = 0

# todo: should p make this a plural class
@dataclass
class BullpenSolutionFailure:
    failure_mode: BullpenSolutionCheckFailureMode
    info: str # todo: make this more rigid

@dataclass
class BullpenGame:
    difficulty: BullpenGameDifficulty
    map: BullpenMapType
    
    @staticmethod
    def _parse_bullpengame_str(gamestr: str) -> tuple[BullpenGameDifficulty, list[list[BullpenSquare]]]:
        lines = gamestr.splitlines()
        match lines[0].split('-')[1].upper():
            case 'E':
                difficulty = BullpenGameDifficulty.EASY
            case 'H':
                difficulty = BullpenGameDifficulty.HARD
        game_lines = lines[1:]
        game_data = []
        for line in game_lines:
            assert len(line) % 2 == 0
            
            game_data.append(
                [BullpenSquare(
                    int(x[0]),
                    BullpenTileCover.from_str(x[1])
                ) for x in batched(line, n=2)])
        assert len(game_data) > 0
        assert len(game_data) == len(game_data[0])
        assert all([len(i) == len(game_data[0]) for i in game_data[1:]])
        return difficulty, game_data
        
        
    def render_map(self) -> str:
        o = ''
        for row in self.map:
            for v in row:
                o += str(v.tile_cover) + '\t'
            o += '\n'
        return o
        
    @classmethod
    def from_filepath(cls, filepath) -> 'BullpenGame':
        file_text = Path(filepath).read_text()
        difficulty, game_data = __class__._parse_bullpengame_str(file_text)
        return cls(difficulty, game_data)
    
    def __str__(self):
        return f"<{self.__class__}: {self.difficulty}, {str(self.map)}>"
    
    # def check_solution(self, sol: BullpenSolutionType):
    #     solved = True
    #     failed_checks = []
        
    #     # rows
    #     for row in sol:
            

    
