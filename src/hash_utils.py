#!/usr/bin/env python3
import hashlib
import os
import re
import sys
from typing import List, Dict, Optional, Tuple, Set

HEX_RE = re.compile(r"^[0-9a-fA-F]+$")
HEX_SEARCH_RE = re.compile(r"\b([0-9a-fA-F]{32,128})\b", re.IGNORECASE)
COLON_HASH_RE = re.compile(r"\b(\w+:[0-9a-fA-F]{32,128})\b", re.IGNORECASE)


def get_system_hashes() -> Dict[int, List[str]]:
    alg_map: Dict[int, Set[str]] = {}

    for alg in sorted(hashlib.algorithms_available):
        if "shake" in alg:  # ignore variable-length hashes
            continue
        try:
            h = hashlib.new(alg, b"")
            length = len(h.hexdigest())
            alg_map.setdefault(length, set()).add(alg)
        except Exception:
            pass

    if "blake2b" in hashlib.algorithms_available:
        alg_map.setdefault(128, set()).add("blake2b")
    if "blake2s" in hashlib.algorithms_available:
        alg_map.setdefault(64, set()).add("blake2s")

    return {length: sorted(list(algs)) for length, algs in alg_map.items()}


LENGTH_TO_ALG: Dict[int, List[str]] = get_system_hashes()
ALL_KNOWN_ALGS: List[str] = sorted(
    list(set(alg for algs in LENGTH_TO_ALG.values() for alg in algs))
)

PREFERRED_ALG_BY_LENGTH: Dict[int, str] = {
    32: "MD5",
    40: "SHA1",
    56: "SHA224",
    64: "SHA256",
    96: "SHA384",
    128: "SHA512",
}


def print_progress_bar(done: int, total: int, width: int = 40):
    percent = (done * 100) / total if total else 100
    filled_len = int(width * done // total) if total else width
    bar = "█" * filled_len + "-" * (width - filled_len)
    print(f"\rProgress: |{bar}| {percent:.1f}%", end="")
    if done >= total:
        print()


def compute_hashes(
    file_path: str, algs: List[str], chunk_size: int = 1024 * 64
) -> Dict[str, str]:
    hash_objs = {a: hashlib.new(a) for a in algs}

    try:
        total = os.path.getsize(file_path)
    except OSError as e:
        print(f"\n❌ ERROR: Could not get file size for '{file_path}'. {e}")
        return {}

    print(
        f"\n🔄 Calculating {', '.join([a.upper() for a in algs])} for '{os.path.basename(file_path)}'..."
    )
    print_progress_bar(0, total)

    try:
        done = 0
        with open(file_path, "rb") as f:
            while chunk := f.read(chunk_size):
                for h in hash_objs.values():
                    h.update(chunk)
                done += len(chunk)
                print_progress_bar(done, total)
    except OSError as e:
        print(f"\n❌ ERROR: Could not read file '{file_path}'. {e}")
        return {}

    print("\n✅ Hash calculation finished!")
    return {a.upper(): h.hexdigest() for a, h in hash_objs.items()}


def detect_algorithm(hash_value: str) -> Tuple[List[str], str]:
    hash_value = hash_value.strip()
    if ":" in hash_value:
        try:
            alg, val = hash_value.split(":", 1)
            return [alg.upper()], val.strip().lower()
        except ValueError:
            pass

    length = len(hash_value)
    preferred = PREFERRED_ALG_BY_LENGTH.get(length)
    return ([preferred], hash_value.lower()) if preferred else ([], hash_value.lower())


def validate_file_path(file_path: str) -> Tuple[Optional[str], Optional[str]]:
    file_path = file_path.strip('"').strip()
    if os.path.isfile(file_path) and os.access(file_path, os.R_OK):
        return file_path, None
    return None, f"⚠️ File not found or unreadable: {file_path}\n"


def parse_hash_input(hash_source: str) -> Tuple[Optional[List[str]], Optional[str]]:
    hash_source = hash_source.strip('"').strip()
    hashes_found: Set[str] = set()

    if os.path.isfile(hash_source):
        try:
            with open(hash_source, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue

                    for cm in COLON_HASH_RE.findall(line):
                        hashes_found.add(cm)
                        line = line.replace(cm, "")

                    for m in HEX_SEARCH_RE.findall(line):
                        hashes_found.add(m)
        except OSError as e:
            return None, f"⚠️ Could not read hash file: {e}"

    else:
        for cm in COLON_HASH_RE.findall(hash_source):
            hashes_found.add(cm)
        for token in hash_source.split():
            if HEX_RE.match(token) and len(token) in LENGTH_TO_ALG:
                hashes_found.add(token)

    if not hashes_found:
        return None, "⚠️ That doesn't look like a valid hash or file path."

    # Prefer SHA-256 automatically
    sorted_hashes = sorted(hashes_found)
    sha256_candidates = [
        h for h in sorted_hashes if len(h.replace("SHA256:", "")) == 64
    ]

    if sha256_candidates:
        chosen = sha256_candidates[:1]
    else:
        chosen = sorted_hashes[:1]  # default fallback

    print(f"\n✅ Using hash value:")
    for h in chosen:
        print(f"   - {h[:80]}...")

    print()
    return chosen, None
