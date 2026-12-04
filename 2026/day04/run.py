#! /usr/bin/env python3

def load_data(filename):
	with open(filename, 'r') as f:
		for line in f:
			line = line.rstrip('\n')
			yield line

lines = list(load_data('input.txt'))

# Part One

def find_minimal(barcode):
	def foldable(code, n):
		for i in range(n):
			colors = { code[j] for j in range(i, len(barcode), n) }
			colors -= { '?' }
			if len(colors) > 1:
				return False
		return True
	for i in range(1, len(barcode)):
		if foldable(barcode, i):
			return i
	return len(barcode)

total = sum( find_minimal(barcode) for barcode in lines )

print(total)

# Part Two

print(find_minimal(''.join(lines)))
