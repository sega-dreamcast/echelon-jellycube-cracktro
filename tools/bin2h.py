"""Writes a binary file as a C array, 30 values per line.

    python bin2h.py input.bin array_name output.h
"""
import sys


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    src, name, out = sys.argv[1:]
    data = open(src, 'rb').read()
    lines = ['unsigned char %s[] = {' % name]
    for i in range(0, len(data), 30):
        lines.append(', '.join(str(b) for b in data[i:i + 30]) + ',')
    lines.append('};')
    with open(out, 'w', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main()
