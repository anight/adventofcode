#! /usr/bin/env python3

def load_data(filename):
	with open(filename, 'r') as f:
		for line in f:
			line = line.rstrip('\n')
			yield line

program = next(load_data('input.txt'))

# Part One

from itertools import cycle

def steps(program):
	pattern = cycle('roygbv')
	pos = 0
	next(pattern)

	for ch in program:
		while True:
			pos += 1
			if ch == next(pattern):
				break

	return pos

print(steps(program))

# Part Two

program = sorted(program, key='rvbgyo'.index)

print(steps(program))
