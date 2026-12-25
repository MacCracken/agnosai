#!/usr/bin/env python3
"""check-log-lengths.py — a log literal's declared length must be its real length.

sakshi's logging API takes (pointer, length) pairs rather than NUL-terminated
strings, so the byte count is hand-written at every call site and nothing checks
it. Both ways of getting it wrong fail SILENTLY:

  * **One too many** hands sakshi the NUL terminator as part of the message. In
    JSON output that is an escaped NUL inside the string — legal JSON that breaks
    naive consumers. `src/main.cyr`'s shutdown line ended `gracefully\u0000` that way.
  * **One too few** truncates the last characters. A multi-byte `—` counted as one
    byte did that to 16 messages here, up to 5 bytes short.

Neither is a compile error, neither is a lint warning, and neither fails a test:
the suites check what handlers return, not what they log. Adopted verbatim from
agnostic (its `scripts/check-log-lengths.py`) at 2.1.7, roadmap B28, which found
17 such literals in this tree; `scripts/check-clean.sh` runs it. Its byte count
double-counted every non-ASCII byte until 2.1.8; see `byte_len`.

Since 2.6.2 it also holds every log call in src/ to its module's `target` and to
`src/log.cyr`, which puts the target and the span's ids on the line (ADR 042).

Exits non-zero on any mismatch. Run from the repo root.
"""
import codecs
import glob
import re
import sys

# sakshi_info("msg", N) and its level siblings.
BARE = re.compile(
    r'\b(sakshi_(?:info|warn|error|debug|trace))\(\s*"((?:[^"\\]|\\.)*)"\s*,\s*(\d+)\s*\)')

# agnosai_log("target", sc, LEVEL, "msg", N) and agnosai_log_kv("target", sc, LEVEL, "msg", N, "key", K, ...),
# which every log line in src/ goes out through since 2.6.2 (src/log.cyr, ADR 042). The span context
# is any expression, one level of calls deep or two.
_SC = r'(?:[^,()]|\((?:[^()]|\([^()]*\))*\))+'
AGN = re.compile(
    r'\bagnosai_log(?:_kv)?\(\s*"([^"]*)"\s*,\s*' + _SC + r'\s*,\s*[A-Za-z_]+\s*,\s*'
    r'"((?:[^"\\]|\\.)*)"\s*,\s*(\d+)\s*[,)]')
AGN_KEY = re.compile(
    r'\bagnosai_log_kv\(\s*"[^"]*"\s*,\s*' + _SC + r'\s*,\s*[A-Za-z_]+\s*,\s*' + _SC + r'\s*,\s*' + _SC
    + r'\s*,\s*"((?:[^"\\]|\\.)*)"\s*,\s*(\d+)\s*,')

# A module's own helper in front of either, `_agnosai_sse_warn("msg", N, "key", K, value)` and the like: the first literal
# with a length after it, and the one after that when it follows at once. Through 2.8.7 these went unread, and five
# messages had shipped a letter or two short.
WRAPPED = re.compile(
    r'\b(_agnosai_\w*_(?:log|warn|info|debug|error)\w*)\((?:[^"();{}]|\((?:[^()"]|\([^()"]*\))*\))*'
    r'"((?:[^"\\]|\\.)*)"\s*,\s*(\d+)\b(?:\s*,\s*"((?:[^"\\]|\\.)*)"\s*,\s*(\d+)\b)?')

# Every call, whatever its message is, for its target.
AGN_ANY = re.compile(r'\bagnosai_log(?:_kv)?\(\s*("[^"]*"|[^,\s]+)')
# A log call that goes round src/log.cyr, so its line has no target and no span.
BYPASS = re.compile(r'\bsakshi_(?:log_kv|info|warn|error|debug|trace|fatal)\(')

# agnostic_log_kv_str/int(LEVEL, "msg", N, "key", K, ...)
KV = re.compile(
    r'\b(agnostic_log_kv_(?:str|int))\(\s*[A-Za-z_]+\s*,\s*'
    r'"((?:[^"\\]|\\.)*)"\s*,\s*(\d+)\s*,\s*'
    r'"((?:[^"\\]|\\.)*)"\s*,\s*(\d+)\s*,')

# sakshi_log_kv(LEVEL, "msg", N, "key", K, ...)
SAKSHI_KV = re.compile(
    r'\bsakshi_log_kv\(\s*[A-Za-z_]+\s*,\s*'
    r'"((?:[^"\\]|\\.)*)"\s*,\s*(\d+)\s*,\s*'
    r'"((?:[^"\\]|\\.)*)"\s*,\s*(\d+)\s*,')


def byte_len(literal):
    """The length sakshi is actually handed: bytes, after resolving escapes.

    `codecs.escape_decode` works on the UTF-8 BYTES: it resolves `\\n`, `\\0`,
    `\\\\`, `\\"` and the rest and leaves every other byte as it is. The form this
    replaced, `literal.encode().decode("unicode_escape").encode("utf-8")`, decoded
    those bytes as Latin-1 and re-encoded each one as UTF-8, so every non-ASCII
    byte counted twice and a `—` (3 bytes) read as 6. Through 2.1.7 the gate
    passed four `src/main.cyr` warnings that overran by 3 bytes, a NUL and two
    bytes of the next literal, because B28 had set them to that count (2.1.8).
    """
    return len(codecs.escape_decode(literal.encode("utf-8"))[0])


