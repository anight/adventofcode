#! /usr/bin/env python3

def load_data(filename):
	with open(filename, 'r') as f:
		for line in f:
			line = line.rstrip('\n')
			if r := parse("{name} is at {x:d},{y:d}", line):
				yield "at", r
			elif r := parse("{name} is {x:d},{y:d} from {ref}", line):
				yield "from", r
			elif r := parse("{name} is between {a} and {b}", line):
				yield "between", r

# Part One

from parse import parse
from functools import partial

def is_at(x, y):
	return x, y

def is_from(ref, x, y):
	if ref not in all_ins:
		return float('nan'), float('nan')
	ox, oy = all_ins[ref]()
	return ox + x, oy + y

def is_between(a, b):
	if a not in all_ins or b not in all_ins:
		return float('nan'), float('nan')
	ax, ay = all_ins[a]()
	bx, by = all_ins[b]()
	return (ax + bx) // 2, (ay + by) // 2

all_ins = {}

for type, r in load_data('input.txt'):
	if type == "at":
		f = partial(is_at, r['x'], r['y'])
	elif type == "from":
		f = partial(is_from, r['ref'], r['x'], r['y'])
	elif type == "between":
		f = partial(is_between, r['a'], r['b'])
	all_ins[r['name']] = f

x, y = all_ins['SHOVEL']()

print(f"{x},{y}")


# Part Two

import graphviz
import networkx as nx
from math import isnan
from networkx.algorithms import isomorphism as iso

G = nx.Graph()

def from_(f, t, x, y):
	return {f"{f}-{t}": (x, y), f"{t}-{f}": (-x, -y)}

for type, r in load_data('input.txt'):
	if type == "at":
		G.add_node(r['name'], at=(r['x'], r['y']), shape='square', style='filled', fillcolor='lightgrey')
	elif type == "from":
		if r['ref'] == 'X':
			G.add_node(r['ref'], style='filled', fillcolor='#8888ff')
		G.add_edge(r['name'], r['ref'], type_="from", label="from", fontsize=6, **from_(r['name'], r['ref'], r['x'], r['y']))
	elif type == 'between':
		a, b, center = r['a'], r['b'], r['name']
		b_name = f"{a}-{center}-{b}"
		G.add_node(b_name, between=True, shape="box", style="filled,rounded", fillcolor="lightblue")
		G.add_edge(b_name, center, type_="b-center", label="center", fontsize="6")
		G.add_edge(b_name, a, type_="b-edge", label="e1", fontsize="6")
		G.add_edge(b_name, b, type_="b-edge", label="e2", fontsize="6")


comps = list(nx.connected_components(G))
G.remove_nodes_from(min(comps, key=len))

# 1) Pattern center(1) -> between(2) -> edge(3)+edge(4) -> between(5) -> center(6):   center(1) == center(6)

P = nx.Graph()
P.add_node(2, between=True)
P.add_node(5, between=True)
P.add_edge(1, 2, type_="b-center")
P.add_edge(2, 3, type_="b-edge")
P.add_edge(2, 4, type_="b-edge")
P.add_edge(3, 5, type_="b-edge")
P.add_edge(4, 5, type_="b-edge")
P.add_edge(5, 6, type_="b-center")

GM = iso.GraphMatcher(G, P,
	node_match=iso.categorical_node_match("between", None),
	edge_match=iso.categorical_edge_match("type_", None))

for s in GM.subgraph_monomorphisms_iter():
	r = dict(zip(s.values(), s.keys()))
	e = G.get_edge_data(r[1], r[6])
	if e is not None and e.get("type_") == "from":
		continue
	G.add_edge(r[1], r[6], type_="from", label="equal", fontsize="6", color="red", **from_(r[1], r[6], 0, 0))
#	print("p1: equal", r[1], r[6])

# 2) Pattern center(1) -> between(2) -> edge(3)+edge(4) -> [both links from] -> edge(5)+edge(6) -> between(7) -> center(8):   center(1) -> [from] -> center(8)

P = nx.Graph()
P.add_node(2, between=True)
P.add_node(7, between=True)
P.add_edge(1, 2, type_="b-center")
P.add_edge(2, 3, type_="b-edge")
P.add_edge(2, 4, type_="b-edge")
P.add_edge(3, 5, type_="from")
P.add_edge(4, 6, type_="from")
P.add_edge(5, 7, type_="b-edge")
P.add_edge(6, 7, type_="b-edge")
P.add_edge(7, 8, type_="b-center")

GM = iso.GraphMatcher(G, P,
	node_match=iso.categorical_node_match("between", None),
	edge_match=iso.categorical_edge_match("type_", None))

for s in GM.subgraph_monomorphisms_iter():
	r = dict(zip(s.values(), s.keys()))
	e = G.get_edge_data(r[1], r[8])
	if e is not None and e.get("type_") == "from":
		continue
	e1 = G.get_edge_data(r[3], r[5])
	e2 = G.get_edge_data(r[4], r[6])
	ox35, oy35 = e1.get(f"{r[5]}-{r[3]}")
	ox46, oy46 = e2.get(f"{r[6]}-{r[4]}")
	dcx, dcy = (ox35 + ox46) / 2, (oy35 + oy46) / 2
	assert dcx == int(dcx) and dcy == int(dcy)
	dcx, dcy = int(dcx), int(dcy)
	G.add_edge(r[1], r[8], type_="from", label="from", fontsize="6", color="red", **from_(r[1], r[8], -dcx, -dcy))
#	print("p2: from updated", r[1], r[8], dcx, dcy)

