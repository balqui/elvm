#! /usr/bin/python3
'''
Zig-zag-Subleq interpreter in Python. 
Runs on .zsq files as produced by elc-zz 
from .eir files as produced by 8cc from 
C files.

Refuses to accept all sorts of comments
so that it serves as a preliminary test 
for possible later use of the PReFScript 
interpreter, that has no way of handling 
them.

All the internal quantities are as well
zig-zag-encoded, also as an exercise
towards PRdFScript. Must reconsider whether
writing negative numbers is acceptable.

Input iterator still expects input in a 
single line. Consider reconsidering that.
'''

from collections import defaultdict, Counter
from argparse import ArgumentParser as AP

def ze(n):
    "zig-zag-encode"
    return -2 * n - 1 if n < 0 else 2 * n

def zd(n):
    "zig-zag-decode"
    return -(n+1) // 2 if n % 2 else n // 2

def tokenize(fnm):
    '''
    iterates over the numbers of the input
    '''
    if not (fnm.endswith(".zsq")):
        fnm = fnm + ".zsq"
    linecount = 0
    position = 0
    with open(fnm) as sqfile:
        '''
        No seek anymore: file does not need to be in 
        binary mode, no ascii-decoding. Don't move 
        yet, however, to a pytokr loop as we want
        to keep linecount for error warnings.
        '''
        for line in sqfile:
            linecount += 1
            for token in line.split():
                if token.startswith("#"):
                    print("This interpreter does not support"
                         f"comments like in {line},\n" 
                          "please clean up.")
                    exit(1)
                # ~ elif token.startswith("-"):
                    # ~ print(f"This interpreter does not support" 
                           # ~ "negatives like in {line},\n" 
                           # ~ "please clean up.")
                    # ~ exit(1)
                else:
                    try:
                        number = int(token)
                        if number < 0:
                            "ignore the -16777216 or -33554432 constant"
                            yield (position, 0)
                        if number != 0:
                            "keep them zig-sag-encoded"
                            yield (position, number)
                        position += 1
                    except ValueError:
                        print(f"Don't know what to do with {token} "
                              f"in line number {linecount}: {line}")
                        exit(1)


def dump(memory, length):
    print(f"length: {length}")
    for i in range(length + 1):
        print(f"{i}:{memory[i]}", end = ' ')
    print()

def run(memory, inpt):
    def read(inpt):
        for char in inpt:
            yield char
        yield ''

    outpt = list()
    inpt = read(inpt)
    step_cnt = 0
    pc = 0                # kept always decoded
    length = max(memory)
    while pc + 2 <= length:
        # ~ dump(memory, length)
        # ~ if input("see out? "):
            # ~ print("===", outpt)
            # ~ break
        step_cnt += 1
        a = memory[pc]    # all three still kept encoded here
        b = memory[pc + 1]
        c = memory[pc + 2]
        dif = zd(memory[zd(b)]) - zd(memory[zd(a)])
        if a == 1:
            "encoded -1"
            length = max(length, zd(b))
            ch = next(inpt)
            if ch:
                memory[zd(b)] = ze(ord(ch))
            else:
                "empty string as EOF, to be translated into ze(-1) = 1"
                memory[zd(b)] = 1
        elif b == 1:
            "encoded -1"
            out = chr(zd(memory[zd(a)]))
            outpt.append(out)
            print(f"Output after {step_cnt} steps.")
            # ~ print(f"Raw a, memory[zd(a)], zd: {a}, {memory[zd(a)]}, {zd(memory[zd(a)])}; out: {out}, outpt: {outpt}")
        elif c % 2 and dif <= 0:
            print(f"Exiting with output {outpt}; {step_cnt} steps completed.")
            return ''.join(outpt)
        else:
            length = max(length, zd(a), zd(b))
            memory[zd(b)] = ze(dif);
            if memory[zd(b)] % 2 or memory[zd(b)] == 0:
                pc = zd(c) - 3 # to offset the general +3
        pc += 3
    print("Emulator loop finished but no stop instruction found; " 
         f"pc = {pc}, last encoded {a} {b} {c}, output so far: {''.join(outpt)}")
    dump(memory, length)
    exit(1)


if __name__ == "__main__":
    apr = AP(description = 'A SUBLEQ interpreter.')
    apr.add_argument('filename', nargs = '?', default = None, 
                    help = "file containing the script"
                           " (suffix .sq assumed)")
    ap = apr.parse_args()
    memory = defaultdict(int)
    memory.update(tokenize(ap.filename)) # stores zz-encoded int's
    print(run(memory, input()))
    # ~ dump(memory, max(memory) + 1)

