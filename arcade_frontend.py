"""Pure arcade shell: score records, initials editor, pad input and isolated demo."""
from dataclasses import dataclass
from string import ascii_uppercase, digits
from config import Difficulty, PlayerMode
from entities import PlayerInput

LIMIT = 10
ALPHABET = ascii_uppercase + digits
IDLE_SECONDS = 18.0
DEMO_SECONDS = 24.0
DEADZONE = .35


def initials(value):
    return (''.join(c for c in str(value).upper() if c in ALPHABET) + 'AAA')[:3]


def score_table(raw):
    if not isinstance(raw, list): return []
    rows = []
    for row in raw:
        if not isinstance(row, dict): continue
        score = row.get('score')
        if type(score) is not int or score <= 0: continue
        if row.get('difficulty') not in [d.value for d in Difficulty]: continue
        if row.get('mode') not in [m.value for m in PlayerMode]: continue
        pilot = row.get('pilot', 1)
        if type(pilot) is not int or pilot not in (1, 2): continue
        rows.append(dict(initials=initials(row.get('initials', 'AAA')), score=score,
                         difficulty=row['difficulty'], mode=row['mode'], pilot=pilot))
    return sorted(rows, key=lambda r: -r['score'])[:LIMIT]


def qualifies(rows, score):
    rows = score_table(rows)
    return type(score) is int and score > 0 and (len(rows) < LIMIT or score > rows[-1]['score'])


def insert_score(rows, record, name):
    return score_table(score_table(rows) + [dict(record, initials=initials(name))])


def candidates(sim):
    accounts = sim.accounts[:1] if sim.player_mode == PlayerMode.ONE_PLAYER else sim.accounts
    return sorted([dict(score=a.score, pilot=a.player_id, difficulty=sim.difficulty.value,
                        mode=sim.player_mode.value) for a in accounts if a.score > 0],
                  key=lambda r: -r['score'])


@dataclass
class InitialsEditor:
    name: str = 'AAA'
    cursor: int = 0

    def move(self, delta): self.cursor = (self.cursor + delta) % 3

    def cycle(self, delta):
        self.set_char(ALPHABET[(ALPHABET.index(self.name[self.cursor]) + delta) % len(ALPHABET)], False)

    def set_char(self, char, advance=True):
        if len(char) == 1 and char.upper() in ALPHABET:
            self.name = self.name[:self.cursor] + char.upper() + self.name[self.cursor+1:]
            if advance: self.move(1)


def pad_input(x=0., y=0., hat=(0, 0), fire=False, roll=False):
    return PlayerInput(up=y < -DEADZONE or hat[1] > 0,
                       down=y > DEADZONE or hat[1] < 0,
                       left=x < -DEADZONE or hat[0] < 0,
                       right=x > DEADZONE or hat[0] > 0,
                       fire=bool(fire), roll=bool(roll))


def merge_input(a, b):
    values = {k: bool(getattr(a, k) or getattr(b, k)) for k in ('up','down','left','right','fire','roll')}
    for left, right in [('up','down'), ('left','right')]:
        if values[left] and values[right]: values[left] = values[right] = False
    return PlayerInput(**values)


class AttractDemo:
    """Independent real simulation; never writes the player save or dispatches radio."""
    def __init__(self, levels):
        from simulation import Simulation, GamePhase
        self.sim = Simulation(levels, Difficulty.MEDIUM)
        self.sim.start_new_game(Difficulty.MEDIUM, PlayerMode.ONE_PLAYER)
        self.sim.phase = GamePhase.PLAYING
        self.age = 0.

    def step(self, dt, width):
        from simulation import GamePhase
        self.age += dt
        s = self.sim
        p = s.lead_player
        if s.phase == GamePhase.BRIEFING:
            s.phase = GamePhase.PLAYING
        elif s.phase == GamePhase.STAGE_CLEAR and s.stage_clear_age > 1.5:
            s.advance_after_stage_clear()
        if s.phase == GamePhase.PLAYING:
            # Fly along the deck, reverse near ends and steer around nearby walls.
            direction = -1 if p.x > s.level.deck_length - 380 else 1 if p.x < 350 else p.facing
            lanes = (185, 280, 375, 470, 565)
            walls = [w for w in s.level.walls if abs(w.x-p.x) < 350]
            def cost(y):
                return abs(y-p.y) + sum(1000 for w in walls if w.y-45 < y < w.y+w.h+45)
            target = min(lanes, key=cost)
            inp = PlayerInput(left=direction<0, right=direction>0, up=p.y>target+12,
                              down=p.y<target-12, fire=True)
        elif s.phase == GamePhase.SELF_DESTRUCT:
            inp = PlayerInput(left=s.escape_direction<0,right=s.escape_direction>0)
        elif s.phase == GamePhase.REACTOR_MINIGAME:
            inp = PlayerInput(fire=s.reactor_arm_timer<=0 and abs(s.reactor_cursor-.5)<.1)
        else: inp = PlayerInput()
        s.step(dt, inp, PlayerInput(), width)
        s.consume_sounds(); s.consume_radio()

    @property
    def finished(self):
        from simulation import GamePhase
        return self.age >= DEMO_SECONDS or self.sim.phase == GamePhase.GAME_OVER
