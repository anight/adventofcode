#! /usr/bin/env python3

def load_data(filename):
	with open(filename, 'r') as f:
		for line in f:
			line = line.rstrip('\n')
			if r := parse("acc = acc + {imm:d}", line):
				yield partial(add, r['imm'], None)
			elif r := parse("acc = {imm:d} - acc", line):
				yield partial(sub, r['imm'], None)
			elif r := parse("acc = acc + {imm:d} if acc {} {ifarg:d}", line):
				yield partial(add, r['imm'], partial(if_, r['ifarg'], lt if r.fixed[0] == '<' else gt))
			elif r := parse("acc = {imm:d} - acc if acc {} {ifarg:d}", line):
				yield partial(sub, r['imm'], partial(if_, r['ifarg'], lt if r.fixed[0] == '<' else gt))

# Part One

from parse import parse
from functools import partial
from operator import lt, gt

def if_(imm, op, acc):
	return op(acc, imm)

def add(imm, cond, acc):
	if not cond or cond(acc):
		return acc + imm
	return acc

def sub(imm, cond, acc):
	if not cond or cond(acc):
		return imm - acc
	return acc

acc = 2026
for ins in load_data('input.txt'):
	acc = ins(acc)

print(acc)

# Part Two

def load_data(filename):
	with open(filename, 'r') as f:
		for line in f:
			line = line.rstrip('\n')
			if r := parse("acc = acc + {imm:d}", line):
				yield add, r['imm'], None
			elif r := parse("acc = {imm:d} - acc", line):
				yield sub, r['imm'], None
			elif r := parse("acc = acc + {imm:d} if acc {} {ifarg:d}", line):
				yield add, r['imm'], (r['ifarg'], lt if r.fixed[0] == '<' else gt)
			elif r := parse("acc = {imm:d} - acc if acc {} {ifarg:d}", line):
				yield sub, r['imm'], (r['ifarg'], lt if r.fixed[0] == '<' else gt)

all_ins = reversed(list(load_data('input.txt')))

import math
import portion as P

acc = P.singleton(2026)

def shift(interval, d):
	return interval.apply(lambda x: x.replace(lower=lambda v: v + d, upper=lambda v: v + d))

def reflect(interval, d):
	return interval.apply(lambda x: (x.right, d - x.upper, d - x.lower, x.left))

def count_integers(interval):
	total = 0
	for x in interval:
		if x.lower == -P.inf or x.upper == P.inf:
			return math.inf
		lo = math.ceil(x.lower)
		if x.left == P.OPEN and lo == x.lower:
			lo += 1
		hi = math.floor(x.upper)
		if x.right == P.OPEN and hi == x.upper:
			hi -= 1
		total += max(0, hi - lo + 1)
	return total

from portion.interval import Atomic
# _INF, _NINF = P.inf, -P.inf

def to_int_interval(interval):
	src = interval._intervals
	if not src:
		return P.empty()

	merged = []
	left, lo, hi, right = src[0]
	for a in src[1:]:
		if hi is not P.inf and a.lower <= hi + 1:   # touches the previous part
			hi, right = a.upper, a.right
		else:
			merged.append(Atomic(left, lo, hi, right))
			left, lo, hi, right = a
	merged.append(Atomic(left, lo, hi, right))

	out = P.Interval()
	out._intervals = merged
	return out

for i, (op, imm, cond) in enumerate(all_ins):
# 	print(i, op, imm, cond)
#	print("before", acc)
	new_acc = None
	
	if op is add:
		if cond is None:
			new_acc = shift(acc, -imm)
		else:
			arg, cond_op = cond
			cond_interval = P.openclosed(-P.inf, arg-1) if cond_op is lt else P.closedopen(arg+1, P.inf)
			new_acc = (acc - cond_interval) | (shift(acc, -imm) & cond_interval)
	else:
		if cond is None:
			new_acc = reflect(acc, imm)
		else:
			arg, cond_op = cond
			cond_interval = P.openclosed(-P.inf, arg-1) if cond_op is lt else P.closedopen(arg+1, P.inf)
			new_acc = (acc - cond_interval) | (reflect(acc, imm) & cond_interval)
	acc = to_int_interval(new_acc)
# 	print("after", count_integers(acc))

print(count_integers(acc))

