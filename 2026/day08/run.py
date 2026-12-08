#! /usr/bin/env python3

def load_data(filename):
	with open(filename, 'r') as f:
		l1 = f.readline().rstrip('\n').split()
		l2 = f.readline().rstrip('\n').split()
		l3 = f.readline().rstrip('\n').split()
		return l1[-1], int(l2[-1]), int(l3[-1])

seed, start, length = load_data('input.txt')

# Part One

s = seed

step = 1
while len(s) < (start-1) + length:
	substr = s[step-1:step+step-1]
	s += substr[::-1]
	step += 1

print(s[start-1:start-1+length])

# Part Two

add = 100_000_000_000_000

from math import sqrt, ceil

def s_length(step):
	return step * (step + 1) // 2 + 8

def n_step(length):
	return int(ceil((sqrt(8 * length - 63) - 1) / 2))

def trace_letter(pos):
	if pos <= len(seed):
		return seed[pos-1]
	step = n_step(pos)
	in_block = pos - s_length(step-1)
	old_pos = step + step - in_block
	return trace_letter(old_pos)

for i in range(length):
	print(trace_letter(start + add + i), end='')
print()
