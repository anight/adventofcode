#! /usr/bin/env python3

def load_data(filename):
	with open(filename, 'r') as f:
		line = f.readline().rstrip('\n')
		tokens = line.split(' ')
		buttons = []
		for t in tokens:
			b = t[1:-1]
			match b[0]:
				case '*':
					button = partial(mul, int(b[1]))
				case '/':
					button = partial(lambda a, b: b // a, int(b[1]))
				case 'o':
					button = lambda value: int(f'{value:o}')
				case 'b':
					button = lambda b: b // 10
				case _:
					if len(b) == 1:
						button = partial(lambda arg, value: value * 10 + arg, int(b))
					else:
						button = partial(lambda f, t, value: int(str(value).replace(f, t)), b[0], b[3])
			buttons.append(button)
		return buttons

class Display:
	def __init__(self, n=0, limit=None):
		self._n = n
		self._limit = limit

	def clone(self):
		return Display(self._n, self._limit)

	@property
	def value(self):
		return self._n

	@value.setter
	def value(self, value):
		if not self._limit or value < 10 ** self._limit:
			self._n = value

from functools import partial
from operator import mul
from itertools import product

all_buttons = load_data('input.txt')

# Part One

nums = set()

for buttons in product(all_buttons, repeat=3):
	d = Display()
	for b in buttons:
		d.value = b(d.value)
	nums |= {d.value}

print(sum(nums))

# Part Two

nums = set()

queue = [Display(limit=4)]

while queue:
	d = queue.pop()
	if d.value in nums:
		continue
	nums |= {d.value}
	for b in all_buttons:
		new_d = d.clone()
		new_d.value = b(new_d.value)
		if new_d.value not in nums:
			queue.append(new_d)

print(sum(nums))