# Known byte counts, checked before any file is scanned: a checker that mismeasures
# passes every literal sized by its own count. Each pair is (literal as written in
# source, bytes sakshi is handed).
SELF_TEST = [
    ("plain ascii", 11),
    ("a — b", 7),                  # an em dash is 3 bytes
    ("café", 5),                   # a 2-byte character
    ("line\\n", 5),                     # \n is one byte
    ("nul\\0", 4),                      # \0 is one byte
    ("q\\\"q", 3),                      # \" is one byte
    ("back\\\\slash", 10),              # \\ is one byte
]


def self_test():
    wrong = [(lit, want, byte_len(lit)) for lit, want in SELF_TEST if byte_len(lit) != want]
    for lit, want, got in wrong:
        print("    self-test: %r is %d bytes, byte_len says %d" % (lit, want, got))
    return not wrong


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def describe(declared, actual):
    if declared == actual + 1:
        return "declares the NUL terminator"
    if declared > actual:
        return "overruns by %d" % (declared - actual)
    return "truncates by %d" % (actual - declared)


def target_of(path):
    """The module path a file's log lines carry, as `tracing` made one from a Rust module's."""
    name = path[len("src/"):-len(".cyr")]
    if name == "main":
        return "agnosai"
    if name.endswith("/mod"):
        name = name[:-len("/mod")]
    return "agnosai::" + name.replace("/", "::")


def code_only(text):
    """The text with every comment blanked, its length and its lines kept."""
    out = []
    for line in text.split("\n"):
        i, quoted = 0, False
        while i < len(line):
            c = line[i]
            if quoted and c == "\\":
                i += 2
                continue
            if c == '"':
                quoted = not quoted
            elif c == "#" and not quoted:
                break
            i += 1
        out.append(line[:i] + " " * (len(line) - i))
    return "\n".join(out)


def check_source(path, text, bad):
    """What a log call in src/ must be, beyond its lengths: this module's, and through src/log.cyr."""
    if path == "src/log.cyr":
        return
    want = target_of(path)
    code = code_only(text)
    for m in AGN_ANY.finditer(code):
        if m.group(1) != '"%s"' % want:
            bad.append('    %s:%d  target %s, this module is "%s"'
                       % (path, line_of(text, m.start()), m.group(1), want))
    for m in BYPASS.finditer(code):
        bad.append("    %s:%d  %s bypasses agnosai_log: its line would carry no target and no span"
                   % (path, line_of(text, m.start()), m.group(0)[:-1]))


def check(path, bad):
    text = open(path, encoding="utf-8", errors="ignore").read()
    if path.startswith("src/"):
        check_source(path, text, bad)

    def note(pos, what, literal, declared):
        actual = byte_len(literal)
        declared = int(declared)
        if actual == declared:
            return
        bad.append(
            '    %s:%d  %s declared %d, actual %d (%s)\n        "%s"'
            % (path, line_of(text, pos), what, declared, actual,
               describe(declared, actual), literal))

    for m in BARE.finditer(text):
        note(m.start(), m.group(1) + " message", m.group(2), m.group(3))
    for m in AGN.finditer(text):
        note(m.start(), "agnosai_log message", m.group(2), m.group(3))
    for m in AGN_KEY.finditer(text):
        note(m.start(), "agnosai_log_kv key", m.group(1), m.group(2))
    for m in WRAPPED.finditer(text):
        note(m.start(), m.group(1) + " message", m.group(2), m.group(3))
        if m.group(4) is not None:
            note(m.start(), m.group(1) + " key", m.group(4), m.group(5))
    for m in KV.finditer(text):
        note(m.start(), m.group(1) + " message", m.group(2), m.group(3))
        note(m.start(), m.group(1) + " key", m.group(4), m.group(5))
    for m in SAKSHI_KV.finditer(text):
        note(m.start(), "sakshi_log_kv message", m.group(1), m.group(2))
        note(m.start(), "sakshi_log_kv key", m.group(3), m.group(4))


def main():
    if not self_test():
        print("error: byte_len mismeasures a known literal, so no length here can be trusted.")
        return 1
    bad = []
    paths =(sorted(glob.glob("src/**/*.cyr", recursive=True))
             + sorted(glob.glob("tests/*.tcyr"))
             + sorted(glob.glob("benches/*.bcyr")))
    for p in paths:
        check(p, bad)
    if bad:
        print("\n".join(bad))
        print("")
        print("error: a log call is wrong. A declared length that does not match its literal hands")
        print("       sakshi the NUL terminator (one too many) or truncates the message (one too few),")
        print("       and both fail silently at runtime. A call in src/ also names its own module and")
        print("       goes out through src/log.cyr (2.6.2).")
        return 1
    print("log lengths OK — every declared length matches its literal across %d files"
          % len(paths))
    return 0


sys.exit(main())
