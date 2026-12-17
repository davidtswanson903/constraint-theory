"""Draws the paper's figures as TikZ source from the constructions in `ct.values`, every set computed over the library
and every number printed a value of `ct.values`, never typed into a drawing. `outputs()` gives each figure's path and
source, which `make generate` writes under its banner and the freshness check holds current; each figure is set in the
paper by `\\input` inside a figure float, its coordinates in units of the line's width, so it fits the text width the
class sets. A figure carries notation and values only, no word: its caption, the paper's, says what it shows.

Figure 1, cones and relays (`cones-relays.tex`): on the left, the events of a path of sites over four times, time
upward, each held by some cone filled and each held by none open; three descriptions at the last time, e₁, e₂ and e₃,
each with its cone shaded, and e′, an event before them that no cone holds. On the right, the chain of descriptions
from a foot to a top under a sole channel, d₀ to d₃ upward, each the states at the foot grouped into the blocks it
retains, each block joined to the block it falls into above, and beside each the number of its blocks.

Figure 2, the two cuts (`two-cuts.tex`): the course a, b, c drawn three times, under {a | bc}, under {ab | c} and under
their common refinement {a | b | c}, each step that crosses the partition drawn thick and each that does not dotted,
each panel marked with the number of its crossings, the refinement beneath joined to the two it refines. Figure 3, the
lattice of the case (`two-cuts-lattice.tex`): the five partitions of {a, b, c} ordered by refinement, the foot below
and the head above, each marked with its crossings; the holds sustainable at the budget framed solid, the others
dashed, the course's free hold framed double.
"""
from __future__ import annotations

from repokit import paths, sources

from ct import values as V
from ct.lattice import holds as H, partitions as P

UNIT = r"0.045\linewidth"  # one unit of the coordinates of Figures 2 and 3
OPEN = rf"\begin{{tikzpicture}}[x={UNIT}, y={UNIT}, >=stealth, every node/.style={{font=\small}}]"
CLOSE = r"\end{tikzpicture}"
WIDE_UNIT = r"0.038\linewidth"  # Figure 1's unit, its two panels side by side
LEVEL = 2  # the height of one time on the left of Figure 1, and of one depth on its right
RELAY_LEFT, RELAY_GAP = 13, 0.5  # where Figure 1's right panel starts, and the spacing of its states


def tex_partition(p) -> str:
    """A partition of the course's states in TeX, as the paper writes it: $\\{a \\mid bc\\}$."""
    return r"$\{" + r" \mid ".join(V.blocks(p)) + r"\}$"


def crossings_value(values: dict, p):
    """The value counting the course's steps that cross the partition."""
    return values[f"threePoint.{V.key(p)}.crossings"]


def covers(upper, lower, every) -> bool:
    """Whether `upper` covers `lower` in the refinement order: `lower` refines it strictly, with nothing strictly
    between them."""
    strictly = lambda p, q: p != q and P.refines(p, q)
    return strictly(lower, upper) and not any(strictly(lower, r) and strictly(r, upper) for r in every)


# --- Figure 1, cones and relays ---

def cone_drawing() -> dict:
    """What Figure 1's left panel draws: every event, whether some description's cone holds it, each description's
    event with its cone, and e′, the between's latest event before the descriptions' time, which no cone holds."""
    found = V.cones()
    held = set().union(*(found[e] for e in V.DESCRIBERS))
    last = max(t for _, t in V.DESCRIBERS)
    return {"events": V.events(), "held": held, "cones": {e: found[e] for e in V.DESCRIBERS},
            "outside": next(e for e in V.between() if e[1] < last)}


def relay_drawing() -> list[list[list[int]]]:
    """What Figure 1's right panel draws: the blocks each description along the chain retains, from the foot up, each
    block its states in order, the blocks in order."""
    return [sorted(sorted(block) for block in kernel) for kernel in V.relay_kernels()]


def _y(time: int) -> float:
    return round(LEVEL * time, 2)


def _cone_outline(event, cone) -> str:
    """A cone's outline, padded beyond its events: from above its event down its left edge, across beneath its
    earliest events, and up its right edge."""
    s, t = event
    rows = sorted({time for _, time in cone})
    left = {time: min(x for x, u in cone if u == time) for time in rows}
    right = {time: max(x for x, u in cone if u == time) for time in rows}
    points = [(s, _y(t) + 0.45)] + [(left[time] - 0.4, _y(time)) for time in reversed(rows) if time < t]
    points += [(left[rows[0]] - 0.4, _y(rows[0]) - 0.4), (right[rows[0]] + 0.4, _y(rows[0]) - 0.4)]
    points += [(right[time] + 0.4, _y(time)) for time in rows if time < t]
    return " -- ".join(f"({_number(round(x, 2))},{_number(round(y, 2))})" for x, y in points) + " -- cycle"


