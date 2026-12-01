#!/usr/bin/env python3
"""Scrub check: no machine path, e-mail address, IP address, host, user or private project name in the files.

  python3 tests/check_scrub.py              every file tracked by git (run from anywhere inside the repository)
  python3 tests/check_scrub.py --root DIR   every file under DIR (for a tree that is not committed yet)

Every file is read as bytes. `.gz` files are decompressed first; binary files (GDS, OpenAccess, Techgen output) are
searched in their printable strings, so a path inside a binary is found as well; PNG images in their text chunks. Checks:

  home      a home-directory path (home or Users as the first folder of an absolute path)
  email     an e-mail address
  ipv4      a dotted IPv4 address
  internal  a folder or script name of the private build tree (the replacement-cell folders, hand-over notes, ...)
  private   a word whose salted SHA-256 is in PRIVATE below: the user, host and folder names of the machines this
            release was built on. Only the hashes are stored here, so this file does not publish the words it
            looks for. Words are runs of letters, digits and underscores, also split at underscores and with
            trailing digits removed (so `name3`, `name_char.py` and `/x/name/` all match `name`).

Exits 1 and lists every hit (file, check, the text around it) if anything is found.
"""
import argparse
import gzip
import hashlib
import re
import struct
import subprocess
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SALT = b'sky130-scrub-v1:'
PRIVATE = {   # first 20 hex digits of sha256(SALT + lower-case word)
    '8fd28e330d08810bed44', '0edbb8600719ce4bba67', '9de4e9b99c04e36ce904', '8be33fb5b5746a0d3ef4',
    '913a8c5e13c79b98cbfd', '220444a7e0a5404552df', '02e816618c7fea8c8339', 'a989d1deb341cc92db90',
    '652be03a2d8f221137d3', 'efebbfa129bdaba5e41d', 'f38a19905a140f1dab3b', '8ed53c76b84ce6c0ec5d',
    '7cb73f8e388754a4b370', '0359bfd8ebee89469ea2', 'bd2fef2b20d7c85b810e', '7d1fcab534a2f0b1ea5d',
    '0be6a501119b8418025d', '6ec80871904efca22135', 'f6e6edfe2a41748dd2a3', 'f8bbadd0652aef7f5992',
    'e8a26f954b51508bc111', '32fc3e160fa0f476e864', '14f9a9e8f2ae4b045b34', 'a7cd6929f529fb91281c',
    'd9a5e4890cbde6da754e', '58ac9fc89259e7c5222a', '825d8e2cc9196f94da14', '6494c93644488bf79323',
    '4128702de26a63ea3cb1', '2a5074714456392326c1', '6f407d0ce04a97db70a7',
}
CHECKS = {
    'home': re.compile(rb'/(?:home|Users)/[A-Za-z0-9_.-]+'),
    'email': re.compile(rb'[A-Za-z0-9][A-Za-z0-9._%+-]*@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}'),
    'ipv4': re.compile(rb'(?<![\d.])(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)(?:\.(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3}(?![\d.])'),
    # folders and scripts of the private build tree that a public reader cannot follow
    # (written so that this file does not match its own patterns)
    'internal': re.compile(rb'(?i)replacement[s]/|\bhando[f]f|\brelease_(?:a|b1|b2f?\d?|hand12)\b|\bb2_[a-z0-9_]+\.(?:py|sh)\b'
                           rb'|\bsc_(?:char|power|liberty|frozen)\b|maf32_compariso[n]|maxspeed_compariso[n]'),
}
# Known, harmless matches: (file or '*', check, start of the matched text) -> why it is allowed.
ALLOW = {
    ('*', 'ipv4', b'19.2.1.215'): "a tool version ('Models written by Liberate 19.2.1.215'), OSU's upstream Liberty",
}
WORD = re.compile(rb'[A-Za-z0-9_]+')
STRINGS = re.compile(rb'[\x20-\x7e\t\n\r]{3,}')
TEXT_SUFFIXES = {'.md', '.txt', '.py', '.sh', '.tcl', '.sdc', '.lib', '.lef', '.tlef', '.cdl', '.spice', '.scs', '.v',
                 '.pvl', '.json', '.yml', '.yaml', '.il', '.map', '.drf', '.patch', '.log', '.rpt', '.csv'}


def h(word):
    return hashlib.sha256(SALT + word).hexdigest()[:20]


def words(data):
    for w in set(WORD.findall(data)):
        w = w.lower()
        if w.isdigit():
            continue
        parts = {w} | set(w.split(b'_'))
        for p in list(parts):
            parts.add(p.rstrip(b'0123456789'))
        if any(p and h(p) in PRIVATE for p in parts):
            yield w


def png_text(data):
    """The text chunks of a PNG (tEXt, zTXt, iTXt): its only place for names and paths. The compressed image data
    is not searched (random bytes match short words by chance)."""
    out, i = [], 8
    while i + 8 <= len(data):
        n, kind = struct.unpack('>I4s', data[i:i + 8])
        body = data[i + 8:i + 8 + n]
        if kind == b'tEXt':
            out.append(body)
        elif kind == b'zTXt':
            key, _, rest = body.partition(b'\0')
            out.append(key + b' ' + zlib.decompress(rest[1:]))
        elif kind == b'iTXt':
            key, _, rest = body.partition(b'\0')
            flag, rest = rest[0], rest[2:]
            text = rest.split(b'\0', 2)[-1]
            out.append(key + b' ' + (zlib.decompress(text) if flag else text))
        i += 12 + n
    return b'\n'.join(out)


def content(path):
    data = path.read_bytes()
    if data[:8] == b'\x89PNG\r\n\x1a\n':
        return png_text(data)
    if path.suffix == '.gz':
        data = gzip.decompress(data)
    if path.suffix not in TEXT_SUFFIXES and b'\0' in data[:65536]:
        data = b'\n'.join(STRINGS.findall(data))      # binary: its printable strings
    return data


def scan(path, rel):
    hits = []
    data = content(path)
    for name, rx in CHECKS.items():
        for m in rx.finditer(data):
            if any((a[0] == '*' or Path(a[0]).name == Path(rel).name) and name == a[1] and m.group(0).startswith(a[2])
                   for a in ALLOW):
                continue
            hits.append((name, data[max(0, m.start() - 40):m.end() + 40]))
    for w in words(data):
        i = data.lower().find(w)
        hits.append(('private', data[max(0, i - 40):i + len(w) + 40]))
    return hits


def files(root):
    if root is None:
        out = subprocess.run(['git', 'ls-files', '-z'], cwd=ROOT, check=True, capture_output=True).stdout
        base = ROOT
        rels = [p for p in out.decode().split('\0') if p]
    else:
        base = Path(root).resolve()
        rels = sorted(str(p.relative_to(base)) for p in base.rglob('*') if p.is_file() and not p.is_symlink()
                      and not {'.git', '__pycache__'} & set(p.relative_to(base).parts))
    return base, rels


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--root', help='scan every file under this folder instead of the tracked files')
    a = ap.parse_args()
    base, rels = files(a.root)
    n = 0
    for rel in rels:
        p = base / rel
        if not p.is_file():
            continue
        for name, ctx in scan(p, rel):
            n += 1
            print('HIT %-8s %s: %r' % (name, rel, ctx.replace(b'\n', b' ')[:160]))
    print('scrub: %d files, %d hits' % (len(rels), n))
    sys.exit(1 if n else 0)


if __name__ == '__main__':
    main()
