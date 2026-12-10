#! /usr/bin/env python3

# Part One

import networkx as nx

maps = open('input.txt', 'r').read().split('\n\n')

def parse(map_):
	map_ = { (x, y): c for y, line in enumerate(map_.split('\n')) for x, c in enumerate(line) }
	robots = sorted([ (x, y) for (x, y), c in map_.items() if c == '@' ])
	shelters = sorted([ (x, y) for (x, y), c in map_.items() if c == 'S' ])
	return map_, robots, shelters

total = 1

for map_ in maps:
	G = nx.Graph()
	map_, robots, shelters = parse(map_)
	for (x, y), c in sorted(map_.items()):
		if c in '@.S':
			if map_.get((x+1, y), None) in '@.S':
				G.add_edge((x, y), (x+1, y))
			if map_.get((x, y+1), None) in '@.S':
				G.add_edge((x, y), (x, y+1))
	total *= sum(len(nx.shortest_path(G, a, b))-1 for a, b in zip(robots, shelters))

print(total)

# Part Two

from functools import partial
from astar import astar

def possible_moves(map_, n):
	for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
		new = []
		for x, y in n:
			if map_.get((x+dx, y+dy), None) in '@.S':
				new.append( (x+dx, y+dy) )
			else:
				new.append( (x, y) )
		new = tuple(new)
		if new != n:
			yield tuple(new), 1.0

def dist(a, b):
	return max( abs(ax - bx) + abs(ay - by) for (ax, ay), (bx, by) in zip(a, b) )

total = 1

for map_ in maps:
	map_, robots, shelters = parse(map_)
	start = tuple(robots)
	end = tuple(shelters)
	path, _, _ = astar(start, end, partial(possible_moves, map_), partial(dist, end))
	total *= len(path)-1

print(total)
