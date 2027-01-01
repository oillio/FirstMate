#!/usr/bin/env python3
"""Guard for ADR-0016: fail on any bus transmit code outside the allowlist.

Standard library only. This is a text tripwire. It is not proof (ADR-0016, Consequences).
The real control is a code review of the one send function (see the pull request notes).

Rules:
  1. A send call, a Signal K PUT, or a gateway write may appear only in a file listed in
     `transmit_files` (tools/transmit-allowlist.json).
  2. A file that uses a CAN, NMEA 2000, or gateway library must be in `transmit_files` or in
     `receive_only_files`. Receive-only files may not contain a send call.
  3. In a `transmit_files` file, each number that looks like a PGN or a CAN ID must be an
     allowed PGN.
  4. The allowlist must exist and be valid.

There is no inline suppression comment on purpose.

Usage: python3 tools/check_transmit_guard.py [--head DIR] [ROOT]
       python3 tools/check_transmit_guard.py --export REF DIR   (unpack a commit as data, no attributes)
  ROOT  holds the trusted allowlist. In CI it is the BASE commit. Default: this repository.
  DIR   the tree to scan. In CI it is the pull request head, read as data. Default: ROOT.
The script never imports or runs anything from DIR.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ALLOWLIST = "tools/transmit-allowlist.json"
SUFFIXES = {
    ".rs", ".py", ".pyx", ".ts", ".tsx", ".js", ".mjs", ".cjs", ".jsx", ".mts", ".cts", ".c", ".cc", ".cxx", ".h", ".hh", ".hxx", ".cpp", ".hpp", ".inc", ".go",
    ".sh", ".bash", ".service", ".yml", ".yaml", ".toml", ".json", ".cfg", ".ini", ".conf", ".mk",
}  # fmt: skip
NAMES = {"Makefile", "Dockerfile", "Containerfile"}
# Skipped at any depth in a work tree (build output and local environments are not committed).
SKIP_ANYWHERE = {".git", "node_modules", "target", "__pycache__", ".venv", "venv"}
# Skipped at any depth in a committed tree (--head). A commit can hold source in a folder with one of
# the names above, for example src/target/mod.rs. Only .git stays skipped.
SKIP_COMMITTED = {".git"}
# Skipped only at the top level of the repository.
SKIP_TOP = {"docs", "tests", "data"}
# The guard describes its own patterns. Its files are protected by adr-approval instead.
SKIP_FILES = {"tools/check_transmit_guard.py", ALLOWLIST}
SKIP_NAMES = {"package-lock.json", "pnpm-lock.yaml", "yarn.lock"}

# A call or a command that puts a frame, a PUT, or bytes on a bus or a gateway. Forbidden in
# every file that is not in transmit_files.
SEND = [
    ("rust transmit or write_frame", r"\btransmit\s*\(|\bwrite_frame\w*|\bsend_frame\w*|\bwrite_all_frames\w*"),
    ("bus send_periodic", r"\.send_periodic\s*\(|\.send_all\s*\("),
    (
        "send on a bus, socket, or port object",
        r"(?:\w*(?:bus|sock|serial|gateway|tty)\w*|(?<![A-Za-z])(?:can|gw|ser|port)\w*)(?:\s|\\)*\.(?:\s|\\)*(?:send|write|transmit)\w*\s*\(",
    ),
    ("datagram send", r"\bsendto\s*\(|\.send_to\s*\("),
    ("signalk or canboat send", r"\bsendPGN\b|\bsendPgn\b|nmea2000JsonOut|nmea2000out\b|\bnmea2000Out\b|emit\(\s*['\"]nmea2000"),
    ("signalk PUT (can command equipment)", r"\bputSelfPath\b|\bputPath\b|registerPutHandler|\bputHandler\b|[\"']put[\"']\s*:|(?<![\w.])put\s*:\s*\{|method\s*[:=]\s*[\"']PUT[\"']|\bPUT\b.{0,60}signalk|signalk.{0,60}\bPUT\b"),
    ("socketcan tool", r"\b(?:cansend|cangen|canplayer|cansequence|isotpsend|isotpperf|slcand|slcan_attach)\b"),
    ("raw can socket", r"\bCAN_RAW\b|\bAF_CAN\b|\bPF_CAN\b|\bSOCK_RAW\b|\bsocket\s*\(\s*(?:libc::)?29\b|\bSocketCan\w*::|\bCanSocket\b"),
]  # fmt: skip
# A CAN, NMEA 2000, or gateway library. Needs a listing in transmit_files or receive_only_files.
LIBRARY = [
    (
        "can library",
        r"^\s*(?:import\s+can\b|from\s+can\b|(?:#\[[^\]]*\]\s*)*(?:pub(?:\([^)]*\))?\s+)?(?:use|extern\s+crate)\s+(?:::)?(?:socketcan|embedded_can|canboat)\b)"
        r"|^\s*(?:[\w-]+\.)*(?:socketcan|embedded[-_]can|canboat)(?:\.\w+)?\s*="
        r"|^\s*\[(?:[\w-]+\.)*(?:socketcan|embedded[-_]can|canboat)\]"
        r"|\b(?:socketcan|embedded_can|canboat)::|canboatjs|@canboat/|[\"']socketcan[\"']"
        r"|^\s*(?:import|from)\s+nmea2000\b|[\"']nmea2000[\"']\s*:|signalk-to-nmea2000|nmea2000-signalk",
    ),
    ("can frame constructor", r"\bCan(?:Data|Fd|Remote|Error)?Frame\b|\bcan\.Message\b|\bMessage\s*\(\s*arbitration_id"),
    ("gateway library or format", r"actisense|\bngt-?1|\byd(?:nu|wg|gw)|\bPDGY|\bYDRAW|\bYDGW"),
    ("serial port", r"\bserial\.Serial\b|\bserialport\b|\btokio_serial\b|\bserialport::|\bpyserial\b"),
]  # fmt: skip
SEND_RES = [(n, re.compile(rx, re.IGNORECASE if n.startswith("signalk PUT") else 0)) for n, rx in SEND]
LIB_RES = [(n, re.compile(rx, re.IGNORECASE)) for n, rx in LIBRARY]
NUMBER_RE = re.compile(r"(?<![\w.])(0[xX][0-9a-fA-F_]+|\d[\d_]*)(?![\w.])")
PGN_LOW, PGN_HIGH = 59392, 131071  # ISO 11783 PGN range with proprietary messages: 0xE800 to 0x1FFFF


def load_allowlist(root: Path) -> tuple[dict | None, list[str]]:
    path = root / ALLOWLIST
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        allow = {
            "pgns": {int(p) for p in data["allowed_pgns"]},
            "transmit": {str(f) for f in data["transmit_files"]},
            "receive": {str(f) for f in data["receive_only_files"]},
        }
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return None, [f"{ALLOWLIST}: missing or invalid ({exc.__class__.__name__}: {exc})"]
    return allow, []


def is_scanned(path: Path, rel: Path, skip=SKIP_ANYWHERE) -> bool:
    parts = rel.parts
    if any(p in skip for p in parts) or parts[0] in SKIP_TOP:
        return False
    if rel.as_posix() in SKIP_FILES or path.name in SKIP_NAMES or path.is_symlink() or not path.is_file():
        return False
    if path.suffix in SUFFIXES or path.name in NAMES:
        return True
    if path.suffix == "":  # a script with no suffix: read the first line
        try:
            with path.open("rb") as handle:
                return handle.read(2) == b"#!"
        except OSError:
            return False
    return False


def code_files(tree: Path, skip=SKIP_ANYWHERE):
    for path in sorted(tree.rglob("*")):
        rel = path.relative_to(tree)
        if is_scanned(path, rel, skip):
            yield path, rel.as_posix()


SYMLINK_MARK = b"GUARD-SYMLINK\n"
LFS_MARK = b"version https://git-lfs"


def special_files(tree: Path, skip=SKIP_ANYWHERE):
    """Yield (path, problem) for each file that the scan cannot read as code.

    - A symlink (a real one, or an exported placeholder). The guard never follows a symlink.
    - A Git LFS pointer. The real file is not in git, so the scan sees only the pointer.
    - A .gitattributes line with filter=. A filter changes the file that a checkout writes.
    """
    for path in sorted(tree.rglob("*")):
        rel = path.relative_to(tree)
        if any(p in skip for p in rel.parts) or rel.parts[0] in SKIP_TOP:
            continue
        if path.is_symlink():
            yield rel.as_posix(), "symlink. The guard does not follow symlinks. Use a real file."
        elif path.is_file():
            try:
                with path.open("rb") as handle:
                    start = handle.read(64)
                    if path.name == ".gitattributes":
                        start = start + handle.read()
            except OSError:
                continue
            if start.startswith(SYMLINK_MARK):
                yield rel.as_posix(), "symlink. The guard does not follow symlinks. Use a real file."
            elif start.startswith(LFS_MARK):
                yield rel.as_posix(), "Git LFS pointer. The scan cannot read the real file. Do not use LFS."
            elif path.name == ".gitattributes" and re.search(rb"\bfilter\s*=", start):
                yield rel.as_posix(), ".gitattributes sets filter=. A filter changes what a checkout writes."


# In a receive_only file, a send-like name is an error wherever it appears: a method, a path, a plain function,
# a generic call (write_all::<u8>(x)), or a call through parentheses ((Write::write_all)(x)). The receiver and
# the spelling of the call do not matter. Names such as output and input_len do not start with these words. A file
# that may touch a bus library must not write at all. Display code uses write!(f, ...), which is allowed.
STRICT_SEND = re.compile(
    r"(?<![A-Za-z0-9])(?!write(?:ln)?!\s*[(\[{]\s*f\b)(?:\w*_)?p?(?:send|write|transmit|emit|put)\w*"
    r"|\bwrite(?:ln)?!\s*[(\[{]\s*(?!f\b)"
    r"|\bf(?:write|puts|putc)\b|\bcopyfileobj\b|\bfile\s*=",
    re.IGNORECASE,
)
# Case matters here: the Copy trait is fine, the copy function is not.
STRICT_CASE = re.compile(
    r"\bcopy(?:_\w+)?\b"
    # Capabilities that give a Rust file a writer: sockets, ports, files, processes, async I/O.
    r"|\b(?:libc|nix|mio|socket2|tokio|async_std|smol|serialport|tokio_serial)\b"
    r"|\bstd\s*::\s*(?:net|os|process|fs)\b|\bWrite\b|\bOpenOptions\b|\bFile\s*::\s*create\b"
)

# In Rust and TOML code, the crate name anywhere outside a comment is a use of the crate. This closes
# every alias form: spacing around "::", use trees, "package = ..." renames. Comments may name it.
CRATE_WORD = re.compile(r"\b(?:canboat|socketcan|embedded[-_]can)\b")


# Rust can compile a module from any file that #[path] names, and include! pastes any file as code. The scan
# does not read that file. So both forms are an error outside transmit_files. include_str! and include_bytes!
# give data, not code, and stay allowed. The word "include" alone is an error, so a rename (use ... as inc)
# does not hide the macro. "path =" after "[", "(", or "," is an error, so cfg_attr does not hide it. The raw
# form r#path is an error too. A macro metavariable can supply the word "path", so "[", "(", or "," then a
# metavariable, then "=" or another metavariable is an error. The idiom $(#[$m])* stays allowed.
# The guard does not expand macros. A macro can still build a #[path] attribute or an include! call in a form
# that the scan does not see. The independent review looks for it (.agents/prompts/independent-review.md), and
# a process rule puts a component that can transmit on the critical list before it runs on the bus of the boat
# (AGENTS.md section 5). CI checks a change to the list, not what runs on the boat.
HIDDEN_CODE = re.compile(r"\binclude\b|[\[(,]\s*(?:r#)?path\s*=|[\[(,]\s*\$\w+\s*(?:=(?!=)|\$)")

_RUST_CHAR = re.compile(r"'(?:\\.[^']*|[^\\'\n])'")
_RUST_RAW = re.compile(r'[bc]?r(#*)"')


def _blank(text: str) -> str:
    """Replace text with spaces. Keep each newline, so line numbers stay the same."""
    return re.sub(r"[^\n]", " ", text)


def strip_comments(suffix: str, text: str) -> str:
    """Remove comments from Rust or TOML text. Keep the line count and keep every string.

    A comment mark inside a string is not a comment. A small scanner walks the text and tracks
    strings, so a string such as "http://x" or "/*" cannot hide the code after it.
    """
    out: list[str] = []
    i, n = 0, len(text)
    rust = suffix == ".rs"
    while i < n:
        c = text[i]
        if rust and text.startswith("//", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            out.append(_blank(text[i:j]))
            i = j
        elif rust and text.startswith("/*", i):
            depth, j = 1, i + 2
            while j < n and depth:
                if text.startswith("/*", j):
                    depth, j = depth + 1, j + 2
                elif text.startswith("*/", j):
                    depth, j = depth - 1, j + 2
                else:
                    j += 1
            out.append(_blank(text[i:j]))
            i = j
        elif not rust and c == "#":
            j = text.find("\n", i)
            j = n if j < 0 else j
            out.append(_blank(text[i:j]))
            i = j
        elif rust and (m := _RUST_RAW.match(text, i)) and (i == 0 or not (text[i - 1].isalnum() or text[i - 1] == "_")):
            close = '"' + m.group(1)
            j = text.find(close, m.end())
            j = n if j < 0 else j + len(close)
            out.append(text[i:j])
            i = j
        elif c == '"' or (not rust and c == "'"):
            triple = text.startswith(c * 3, i) and not rust
            quote = c * 3 if triple else c
            j = i + len(quote)
            while j < n:
                if text[j] == "\\" and (rust or c == '"'):
                    j += 2
                elif text.startswith(quote, j):
                    j += len(quote)
                    break
                elif text[j] == "\n" and not triple and not rust:
                    break  # an unclosed TOML string ends at the line end
                else:
                    j += 1
            out.append(text[i:j])
            i = j
        elif rust and c == "'" and (m := _RUST_CHAR.match(text, i)):
            out.append(m.group(0))
            i = m.end()
        else:
            out.append(c)
            i += 1
    return "".join(out)


def number_value(text: str) -> int | None:
    try:
        return int(text.replace("_", ""), 0) if text[:2].lower() == "0x" else int(text.replace("_", ""))
    except ValueError:
        return None


def pgn_candidates(value: int) -> list[int]:
    """The PGN values that a number can stand for: the number, or the PGN inside a 29-bit CAN ID."""
    out = []
    if PGN_LOW <= value <= PGN_HIGH and value & (value - 1) and (value + 1) & value:
        out.append(value)  # skip powers of two and 2^n - 1: they are sizes, not PGNs
    if 0x01000000 <= value <= 0x1FFFFFFF:
        pf = (value >> 16) & 0xFF
        pgn = (value >> 8) & 0x3FFFF if pf >= 240 else (value >> 8) & 0x3FF00
        out.append(pgn)
    return out


def scan(root: Path, head: Path | None = None, notes: list[str] | None = None) -> list[str]:
    allow, errors = load_allowlist(root)
    if allow is None:
        return errors
    tree = head or root
    if head is not None and not (head / ALLOWLIST).is_file():
        return [f"{ALLOWLIST}: deleted in the head. adr-approval needs the skipper's LGTM for this."]
    if head is not None and (head / ALLOWLIST).read_bytes() != (root / ALLOWLIST).read_bytes():
        # The pull request changes the allowlist. Use the new one, so the first transmit file can
        # merge in one pull request. The change is safe because adr-approval protects the allowlist
        # and needs the skipper's LGTM. adr-approval runs from the base commit.
        allow, head_errors = load_allowlist(head)
        if allow is None:
            return head_errors
        if notes is not None:
            notes.append(f"NOTE {ALLOWLIST} changed in the head. The head allowlist is used. adr-approval must pass.")
    skip = SKIP_ANYWHERE if head is None else SKIP_COMMITTED
    for rel, problem in special_files(tree, skip):
        errors.append(f"{rel}: {problem}")
    for kind in ("transmit", "receive"):
        for name in sorted(allow[kind]):
            if not (tree / name).is_file():
                errors.append(f"{ALLOWLIST}: {kind} file '{name}' does not exist")
    for path, rel in code_files(tree, skip):
        can_send = rel in allow["transmit"]
        listed = can_send or rel in allow["receive"]
        library_reported = False
        text = path.read_text(encoding="utf-8", errors="replace")
        if not can_send:
            # Match the whole text, so a call split over lines, or a comment between the object and
            # the method (port/*c*/.write_all), is still one call. Rust comments are removed first.
            body = strip_comments(path.suffix, text) if path.suffix == ".rs" else text
            seen = set()
            for name, rx in SEND_RES:
                for match in rx.finditer(body):
                    number = body.count("\n", 0, match.start()) + 1
                    if (name, number) not in seen:
                        seen.add((name, number))
                        errors.append(
                            f"{rel}:{number}: {name} outside transmit_files (ADR-0016). "
                            "Only allowlisted PGNs may go on the bus."
                        )
            if path.suffix == ".rs":
                for match in HIDDEN_CODE.finditer(body):
                    number = body.count("\n", 0, match.start()) + 1
                    errors.append(
                        f"{rel}:{number}: include! or #[path] outside transmit_files (ADR-0016). "
                        "It pulls in code that the scan does not read."
                    )
        if rel in allow["receive"] and not can_send:
            body = strip_comments(path.suffix, text) if path.suffix == ".rs" else text
            hits = {}
            for rx in (STRICT_SEND, STRICT_CASE):
                for match in rx.finditer(body):
                    hits.setdefault(body.count("\n", 0, match.start()) + 1, match.group(0))
            for number in sorted(hits):
                errors.append(
                    f"{rel}:{number}: '{hits[number].strip()}' in a receive_only file (ADR-0016). "
                    "A receive-only file may not send, write, copy, or hold a socket, port, or file writer."
                )
        code = strip_comments(path.suffix, text).splitlines() if path.suffix in (".rs", ".toml") else []
        for number, line in enumerate(text.splitlines(), 1):
            if (
                code
                and not listed
                and not library_reported
                and number <= len(code)
                and CRATE_WORD.search(code[number - 1])
            ):
                errors.append(
                    f"{rel}:{number}: can library crate in a file that is not in transmit_files "
                    "or receive_only_files (ADR-0016)."
                )
                library_reported = True
            if not listed and not library_reported:
                for name, rx in LIB_RES:
                    if rx.search(line):
                        errors.append(
                            f"{rel}:{number}: {name} in a file that is not in transmit_files "
                            "or receive_only_files (ADR-0016)."
                        )
                        library_reported = True
                        break
            if can_send:
                for match in NUMBER_RE.finditer(line):
                    value = number_value(match.group(1))
                    if value is None:
                        continue
                    for pgn in pgn_candidates(value):
                        if pgn not in allow["pgns"]:
                            errors.append(f"{rel}:{number}: PGN {pgn} is not in allowed_pgns (ADR-0016).")
    return errors


def export_tree(ref: str, dest: Path) -> None:
    """Write the files of a git commit to dest as plain data, with no attribute rules.

    `git archive` obeys export-ignore in a .gitattributes file of the tree, so a pull request could
    hide files from the scan. This uses git ls-tree and git cat-file. Neither reads attributes.

    The tree is untrusted. This function never creates a symlink and never writes outside dest:
    - A symlink entry becomes a small file that starts with SYMLINK_MARK. The scan fails on it.
    - A path that is absolute, has "..", or has an empty or "." part fails.
    - Each file is created with O_EXCL and O_NOFOLLOW. A duplicate path fails.
    - Each parent folder must resolve to a place inside dest.
    - A submodule entry is skipped.
    """
    dest.mkdir(parents=True, exist_ok=True)
    base = dest.resolve()
    listing = subprocess.run(
        ["git", "ls-tree", "-r", "-z", "--full-tree", ref], check=True, capture_output=True
    ).stdout.split(b"\0")
    for entry in filter(None, listing):
        meta, _, raw_path = entry.partition(b"\t")
        mode, kind, sha = meta.decode().split()
        path = raw_path.decode("utf-8", errors="surrogateescape")
        parts = path.split("/")
        if path.startswith("/") or any(p in ("", ".", "..") for p in parts) or "\0" in path:
            raise SystemExit(f"unsafe path in tree: {path!r}")
        if kind != "blob":
            continue  # a submodule (commit) has no files here
        data = subprocess.run(["git", "cat-file", "blob", sha], check=True, capture_output=True).stdout
        if mode == "120000":
            data = SYMLINK_MARK + data
        target = base.joinpath(*parts)
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.parent.resolve().is_relative_to(base):
                raise SystemExit(f"path leaves the export folder: {path!r}")
            fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
        except OSError as exc:
            raise SystemExit(f"cannot export {path!r} ({exc.__class__.__name__}): duplicate or unsafe path") from exc
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)


def main(argv: list[str]) -> int:
    args = argv[1:]
    if "--export" in args:  # --export REF DIR
        i = args.index("--export")
        export_tree(args[i + 1], Path(args[i + 2]))
        return 0
    head = None
    if "--head" in args:
        i = args.index("--head")
        head = Path(args[i + 1]).resolve()
        del args[i : i + 2]
    root = Path(args[0]).resolve() if args else Path(__file__).resolve().parent.parent
    notes: list[str] = []
    errors = scan(root, head, notes)
    for line in notes:
        print(line)
    for line in errors:
        print(f"ERROR {line}")
    if errors:
        print(f"FAIL: {len(errors)} transmit guard error(s)")
        return 1
    print("PASS: no transmit code outside the ADR-0016 allowlist")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