def _cones_panel() -> list[str]:
    drawing = cone_drawing()
    lines = [rf"\filldraw[gray, fill opacity=0.15] {_cone_outline(e, cone)};" for e, cone in drawing["cones"].items()]
    for s, t in drawing["events"]:
        style = "fill" if (s, t) in drawing["held"] else "draw"
        lines.append(rf"\{style} ({s},{_number(_y(t))}) circle (1.5pt);")
    for i, (s, t) in enumerate(drawing["cones"], 1):
        lines.append(rf"\fill ({s},{_number(_y(t))}) circle (3pt) node[above=3pt] {{$e_{i}$}};")
    s, t = drawing["outside"]
    lines.append(rf"\draw[thick] ({s},{_number(_y(t))}) circle (3pt) node[above=3pt] {{$e'$}};")
    return lines


def _relays_panel(values: dict) -> list[str]:
    levels, lines = relay_drawing(), []
    x = lambda state: _number(round(RELAY_LEFT + RELAY_GAP * state, 2))
    centre = lambda block: _number(round(RELAY_LEFT + RELAY_GAP * (block[0] + block[-1]) / 2, 2))
    for depth, blocks in enumerate(levels):
        y = _number(_y(depth))
        for block in blocks:
            low, high = RELAY_LEFT + RELAY_GAP * block[0] - 0.2, RELAY_LEFT + RELAY_GAP * block[-1] + 0.2
            lines.append(rf"\draw[rounded corners=2pt] ({_number(round(low, 2))},{_number(round(_y(depth) - 0.25, 2))})"
                         rf" rectangle ({_number(round(high, 2))},{_number(round(_y(depth) + 0.25, 2))});")
        lines += [rf"\fill ({x(state)},{y}) circle (1.2pt);" for block in blocks for state in block]
        last = RELAY_LEFT + RELAY_GAP * max(state for block in blocks for state in block)
        lines.append(rf"\node[left] at ({_number(RELAY_LEFT - 0.4)},{y}) {{$d_{depth}$}};")
        lines.append(rf"\node[right] at ({_number(round(last + 0.4, 2))},{y}) "
                     rf"{{${values[f'relay.depth{depth}.blocks'].tex()}$}};")
        if depth:
            for block in levels[depth - 1]:
                above = next(b for b in blocks if block[0] in b)
                lines.append(rf"\draw[gray] ({centre(block)},{_number(round(_y(depth - 1) + 0.25, 2))}) -- "
                             rf"({centre(above)},{_number(round(_y(depth) - 0.25, 2))});")
    return lines


def cones_relays(values: dict | None = None) -> str:
    """Figure 1's TikZ source: the cones on the left, the relay chain on the right."""
    values = sources.values() if values is None else values
    head = OPEN.replace(f"x={UNIT}, y={UNIT}", f"x={WIDE_UNIT}, y={WIDE_UNIT}")
    return "\n".join([head, *_cones_panel(), *_relays_panel(values), CLOSE]) + "\n"


# --- Figure 2, the two cuts ---

def two_cuts_panels() -> list[dict]:
    """What Figure 2 draws: the two cuts the course crosses once each and their common refinement, each with its
    blocks, the steps that cross it, and where its panel sits, the refinement beneath the two it refines."""
    named = {V.name(p): p for p in V.course_partitions()}
    first, second = named["a|bc"], named["ab|c"]
    meet = P.meet(first, second)
    return [{"partition": p, "crossed": sorted(H.crossings(p, V.COURSE)), "at": at}
            for p, at in ((first, (-7, 0)), (second, (7, 0)), (meet, (0, -7)))]


