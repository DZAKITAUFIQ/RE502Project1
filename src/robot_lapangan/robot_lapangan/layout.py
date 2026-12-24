import math

FIELD = 1.5
BALL_R = 0.02
GAP = 0.20            # jarak pusat bola merah <-> hijau
H = GAP / 2
BOX_SIZE = (0.06, 0.08, 0.05)

# Gerbang = titik tengah tiap pasang bola (x, y)
R_GATES = [(0.55, -0.20), (0.45, 0.05), (0.55, 0.30)]
T_GATES = [(0.30, 0.55), (0.10, 0.55), (-0.10, 0.55), (-0.30, 0.55)]
L_GATES = [(-0.50, 0.30), (-0.60, 0.05), (-0.60, -0.20)]

GREEN_BALLS, RED_BALLS = [], []
for x, y in R_GATES:
    GREEN_BALLS.append((x + H, y)); RED_BALLS.append((x - H, y))
for x, y in T_GATES:
    GREEN_BALLS.append((x, y + H)); RED_BALLS.append((x, y - H))
for x, y in L_GATES:
    GREEN_BALLS.append((x - H, y)); RED_BALLS.append((x + H, y))

FINISH_COLOR = 'red'
FINISH_BALLS = [(0.60, -0.63), (0.60, -0.55), (0.60, -0.47)]

BOXES = [
    {'name': 'blue_1',   'x': -0.40, 'y': -0.40, 'color': 'blue',  'trigger': 'near'},
    {'name': 'green_1',  'x': -0.15, 'y': -0.68, 'color': 'green', 'trigger': 'near'},
    {'name': 'blue_fin', 'x': 0.66,  'y': -0.55, 'color': 'blue',  'trigger': 'finish'},
]
LABEL = {'blue': 'Biru', 'green': 'Hijau'}

START = (0.55, -0.33, math.pi / 2)

# Jalur = 4 ruas lurus/berkelok. 'dir' = arah hadap robot saat melewati gerbang.
LEGS = [
    {'pts': [(0.55, -0.33)] + R_GATES + [(0.55, 0.55)],   'dir': (0, 1)},
    {'pts': [(0.55, 0.55)] + T_GATES + [(-0.50, 0.55)],   'dir': (-1, 0)},
    {'pts': [(-0.50, 0.55)] + L_GATES + [(-0.55, -0.55)], 'dir': (0, -1)},
    {'pts': [(-0.55, -0.55), (0.45, -0.55)],              'dir': (1, 0)},
]
WAYPOINTS = [p for leg in LEGS for p in leg['pts']]
