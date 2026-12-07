#! /usr/bin/env python3

def load_data(filename):
	with open(filename, 'r') as f:
		for line in f:
			line = line.rstrip('\n')
			t = line.split('-')
			yield int(t[0]), list(map(int, t[1].split(',')))

# Part One

import networkx as nx

G = nx.Graph()

for a, lst in load_data('input.txt'):
	for b in lst:
		G.add_edge(a, b)

G_ = G.copy()

while len(G_.nodes) > 1:
	to_remove = set()
	for n in G_.nodes:
		if 4 > len(list(G_.neighbors(n))):
			to_remove.add(n)
	for n in to_remove:
		G_.remove_node(n)

print(next(iter(G_.nodes)))

# Part Two

p1 = (47, 30)
p2 = (29, 59)
p3 = (56, 35)

corners = []

for n in G.nodes:
	if 2 == len(list(G.neighbors(n))):
		corners.append(n)

def dist(a, b):
	return len(nx.shortest_path(G, a, b)) - 1

d1 = dist(corners[0], corners[1])
d2 = dist(corners[0], corners[2])

d = min(d1, d2)

c0 = corners[0]
c1 = corners[2] if d2 == d else corners[1]

def coord(n):
	r1 = dist(c0, n)
	r2 = dist(c1, n)
	return (r1 - r2 + d) // 2, (r1 + r2 - d) // 2

t = list({ p1: 1, p2: 2, p3: 3 }.items())

for _ in range(3):
	# without this we can't detect x-y swap
	if abs(t[0][0][0] - t[1][0][0]) != abs(t[0][0][1] - t[1][0][1]):
		break
	t.append(t.pop(0))
else:
	raise Exception("oops")

t0 = t[0][0]
t1 = t[1][0]

ty = t0[0] - t1[0]
tx = t0[1] - t1[1]

nc0 = coord(t[0][1])
nc1 = coord(t[1][1])
nc2026 = coord(2026)

cy = nc0[0] - nc1[0]
cx = nc0[1] - nc1[1]

vy2026 = nc2026[0] - nc0[0]
vx2026 = nc2026[1] - nc0[1]

if abs(cx) != abs(tx):
	# xy-swapped
	sx = 1 - 2 * (cx != ty)
	sy = 1 - 2 * (cy != tx)
	y, x = t0[0] + sx * vx2026, t0[1] + sy * vy2026
else:
	# normal
	sx = 1 - 2 * (cx != tx)
	sy = 1 - 2 * (cy != ty)
	y, x = t0[0] + sy * vy2026, t0[1] + sx * vx2026

print(f"{y},{x}")