# 3) Pattern edge(1) -> between(2) -> center(3)+edge(4) -> between(5) -> edge(6):   edge(1) == edge(6)

P = nx.Graph()
P.add_node(2, between=True)
P.add_node(5, between=True)
P.add_edge(1, 2, type_="b-edge")
P.add_edge(2, 3, type_="b-center")
P.add_edge(2, 4, type_="b-edge")
P.add_edge(3, 5, type_="b-center")
P.add_edge(4, 5, type_="b-edge")
P.add_edge(5, 6, type_="b-edge")

GM = iso.GraphMatcher(G, P,
	node_match=iso.categorical_node_match("between", None),
	edge_match=iso.categorical_edge_match("type_", None))

for s in GM.subgraph_monomorphisms_iter():
	r = dict(zip(s.values(), s.keys()))
	e = G.get_edge_data(r[1], r[6])
	if e is not None and e.get("type_") == "from":
		continue
	G.add_edge(r[1], r[6], type_="from", label="equal", fontsize="6", color="red", **from_(r[1], r[6], 0, 0))
#	print("p3: equal", r[1], r[6])


def to_graphviz(G, engine="sfdp", graph_attrs=None, skip=("kind", "at", "type_")):
	cls = graphviz.Digraph if G.is_directed() else graphviz.Graph
	g = cls(engine=engine)
	if graph_attrs:
		g.attr(**graph_attrs)
	for n, d in G.nodes(data=True):
		g.node(str(n), **{k: str(v) for k, v in d.items() if k not in skip})
	for u, v, d in G.edges(data=True):
		g.edge(str(u), str(v), **{k: str(x) for k, x in d.items() if k not in skip})
	return g

g = to_graphviz(G, graph_attrs={"overlap": "false", "pack": "true", "packmode": "array_u"})

cache = {}

def eval(n, path):
	node = G.nodes[n]
#	print("\t" * len(path), "eval", n, node, path)
	coords = node.get("at")
	if coords is not None:
		g.node(n, n, style='filled', fillcolor='lightgreen')
		return coords
	if n in cache:
#		print("\t" * len(path), n, "cached result", cache[n])
		return cache[n]
	for nei in G.neighbors(n):
		e = G.get_edge_data(n, nei)
#		print("\t" * len(path), n, "trying", nei, e)
		if nei in path:
#			print("\t" * len(path), "\t", nei, "in path")
			continue
		if e.get("type_") == "from":
			dx, dy = e.get(f"{n}-{nei}")
			x, y = eval(nei, path + [n])
			if isnan(x):
				g.node(nei, nei, style='filled', fillcolor='#ff8888')
#				print("\t" * len(path), "\t", nei, "is nan")
				continue
			g.node(n, n, style='filled', fillcolor='lightgreen')
			x += dx
			y += dy
#			print("\t" * len(path), n, "result", x, y)
			cache[n] = (x, y)
			return x, y
		elif e.get("type_") == "b-center":
			edge1, edge2 = set(G.neighbors(nei)) - set([n])
			if edge1 in path:
#				print("\t" * len(path), "\t", edge1, "in path")
				continue
			if edge2 in path:
#				print("\t" * len(path), "\t", edge2, "in path")
				continue
			ax, ay = eval(edge1, path + [n])
			if isnan(ax):
				g.node(edge1, edge1, style='filled', fillcolor='#ff8888')
#				print("\t" * len(path), "\t", edge1, "is nan")
				continue
			g.node(edge1, edge1, style='filled', fillcolor='lightgreen')
			bx, by = eval(edge2, path + [n])
			if isnan(bx):
				g.node(edge2, edge2, style='filled', fillcolor='#ff8888')
#				print("\t" * len(path), "\t", edge2, "is nan")
				continue
			g.node(edge2, edge2, style='filled', fillcolor='lightgreen')
			g.node(nei, nei, style='filled', fillcolor='lightgreen')
			x = (ax + bx) // 2
			y = (ay + by) // 2
#			print("\t" * len(path), n, "result", x, y)
			cache[n] = (x, y)
			return x, y
		elif e.get("type_") == "b-edge":
			n1, n2 = set(G.neighbors(nei)) - set([n])
			if G.get_edge_data(nei, n1).get("type_") == "b-edge":
				edge, center = n1, n2
			else:
				edge, center = n2, n1
			if edge in path:
#				print("\t" * len(path), "\t", edge, "in path")
				continue
			if center in path:
#				print("\t" * len(path), "\t", center, "in path")
				continue
			ex, ey = eval(edge, path + [n])
			if isnan(ex):
				g.node(edge, edge, style='filled', fillcolor='#ff8888')
#				print("\t" * len(path), "\t", edge, "is nan")
				continue
			g.node(edge, edge, style='filled', fillcolor='lightgreen')
			cx, cy = eval(center, path + [n])
			if isnan(cx):
				g.node(center, center, style='filled', fillcolor='#ff8888')
#				print("\t" * len(path), "\t", center, "is nan")
				continue
			g.node(center, center, style='filled', fillcolor='lightgreen')
			g.node(nei, nei, style='filled', fillcolor='lightgreen')
			x = 2 * cx - ex
			y = 2 * cy - ey
#			print("\t" * len(path), n, "result", x, y)
			cache[n] = (x, y)
			return x, y
		else:
			raise Exception("oops")
	g.node(n, n, style='filled', fillcolor='#ff8888')
	return float('nan'), float('nan')

x, y = eval('X', [])

print(f"{x},{y}")

g.render('graph', format="svg")

