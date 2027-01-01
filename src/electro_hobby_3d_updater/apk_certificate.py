# =============================================================================
# ELECTRO-HOBBY-3D-UPDATER - The certificate an Android app is signed with: apk_certificate.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Which certificate an APK is signed with. Only the certificates that the APK Signing Block declares are read (signature schemes v2, v3 and v3.1; a v1-only APK has
none). The signature itself is not verified here: the phone does that when the app is installed, so an APK that merely names the right certificate does not install there.
Standard library only."""
from __future__ import annotations

import hashlib
import struct
import zipfile
import zlib
from collections.abc import Iterator
from pathlib import Path

#: SHA-256 of the certificate the published Android app of TOOLS is signed with (a public fingerprint, not a key).
RELEASE_CERTIFICATE_SHA256 = "2cdf8b38d87c6d625fd5daf3756de39ec8036d1e88fc47766f56cd8f73411794"
_MAGIC = b"APK Sig Block 42"
_END_OF_DIRECTORY = b"PK\x05\x06"
_SCHEMES = (0x7109871A, 0xF05368C0, 0x1B93AD61)  # v2, v3, v3.1
_MAX_BLOCK = 16 * 1024 * 1024


def _items(data: bytes) -> Iterator[bytes]:
    """The parts of a sequence of length-prefixed values. Raises ValueError when a length leaves the data."""
    offset = 0
    while offset < len(data):
        if offset + 4 > len(data):
            raise ValueError("cut length")
        length = struct.unpack_from("<I", data, offset)[0]
        end = offset + 4 + length
        if end > len(data):
            raise ValueError("cut value")
        yield data[offset + 4:end]
        offset = end


def _signing_block(apk: Path) -> bytes:
    """The entries of the APK Signing Block, or b"" when the file has none. Raises ValueError for a damaged file."""
    size = apk.stat().st_size
    with open(apk, "rb") as handle:
        handle.seek(max(0, size - 65557))  # the end record and the longest comment
        tail = handle.read()
        at = tail.rfind(_END_OF_DIRECTORY)
        while at >= 0 and not (at + 22 <= len(tail) and at + 22 + struct.unpack_from("<H", tail, at + 20)[0] == len(tail)):
            at = tail.rfind(_END_OF_DIRECTORY, 0, at)
        if at < 0:
            raise ValueError("not a zip file")
        directory = struct.unpack_from("<I", tail, at + 16)[0]
        if directory < 32 or directory > size:
            return b""
        handle.seek(directory - 24)
        footer = handle.read(24)
        if footer[8:] != _MAGIC:
            return b""
        length = struct.unpack_from("<Q", footer)[0]
        if not 24 <= length <= min(_MAX_BLOCK, directory - 8):
            raise ValueError("bad signing block size")
        handle.seek(directory - length - 8)
        block = handle.read(length + 8)
    if struct.unpack_from("<Q", block)[0] != length:
        raise ValueError("the two sizes of the signing block differ")
    return block[8:-24]


def _strings(chunk: bytes) -> list[str]:
    """The string pool of a compiled Android XML file."""
    header = struct.unpack_from("<H", chunk, 2)[0]
    count, _styles, flags, start = struct.unpack_from("<IIII", chunk, 8)
    utf8 = bool(flags & 0x100)
    found = []
    for offset in struct.unpack_from(f"<{count}I", chunk, header):
        at = start + offset
        if utf8:
            at += 2 if chunk[at] & 0x80 else 1   # the length in characters
            length = chunk[at]
            if length & 0x80:
                length = ((length & 0x7F) << 8) | chunk[at + 1]
                at += 1
            found.append(chunk[at + 1:at + 1 + length].decode("utf-8", "replace"))
        else:
            length = struct.unpack_from("<H", chunk, at)[0]
            if length & 0x8000:
                length = ((length & 0x7FFF) << 16) | struct.unpack_from("<H", chunk, at + 2)[0]
                at += 2
            found.append(chunk[at + 2:at + 2 + 2 * length].decode("utf-16-le", "replace"))
    return found


def version_name(apk: Path) -> str | None:
    """`versionName` of the manifest of the APK, or None when it cannot be read."""
    try:
        with zipfile.ZipFile(apk) as archive:
            if archive.getinfo("AndroidManifest.xml").file_size > _MAX_BLOCK:
                return None
            data = archive.read("AndroidManifest.xml")
        kind, offset = struct.unpack_from("<HH", data, 0)
        if kind != 0x0003:
            return None
        strings: list[str] = []
        while offset + 8 <= len(data):
            kind, header, size = struct.unpack_from("<HHI", data, offset)
            if size < 8 or offset + size > len(data):
                return None
            chunk = data[offset:offset + size]
            offset += size
            if kind == 0x0001:
                strings = _strings(chunk)
            elif kind == 0x0102 and strings[struct.unpack_from("<I", chunk, header + 4)[0]] == "manifest":   # the first element that matters
                start, width, count = struct.unpack_from("<HHH", chunk, header + 8)
                for index in range(count):
                    _space, name, raw, _size, _zero, data_type, value = struct.unpack_from("<IIIHBBI", chunk, header + start + index * width)
                    if strings[name] == "versionName":
                        if raw != 0xFFFFFFFF:
                            return strings[raw]
                        return strings[value] if data_type == 0x03 else None
                return None
        return None
    except (OSError, KeyError, IndexError, ValueError, struct.error, zipfile.BadZipFile, zlib.error, NotImplementedError, RuntimeError):
        return None


def fingerprints(apk: Path) -> list[str]:
    """The SHA-256 of the certificate of every signer of the APK. Empty when there is none that can be read."""
    try:
        pairs = _signing_block(apk)
        found: list[str] = []
        offset = 0
        while offset < len(pairs):
            length = struct.unpack_from("<Q", pairs, offset)[0]
            if not 4 <= length <= len(pairs) - offset - 8:
                raise ValueError("bad entry")
            scheme = struct.unpack_from("<I", pairs, offset + 8)[0]
            value = pairs[offset + 12:offset + 8 + length]
            offset += 8 + length
            if scheme not in _SCHEMES:
                continue
            for signer in _items(next(_items(value))):
                signed = next(_items(signer))
                parts = _items(signed)
                next(parts)  # the digests
                certificate = next(_items(next(parts)))
                found.append(hashlib.sha256(certificate).hexdigest())
        return found
    except (OSError, ValueError, struct.error, StopIteration):
        return []
