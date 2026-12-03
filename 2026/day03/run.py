#! /usr/bin/env python3

def load_data(filename):
	with open(filename, 'r') as f:
		for line in f:
			line = line.rstrip('\n')
			yield line

trees = { (x, y) for y, line in enumerate(load_data('input.txt')) for x, tree in enumerate(line) if tree == '#' }

# Part One

from itertools import combinations

def is_square(x, y, dx, dy):
	assert dx > 0 and dy >= 0
	return (x, y) in trees and \
	       (x+dx, y+dy) in trees and \
	       (x-dy, y+dx) in trees and \
	       (x+dx-dy, y+dx+dy) in trees

squares = 0

for row in { y for _, y in trees }:
	this_row = { x for (x, y) in trees if y == row }
	for x1, x2 in combinations(this_row, 2):
		if x1 > x2:
			x1, x2 = x2, x1
		squares += is_square(x1, row, x2-x1, 0)

print(squares)

# Part Two

for (x1, y1), (x2, y2) in combinations(trees, 2):
	if x1 == x2 or y1 == y2:
		continue
	if (x1 > x2) != (y1 > y2):
		continue
	if x1 > x2:
		x1, y1, x2, y2 = x2, y2, x1, y1
	squares += is_square(x1, y1, x2-x1, y2-y1)

print(squares)
