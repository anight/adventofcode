#! /usr/bin/env python3

def load_data(filename):
	with open(filename, 'r') as f:
		for line in f:
			line = line.rstrip('\n')
			yield int(line)

nums = list(load_data('input.txt'))

# Part One

from collections import Counter

c = Counter(nums)

s = sorted(zip(c.values(), c), reverse=True)

print(s[0][1] * s[1][1] * s[2][1])

# Part Two

s = s[-3:]

print(s[0][1] * s[1][1] * s[2][1])
