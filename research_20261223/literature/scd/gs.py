"""Independent width-only recurrence for the singleton Gumbel-table check."""
from fractions import Fraction

limit = 48*49 - 10
width, d, tape, fresh = 1, 0, 0, 0
left = 0
singles = []
while d < 3 + 48*49:
    if width == 1:
        singles.append((d,tape))
        accept = 1
    elif left >= width-1:
        accept = width
    else:
        assert left == 0
        fresh += int((d-3)%49 < 48)
        accept = 1
    if width != 1:
        tape += accept
    left = width - accept
    width = min(32,limit-d) if 3 <= d < limit else 1
    d += accept
assert singles[:4] == [(j,0) for j in range(4)]
assert singles[4:-1] == [(j,2340) for j in range(2344,2354)]
assert singles[-1] == (2354,2340)  # forced EOL
assert fresh == 71
print("singleton position, tape origin", singles)
print("rejection count",fresh,"ideal event lower bound",float(Fraction(8191,8192)**fresh))