def _course_panel(panel: dict, values: dict) -> list[str]:
    """One panel of Figure 2: the course's states as points, each block framed, each step an arrow, thick where it
    crosses, and beneath it the partition with its number of crossings."""
    ox, oy = panel["at"]
    x = {state: ox + 2 * i - 2 for i, state in enumerate(V.COURSE)}
    lines = []
    for block in V.blocks(panel["partition"]):
        left, right = min(x[s] for s in block), max(x[s] for s in block)
        lines.append(rf"\draw[rounded corners=4pt] ({left - 0.7},{oy - 1.3}) rectangle ({right + 0.7},{oy + 0.8});")
    for state in V.COURSE:
        lines.append(rf"\fill ({x[state]},{oy}) circle (2pt) node[below=2pt] {{${state}$}};")
    for step in range(len(V.COURSE) - 1):
        style = "very thick" if step in panel["crossed"] else "densely dotted"
        a, b = V.COURSE[step], V.COURSE[step + 1]
        lines.append(rf"\draw[->, {style}] ({x[a] + 0.2},{oy + 0.3}) to[bend left=45] ({x[b] - 0.2},{oy + 0.3});")
    count = crossings_value(values, panel["partition"]).tex()
    lines.append(rf"\node at ({ox},{oy - 2.4}) {{{tex_partition(panel['partition'])}, "
                 rf"$|\mathrm{{cross}}| = {count}$}};")
    return lines


def two_cuts(values: dict | None = None) -> str:
    """Figure 2's TikZ source."""
    values = sources.values() if values is None else values
    panels = two_cuts_panels()
    lines = [OPEN]
    for panel in panels:
        lines += _course_panel(panel, values)
    (lx, ly), (rx, ry), (mx, my) = (panel["at"] for panel in panels)
    lines += [rf"\draw[gray] ({mx - 1},{my + 1.1}) -- ({lx + 1},{ly - 3});",
              rf"\draw[gray] ({mx + 1},{my + 1.1}) -- ({rx - 1},{ry - 3});", CLOSE]
    return "\n".join(lines) + "\n"


# --- Figure 3, the lattice of the case ---

def lattice_nodes(values: dict | None = None) -> list[dict]:
    """What Figure 3 draws: each partition of the course's states, placed by its number of blocks, the foot lowest,
    with its crossings, whether it is sustainable at the budget, and whether it is the course's free hold."""
    values = sources.values() if values is None else values
    every = V.course_partitions()
    by_level: dict[int, list] = {}
    for p in every:
        by_level.setdefault(len(p), []).append(p)
    nodes = []
    for size, members in by_level.items():
        for i, p in enumerate(members):
            nodes.append({"partition": p, "crossings": crossings_value(values, p),
                          "sustainable": H.sustainable(p, V.COURSE, V.BUDGET), "free": H.free(p, [V.COURSE]),
                          "at": (6 * (i - (len(members) - 1) / 2), -4 * (size - 1))})
    return nodes


def lattice_edges() -> list[tuple]:
    """Figure 3's lines: each pair in which the upper partition covers the lower one."""
    every = V.course_partitions()
    return [(upper, lower) for upper in every for lower in every if covers(upper, lower, every)]


def _number(x: float) -> str:
    """A coordinate written plainly, a whole number without its point."""
    return str(int(x)) if float(x).is_integer() else str(x)


def lattice(values: dict | None = None) -> str:
    """Figure 3's TikZ source."""
    nodes = lattice_nodes(values)
    names = {V.key(n["partition"]): f"p{i}" for i, n in enumerate(nodes)}
    lines = [OPEN]
    for node in nodes:
        frame = "double, thick" if node["free"] else "thick" if node["sustainable"] else "dashed"
        x, y = node["at"]
        lines.append(rf"\node[draw, {frame}, rounded corners=3pt, align=center, inner sep=4pt] "
                     rf"({names[V.key(node['partition'])]}) at ({_number(x)},{_number(y)}) "
                     rf"{{{tex_partition(node['partition'])}\\ ${node['crossings'].tex()}$}};")
    for upper, lower in lattice_edges():
        lines.append(rf"\draw ({names[V.key(lower)]}) -- ({names[V.key(upper)]});")
    lines.append(CLOSE)
    return "\n".join(lines) + "\n"


# each file in figures/ and its generator; the name the paper prints for it is the build's (`ct.tables.paper_names`)
FIGURES = {"cones-relays.tex": cones_relays, "two-cuts.tex": two_cuts, "two-cuts-lattice.tex": lattice}


def outputs() -> dict:
    """Each figure's path in `figures/` and its TikZ source."""
    values = sources.values()
    return {paths.ROOT / "figures" / file: draw(values) for file, draw in FIGURES.items()}
