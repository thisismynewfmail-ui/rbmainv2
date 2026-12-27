"""An address as a square a phone's camera can read.

A pocket world opened on a computer says where to play it instead; typing
``https://...`` into a phone is nobody's idea of fun, so the page carries the
address as a QR code too.  This is the small part of ISO/IEC 18004 that takes:
byte mode, error correction level M (a smudge or a glare over a seventh of it
still reads), versions 1 to 6 -- up to 106 characters, longer than any address
here.  ``tools/pockettests.py`` reads its squares back.
"""
from __future__ import annotations

import functools
from typing import Callable, List

#: version -> (codewords in all, error-correction codewords a block, blocks,
#: where the alignment square's centre goes)
_VERSIONS = {1: (26, 10, 1, 0), 2: (44, 16, 1, 18), 3: (70, 26, 1, 22),
             4: (100, 18, 2, 26), 5: (134, 24, 2, 30), 6: (172, 16, 4, 34)}

#: The eight patterns a code may be masked with, by column and row.
_MASKS: List[Callable[[int, int], bool]] = [
    lambda x, y: (x + y) % 2 == 0, lambda x, y: y % 2 == 0,
    lambda x, y: x % 3 == 0, lambda x, y: (x + y) % 3 == 0,
    lambda x, y: (x // 3 + y // 2) % 2 == 0, lambda x, y: x * y % 2 + x * y % 3 == 0,
    lambda x, y: (x * y % 2 + x * y % 3) % 2 == 0, lambda x, y: ((x + y) % 2 + x * y % 3) % 2 == 0]


@functools.lru_cache(maxsize=256)
def svg(text: str) -> str:
    """The code as an ``<svg>`` that fills its box, dark on nothing (the page
    gives it a white card and the quiet margin a reader needs), or "" for a
    text too long to fit."""
    grid = matrix(text)
    if not grid:
        return ""
    size, path = len(grid), []
    for y, row in enumerate(grid):
        x = 0
        while x < size:
            run = 0
            while x + run < size and row[x + run]:
                run += 1
            if run:
                path.append("M%d %dh%dv1h-%dz" % (x, y, run, run))
            x += run + 1
    return ('<svg viewBox="0 0 %d %d" shape-rendering="crispEdges" aria-hidden="true" focusable="false">'
            '<path d="%s" fill="currentColor"/></svg>' % (size, size, "".join(path)))


def matrix(text: str) -> List[List[bool]]:
    """The code's modules, row by row (True is dark), or [] if it will not fit."""
    data = text.encode("utf-8")
    for version, (total, ecc, blocks, align) in _VERSIONS.items():
        room = total - ecc * blocks
        if len(data) + 2 <= room:
            break
    else:
        return []
    words = _interleave(_words(data, room), ecc, blocks)
    size = version * 4 + 17
    best: List[List[bool]] = []
    least = None
    for mask in range(8):
        grid = _draw(words, size, align, mask)
        ugliness = _penalty(grid)
        if least is None or ugliness < least:
            best, least = grid, ugliness
    return best


# --------------------------------------------------------------- the codewords
def _words(data: bytes, room: int) -> List[int]:
    """The message: "bytes follow", how many, the bytes, and padding."""
    bits = "0100" + format(len(data), "08b") + "".join(format(b, "08b") for b in data)
    bits += "0" * min(4, room * 8 - len(bits))
    bits += "0" * (-len(bits) % 8)
    words = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    return words + [(0xEC, 0x11)[i % 2] for i in range(room - len(words))]


def _times(a: int, b: int) -> int:
    """a * b in the field the correction is done in, GF(256)/0x11D."""
    out = 0
    for i in range(7, -1, -1):
        out = (out << 1) ^ ((out >> 7) * 0x11D)
        out ^= ((b >> i) & 1) * a
    return out


def _correction(block: List[int], count: int) -> List[int]:
    """A block's Reed-Solomon remainder: what puts a damaged code right."""
    divisor = [0] * (count - 1) + [1]
    root = 1
    for _ in range(count):
        for j in range(count):
            divisor[j] = _times(divisor[j], root) ^ (divisor[j + 1] if j + 1 < count else 0)
        root = _times(root, 2)
    rest = [0] * count
    for word in block:
        factor = word ^ rest.pop(0)
        rest.append(0)
        rest = [r ^ _times(d, factor) for r, d in zip(rest, divisor)]
    return rest


def _interleave(words: List[int], ecc: int, blocks: int) -> List[int]:
    """Blocks and their corrections, dealt out in turn so one scratch never
    lands on one block.  (In these versions every block is the same length.)"""
    length = len(words) // blocks
    parts = [words[i * length:(i + 1) * length] for i in range(blocks)]
    tails = [_correction(part, ecc) for part in parts]
    return [w for column in zip(*parts) for w in column] + [w for column in zip(*tails) for w in column]


# ----------------------------------------------------------------- the drawing
def _draw(words: List[int], size: int, align: int, mask: int) -> List[List[bool]]:
    grid: List[List[bool]] = [[False] * size for _ in range(size)]
    fixed = [[False] * size for _ in range(size)]

    def put(x: int, y: int, dark: bool) -> None:
        if 0 <= x < size and 0 <= y < size:
            grid[y][x], fixed[y][x] = bool(dark), True

    def square(cx: int, cy: int, reach: int, light: tuple) -> None:
        for y in range(-reach, reach + 1):
            for x in range(-reach, reach + 1):
                put(cx + x, cy + y, max(abs(x), abs(y)) not in light)

    for i in range(size):                               # the dotted rules
        put(6, i, i % 2 == 0)
        put(i, 6, i % 2 == 0)
    for cx, cy in ((3, 3), (size - 4, 3), (3, size - 4)):   # three corners
        square(cx, cy, 4, (2, 4))
    if align:
        square(align, align, 2, (1,))
    _draw_format(put, size, mask)

    bits = [(word >> i) & 1 for word in words for i in range(7, -1, -1)]
    at, upward = 0, True
    for right in range(size - 1, 0, -2):                # two columns at a time, up and down
        right -= 1 if right <= 6 else 0                 # stepping over the upright rule
        for y in (range(size - 1, -1, -1) if upward else range(size)):
            for x in (right, right - 1):
                if not fixed[y][x]:
                    bit = bits[at] if at < len(bits) else 0
                    grid[y][x] = bool(bit) != _MASKS[mask](x, y)
                    at += 1
        upward = not upward
    return grid


def _draw_format(put: Callable[[int, int, bool], None], size: int, mask: int) -> None:
    """Which level and mask this is, written twice round the corners."""
    rest = mask                                         # (level M is 00)
    for _ in range(10):
        rest = (rest << 1) ^ ((rest >> 9) * 0x537)
    bits = [((mask << 10 | rest) ^ 0x5412) >> i & 1 for i in range(15)]
    for i in range(6):
        put(8, i, bits[i])
        put(14 - 9 - i, 8, bits[9 + i])
    put(8, 7, bits[6])
    put(8, 8, bits[7])
    put(7, 8, bits[8])
    for i in range(8):
        put(size - 1 - i, 8, bits[i])
    for i in range(8, 15):
        put(8, size - 15 + i, bits[i])
    put(8, size - 8, True)


def _penalty(grid: List[List[bool]]) -> int:
    """How hard a masked code would be to read: long runs, solid blocks,
    lookalikes of the corner squares, and too much of one colour."""
    size, score = len(grid), 0
    lines = ["".join("1" if m else "0" for m in row) for row in grid]
    lines += ["".join("1" if row[x] else "0" for row in grid) for x in range(size)]
    for line in lines:
        for run in line.replace("01", "0 1").replace("10", "1 0").split():
            score += len(run) - 2 if len(run) >= 5 else 0
        for lookalike in ("10111010000", "00001011101"):
            score += 40 * sum(line.startswith(lookalike, i) for i in range(size - 10))
    for y in range(size - 1):
        for x in range(size - 1):
            if grid[y][x] == grid[y][x + 1] == grid[y + 1][x] == grid[y + 1][x + 1]:
                score += 3
    dark = sum(map(sum, grid))
    return score + 10 * (abs(dark * 20 - size * size * 10) // (size * size))
