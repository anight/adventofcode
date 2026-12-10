"""A* search using heapq.

- `astar()` is generic: works on any graph given a neighbour function and a heuristic.
- `GridMap` adds 4-way / 8-way grid movement with Manhattan / octile heuristics.

Run `python astar.py` for a demo.
"""

from __future__ import annotations

import heapq
import math
from itertools import count
from typing import Callable, Hashable, Iterable, TypeVar

Node = TypeVar("Node", bound=Hashable)


def astar(
	start: Node,
	goal: Node,
	neighbours: Callable[[Node], Iterable[tuple[Node, float]]],
	heuristic: Callable[[Node], float],
) -> tuple[list[Node] | None, float, int]:
	"""Find the cheapest path from start to goal.

	neighbours(n) yields (neighbour, step_cost) pairs with step_cost >= 0.
	heuristic(n) estimates the remaining cost from n to goal. If it never
	overestimates (admissible), the returned path is optimal.

	Returns (path, cost, nodes_expanded); path is None if goal is unreachable.
	"""
	tie = count()  # unique sequence number: nodes themselves are never compared
	h0 = heuristic(start)
	# Heap entries: (f, h, seq, g, node). Equal f -> prefer smaller h (closer to goal).
	open_heap: list[tuple[float, float, int, float, Node]] = [(h0, h0, next(tie), 0.0, start)]
	g_score: dict[Node, float] = {start: 0.0}
	came_from: dict[Node, Node] = {}
	closed: set[Node] = set()
	expanded = 0

	while open_heap:
		_, _, _, g, cur = heapq.heappop(open_heap)

		# Lazy deletion: skip stale entries superseded by a cheaper push.
		if cur in closed or g > g_score[cur]:
			continue

		if cur == goal:
			return _reconstruct(came_from, cur), g, expanded

		closed.add(cur)
		expanded += 1

		for nbr, step in neighbours(cur):
			if nbr in closed:
				continue  # valid for consistent heuristics (all provided here are)
			ng = g + step
			if ng < g_score.get(nbr, math.inf):
				g_score[nbr] = ng
				came_from[nbr] = cur
				h = heuristic(nbr)
				heapq.heappush(open_heap, (ng + h, h, next(tie), ng, nbr))

	return None, math.inf, expanded


def _reconstruct(came_from: dict[Node, Node], node: Node) -> list[Node]:
	path = [node]
	while node in came_from:
		node = came_from[node]
		path.append(node)
	path.reverse()
	return path


# --------------------------------------------------------------------------- grids

Cell = tuple[int, int]  # (row, col)

SQRT2 = math.sqrt(2)
DIRS4 = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0)]
DIRS8 = DIRS4 + [(-1, -1, SQRT2), (-1, 1, SQRT2), (1, -1, SQRT2), (1, 1, SQRT2)]


def manhattan(a: Cell, b: Cell) -> float:
	return abs(a[0] - b[0]) + abs(a[1] - b[1])


def octile(a: Cell, b: Cell) -> float:
	dr, dc = abs(a[0] - b[0]), abs(a[1] - b[1])
	return (dr + dc) + (SQRT2 - 2) * min(dr, dc)


class GridMap:
	"""ASCII grid: '#' is a wall, 'S' start, 'G' goal, anything else is open."""

	def __init__(self, text: str, diagonal: bool = False):
		self.rows = [list(line) for line in text.strip("\n").splitlines()]
		self.h = len(self.rows)
		self.w = max(len(r) for r in self.rows)
		for r in self.rows:  # pad ragged lines
			r.extend(" " * (self.w - len(r)))
		self.diagonal = diagonal
		self.start = self._find("S")
		self.goal = self._find("G")

	def _find(self, ch: str) -> Cell:
		for r, row in enumerate(self.rows):
			if ch in row:
				return r, row.index(ch)
		raise ValueError(f"map has no {ch!r}")

	def passable(self, r: int, c: int) -> bool:
		return 0 <= r < self.h and 0 <= c < self.w and self.rows[r][c] != "#"

	def neighbours(self, cell: Cell) -> Iterable[tuple[Cell, float]]:
		r, c = cell
		for dr, dc, cost in DIRS8 if self.diagonal else DIRS4:
			nr, nc = r + dr, c + dc
			if not self.passable(nr, nc):
				continue
			# No corner cutting: a diagonal move needs both orthogonal cells open.
			if dr and dc and not (self.passable(r + dr, c) and self.passable(r, c + dc)):
				continue
			yield (nr, nc), cost

	def solve(self, weight: float = 1.0):
		"""weight > 1 gives weighted A* (faster, path at most `weight`x optimal)."""
		h = octile if self.diagonal else manhattan
		goal = self.goal
		return astar(self.start, goal, self.neighbours, lambda n: weight * h(n, goal))

	def render(self, path: list[Cell] | None) -> str:
		out = [row[:] for row in self.rows]
		for r, c in path or []:
			if out[r][c] not in "SG":
				out[r][c] = "*"
		return "\n".join("".join(row) for row in out)


# --------------------------------------------------------------------------- demo

DEMO_MAP = """
##############################
#S       #                   #
#        #       #######     #
#   ######       #     #     #
#        #       #  G  #     #
#        #       #     #     #
#        ######  ###  ##     #
#                            #
#      ###########           #
#                            #
##############################
"""


if __name__ == "__main__":
	for diagonal in (False, True):
		grid = GridMap(DEMO_MAP, diagonal=diagonal)
		path, cost, expanded = grid.solve()
		_, _, dijkstra_expanded = astar(grid.start, grid.goal, grid.neighbours, lambda n: 0)
		print(f"{'8-way (octile)' if diagonal else '4-way (Manhattan)'}: "
			  f"cost {cost:.2f}, {len(path) - 1} steps, "
			  f"expanded {expanded} (Dijkstra: {dijkstra_expanded})")
		print(grid.render(path), end="\n\n")
