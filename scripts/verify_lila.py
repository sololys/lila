#!/usr/bin/env python3
"""
Lila Orientation Room & Correspondence Strip Verifier / Sealer
==============================================================
Pure Python 3.10+ standard-library verifier implementing:
  1. Canonical subset-YAML card parser & formatter (strip/NNNN_<CARD_ID>.yaml).
  2. Exact-integer Clifford-torus L_2 geometry (d^2 + z^2 == 1, 16 of 24 sphere
     points), Johnson 2-bit step J_2(b1, b0) = (b0, 1 - b1), Klein-4 normalizer
     check, and 2-tick unimodular observability reconstruction.
  3. Strip chain integrity: EPOCH_SEQ, PREVIOUS (permanent CARD_ID), PREV_HASH
     (SHA-256 of previous card bytes), and reverse-topological TARGET DAG.
  4. Immutable public anchor enforcement (DOI, 40-hex public git commit/blob,
     or monolitt 7+ hex black-box descriptor; rejects mutable @main/@master).
  5. Deterministic auto-sync of ATLAS.md and OPEN.md summary blocks.
  6. Repository hygiene: 0 leaks, 0 SaaS badges, 0 MathJax collisions,
     0 plate defects, zero non-integer AST literals, and MANIFEST_SHA256.json.

Boundary: L1 deterministic software only (0.00 V DC, PHYSICAL_AUTHORITY = NONE).
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import sys
import textwrap
from typing import Any, Dict, List, Sequence, Tuple


DEFAULT_REPO_ROOT = Path(__file__).resolve().parents[1]
SELF_REL = "scripts/verify_lila.py"
MANIFEST_NAME = "MANIFEST_SHA256.json"
MANIFEST_DOMAIN = b"LILA_ORIENTATION_TREE_V1\n"
GENESIS_HASH = "GENESIS_" + ("0" * 64)

REQUIRED_KEYS: Tuple[str, ...] = (
    "CARD_ID",
    "EPOCH_SEQ",
    "PREVIOUS",
    "PREV_HASH",
    "TARGET",
    "ORIGIN",
    "POSITION",
    "CIRCLE_COORDS",
    "ROOT",
    "SCOPE",
    "ANCHOR",
    "RELATION",
    "CLAIM",
    "EVIDENCE",
    "OPEN",
)

VALID_SCOPES = frozenset(
    {
        "L0_ALGEBRA",
        "L1_VERIFIED_CODE",
        "ARCHITECTURE_PROPOSAL",
        "INSPIRED_BY",
        "HOLD_HYPOTHESIS",
    }
)

VALID_RELATIONS = frozenset(
    {
        "GENESIS",
        "EXTENDS",
        "REFINES",
        "VERIFIES",
        "DIVERGES",
    }
)

PUBLIC_REPOS_PATTERN = (
    "sololys|skrivevaerelset|epistemic-architectures-notes|"
    "epistemic-architectures|ky-rox-public-demonstrators|"
    "monolitt|flap-plopp|loop-engineering|lila|"
    "borsuk-projector-separation"
)

CARD_ID_RE = re.compile(r"^[A-Z0-9]+-[0-9]{4}$")
POSITION_RE = re.compile(r"^[01]{2}:[01]{2}$")
FILENAME_RE = re.compile(r"^([0-9]{4})_([A-Z0-9]+-[0-9]{4})\.yaml$")
DOI_ANCHOR_RE = re.compile(r"^doi:10\.5281/zenodo\.[0-9]+$")
GIT_ANCHOR_RE = re.compile(
    rf"^git:sololys/({PUBLIC_REPOS_PATTERN})@[0-9a-f]{{40}}(:[0-9a-f]{{40}})?$"
)
MONOLITH_ANCHOR_RE = re.compile(
    r"^monolith:MONOLITH_[IVX]+_[A-Z0-9_]+@[0-9a-f]{7,40}$"
)
MUTABLE_REF_RE = re.compile(r"@(?:main|master|HEAD)\b", flags=re.IGNORECASE)

# Assembled via concatenation so this guard module contains zero literal leak strings.
FORBIDDEN_FRAGMENTS: Tuple[str, ...] = (
    "/" + "home/" + "sololyset",
    "Gemini" + "-" + "Core",
    "00_" + "INTERKOGNITIV",
    "00_" + "KANONISK_KJERNE",
    "01_" + "HARDWARE_RTL/",
    "03_" + "ENGINES/",
    "04_" + "REALITY_FORGE",
    "05_" + "PATENTS/",
    "07_" + "BOKHYLLA",
    "09_" + "SYSTEM/",
    "CAR" + "BON/",
)

SAAS_PLASTIC_RE = re.compile(
    r"img\.shields\.io/(?:github/(?:stars|forks|watchers|issues)|twitter|discord)",
    flags=re.IGNORECASE,
)

FP_TYPE_NAME = "flo" + "at"
CPLX_TYPE_NAME = "com" + "plex"
NETWORK_SDK_NAMES = frozenset(
    {"requests", "httpx", "aiohttp", "openai", "anthropic", "boto3"}
)

CONSENSUS_START = "<!-- `lila-auto-consensus-start` -->"
CONSENSUS_END = "<!-- `lila-auto-consensus-end` -->"
ATLAS_START = "<!-- `lila-auto-atlas-start` -->"
ATLAS_END = "<!-- `lila-auto-atlas-end` -->"
OPEN_START = "<!-- `lila-auto-open-start` -->"
OPEN_END = "<!-- `lila-auto-open-end` -->"
SURFACE_PRIORITY: Tuple[str, ...] = ("L01", "GPT", "GEMINI", "CLI")


# ---------------------------------------------------------------------------
# 1. Exact-integer Clifford-torus L_2 geometry & 2-tick observability (L0)
# ---------------------------------------------------------------------------

def axis_bits_to_dz(b1: int, b0: int) -> Tuple[int, int]:
    """Map bit pair (b1, b0) in {0,1}^2 linearly to (d, z) on unit circle."""
    if b1 not in (0, 1) or b0 not in (0, 1):
        raise ValueError(f"Axis bits must be in {{0,1}}, got ({b1}, {b0})")
    d = b0 - b1
    z = b0 + b1 - 1
    if d * d + z * z != 1:
        raise ValueError(f"Circle invariant failed for ({d}, {z})")
    return (d, z)


def axis_dz_to_bits(d: int, z: int) -> Tuple[int, int]:
    """Division-free inverse of axis_bits_to_dz using 2*b0 = z+1+d, 2*b1 = z+1-d."""
    if d * d + z * z != 1:
        raise ValueError(f"Point ({d}, {z}) is not on discrete unit circle d^2+z^2=1")
    two_b0 = z + 1 + d
    two_b1 = z + 1 - d
    if two_b0 not in (0, 2) or two_b1 not in (0, 2):
        raise ValueError(f"Inverse parity mismatch for ({d}, {z})")
    return (two_b1 // 2, two_b0 // 2)


def position_to_circle_coords(pos: str) -> Tuple[int, int, int, int]:
    """Convert 'b1b0:b1b0' orientation word into (dx, zx, dy, zy) in L_2."""
    if not POSITION_RE.fullmatch(pos):
        raise ValueError(f"Invalid POSITION format {pos!r}; expected 'b1b0:b1b0'")
    x_part, y_part = pos.split(":")
    dx, zx = axis_bits_to_dz(int(x_part[0]), int(x_part[1]))
    dy, zy = axis_bits_to_dz(int(y_part[0]), int(y_part[1]))
    return (dx, zx, dy, zy)


def circle_coords_to_position(coords: Sequence[int]) -> str:
    """Convert (dx, zx, dy, zy) in L_2 back into 'b1b0:b1b0'."""
    if len(coords) != 4:
        raise ValueError(f"CIRCLE_COORDS must have length 4, got {len(coords)}")
    dx, zx, dy, zy = (int(v) for v in coords)
    bx1, bx0 = axis_dz_to_bits(dx, zx)
    by1, by0 = axis_dz_to_bits(dy, zy)
    return f"{bx1}{bx0}:{by1}{by0}"


def j2_step_bits(b1: int, b0: int) -> Tuple[int, int]:
    """2-bit Johnson step implementing J_2(d, z) = (-z, d) with J_2^2 = -I_2."""
    if b1 not in (0, 1) or b0 not in (0, 1):
        raise ValueError(f"Axis bits must be in {{0,1}}, got ({b1}, {b0})")
    return (b0, 1 - b1)


def j2_step_dz(d: int, z: int) -> Tuple[int, int]:
    """Quarter-turn rotation J_2(d, z) = (-z, d) on L_1."""
    if d * d + z * z != 1:
        raise ValueError(f"Point ({d}, {z}) is not on L_1")
    return (-z, d)


def reconstruct_from_two_ticks(
    y0: Tuple[int, int],
    y1: Tuple[int, int],
) -> Tuple[int, int, int, int]:
    """Unimodular 2-tick inverse: (dx, zx, dy, zy) = (y0_x, -y1_x, y0_y, -y1_y)."""
    coords = (y0[0], -y1[0], y0[1], -y1[1])
    circle_coords_to_position(coords)
    return coords


def all_l2_states() -> List[str]:
    """Return all 16 valid states of L_2 in canonical order."""
    bits = ("00", "01", "11", "10")
    return [f"{x}:{y}" for x in bits for y in bits]


def j2_signed_step_dz(d: int, z: int, eps: int) -> Tuple[int, int]:
    """Signed quarter-turn step J_2^eps(d, z) = (-eps*z, eps*d) on L_1."""
    if eps not in (-1, 1):
        raise ValueError(f"Direction eps must be -1 or 1, got {eps}")
    if d * d + z * z != 1:
        raise ValueError(f"Point ({d}, {z}) is not on L_1")
    return (-eps * z, eps * d)


def visible_orbit_signed(d0: int, z0: int, eps: int, ticks: int) -> Tuple[int, ...]:
    """Return visible d_k readings for k = 0 .. ticks - 1 under J_2^eps."""
    if ticks < 0:
        raise ValueError(f"ticks must be non-negative, got {ticks}")
    d, z = d0, z0
    if d * d + z * z != 1:
        raise ValueError(f"Point ({d}, {z}) is not on L_1")
    if eps not in (-1, 1):
        raise ValueError(f"Direction eps must be -1 or 1, got {eps}")
    out: List[int] = []
    for _ in range(ticks):
        out.append(d)
        d, z = j2_signed_step_dz(d, z, eps)
    return tuple(out)


D4_K4_OPS: Tuple[str, ...] = ("id", "sigma_z", "sigma_d", "neg_id")
D4_J2_COSET_OPS: Tuple[str, ...] = ("j2_pos", "j2_neg", "j2_sigma_z", "j2_sigma_d")


def apply_d4_operator(op_name: str, d: int, z: int) -> Tuple[int, int]:
    """Apply one of the 8 dihedral operators of D_4 on L_1."""
    if d * d + z * z != 1:
        raise ValueError(f"Point ({d}, {z}) is not on L_1")
    if op_name == "id":
        return (d, z)
    if op_name == "sigma_z":
        return (d, -z)
    if op_name == "sigma_d":
        return (-d, z)
    if op_name == "neg_id":
        return (-d, -z)
    if op_name == "j2_pos":
        return (-z, d)
    if op_name == "j2_neg":
        return (z, -d)
    if op_name == "j2_sigma_z":
        return (z, d)
    if op_name == "j2_sigma_d":
        return (-z, -d)
    raise ValueError(f"Unknown D_4 operator {op_name!r}")


def intervened_visible_trace(
    d0: int,
    z0: int,
    eps: int,
    op_name: str,
) -> Tuple[int, int, int, int]:
    """Return (y_0, y_1, y_after_op, y_2) when known G in D_4 acts after tick 1."""
    d1, z1 = j2_signed_step_dz(d0, z0, eps)
    dg, zg = apply_d4_operator(op_name, d1, z1)
    d2, _z2 = j2_signed_step_dz(dg, zg, eps)
    return (d0, d1, dg, d2)


def hamming_distance_pos(pos_a: str, pos_b: str) -> int:
    """Bit Hamming distance between two validated L_2 orientation words."""
    position_to_circle_coords(pos_a)
    position_to_circle_coords(pos_b)
    return sum(1 for idx in (0, 1, 3, 4) if pos_a[idx] != pos_b[idx])


def circle_sq_distance(coords_a: Sequence[int], coords_b: Sequence[int]) -> int:
    """Squared Euclidean distance in Z^4 between two L_2 circle vectors."""
    if len(coords_a) != 4 or len(coords_b) != 4:
        raise ValueError("CIRCLE_COORDS must have length 4")
    return sum((int(a) - int(b)) * (int(a) - int(b)) for a, b in zip(coords_a, coords_b))


def visible_projection(pos: str) -> Tuple[int, int]:
    """Project 'b1b0:b1b0' onto visible quotient coordinates (dx, dy)."""
    dx, _zx, dy, _zy = position_to_circle_coords(pos)
    return (dx, dy)


def quotient_l1_distance(u_a: Sequence[int], u_b: Sequence[int]) -> int:
    """Exact integer L_1 distance between visible quotient coordinates."""
    if len(u_a) != len(u_b):
        raise ValueError("Quotient vectors must have matching length")
    return sum(abs(int(a) - int(b)) for a, b in zip(u_a, u_b))


def relational_step_metrics(prev_pos: str, curr_pos: str) -> Tuple[int, int, int]:
    """Return (delta_tau, visible_step, hidden_defect) between consecutive states."""
    delta_tau = hamming_distance_pos(prev_pos, curr_pos)
    visible_step = quotient_l1_distance(
        visible_projection(prev_pos),
        visible_projection(curr_pos),
    )
    return (delta_tau, visible_step, delta_tau - visible_step)


def backward_curvature_l2(
    pos_km2: str,
    pos_km1: str,
    pos_k: str,
) -> Tuple[int, int, int, int]:
    """Causal backward second difference Phi(k) - 2*Phi(k-1) + Phi(k-2) on L_2."""
    c_km2 = position_to_circle_coords(pos_km2)
    c_km1 = position_to_circle_coords(pos_km1)
    c_k = position_to_circle_coords(pos_k)
    return (
        c_k[0] - 2 * c_km1[0] + c_km2[0],
        c_k[1] - 2 * c_km1[1] + c_km2[1],
        c_k[2] - 2 * c_km1[2] + c_km2[2],
        c_k[3] - 2 * c_km1[3] + c_km2[3],
    )


# ---------------------------------------------------------------------------
# 2. Canonical subset-YAML parser & formatter (zero external dependencies)
# ---------------------------------------------------------------------------

def _unquote_scalar(raw: str) -> str:
    if len(raw) >= 2 and raw[0] == '"' and raw[-1] == '"':
        return raw[1:-1]
    return raw


def parse_card_yaml(text: str, label: str = "<card>") -> Dict[str, Any]:
    """Parse canonical Lila card YAML strictly, preserving exact key order."""
    lines = text.splitlines()
    if not lines:
        raise ValueError(f"{label}: empty card file")

    data: Dict[str, Any] = {}
    keys_seen: List[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if "\t" in line:
            raise ValueError(f"{label}:{i + 1}: tab character forbidden")
        if line != line.rstrip(" "):
            raise ValueError(f"{label}:{i + 1}: trailing whitespace forbidden")
        if not line.strip():
            i += 1
            continue
        if line.startswith(" "):
            raise ValueError(f"{label}:{i + 1}: unexpected indentation")
        if ":" not in line:
            raise ValueError(f"{label}:{i + 1}: expected 'KEY: value'")

        key, rest = line.split(":", 1)
        key = key.strip()
        rest = rest.strip()
        if key in data:
            raise ValueError(f"{label}:{i + 1}: duplicate key {key!r}")
        keys_seen.append(key)
        i += 1

        if rest == ">":
            folded_lines: List[str] = []
            while i < len(lines) and (lines[i].startswith("  ") or not lines[i].strip()):
                sub = lines[i]
                if "\t" in sub:
                    raise ValueError(f"{label}:{i + 1}: tab character forbidden")
                if sub != sub.rstrip(" "):
                    raise ValueError(f"{label}:{i + 1}: trailing whitespace forbidden")
                if not sub.strip():
                    raise ValueError(f"{label}:{i + 1}: blank line inside folded block")
                folded_lines.append(sub[2:])
                i += 1
            if not folded_lines:
                raise ValueError(f"{label}:{i}: empty folded block for {key!r}")
            data[key] = " ".join(folded_lines)
        elif rest == "":
            items: List[str] = []
            while i < len(lines) and lines[i].startswith("  - "):
                sub = lines[i]
                if "\t" in sub:
                    raise ValueError(f"{label}:{i + 1}: tab character forbidden")
                if sub != sub.rstrip(" "):
                    raise ValueError(f"{label}:{i + 1}: trailing whitespace forbidden")
                items.append(_unquote_scalar(sub[4:].strip()))
                i += 1
            if not items:
                raise ValueError(f"{label}:{i}: empty list for {key!r}")
            data[key] = items
        elif rest.startswith("[") and rest.endswith("]"):
            inner = rest[1:-1].strip()
            parts = [p.strip() for p in inner.split(",") if p.strip()]
            int_vals: List[int] = []
            for p in parts:
                if not re.fullmatch(r"-?[0-9]+", p):
                    raise ValueError(f"{label}:{i}: non-integer list entry {p!r} for {key!r}")
                int_vals.append(int(p))
            data[key] = int_vals
        else:
            if key == "EPOCH_SEQ":
                if not re.fullmatch(r"[0-9]+", rest):
                    raise ValueError(f"{label}:{i}: EPOCH_SEQ must be a positive integer")
                data[key] = int(rest)
            else:
                data[key] = _unquote_scalar(rest)

    if tuple(keys_seen) != REQUIRED_KEYS:
        raise ValueError(
            f"{label}: key order mismatch; expected {REQUIRED_KEYS}, got {tuple(keys_seen)}"
        )
    return data


def _format_folded(key: str, text: str) -> List[str]:
    clean = " ".join(text.split())
    wrapped = textwrap.wrap(clean, width=76, break_long_words=False, break_on_hyphens=False)
    if not wrapped:
        raise ValueError(f"Empty folded field {key}")
    out = [f"{key}: >"]
    out.extend(f"  {line}" for line in wrapped)
    return out


def format_card_yaml(card: Dict[str, Any]) -> str:
    """Serialize a Lila card in canonical YAML format with exact key order."""
    lines: List[str] = []
    for key in REQUIRED_KEYS:
        val = card[key]
        if key == "EPOCH_SEQ":
            lines.append(f"{key}: {int(val)}")
        elif key == "POSITION":
            lines.append(f'{key}: "{val}"')
        elif key == "CIRCLE_COORDS":
            dx, zx, dy, zy = (int(v) for v in val)
            lines.append(f"{key}: [ {dx}, {zx}, {dy}, {zy} ]")
        elif key in ("TARGET", "ANCHOR"):
            if isinstance(val, list):
                lines.append(f"{key}:")
                for item in val:
                    lines.append(f"  - {item}")
            else:
                lines.append(f"{key}: {val}")
        elif key in ("CLAIM", "EVIDENCE", "OPEN"):
            if key == "OPEN" and val == "NONE":
                lines.append("OPEN: NONE")
            else:
                lines.extend(_format_folded(key, str(val)))
        else:
            lines.append(f"{key}: {val}")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# 3. Anchor validation, strip verification & auto-table rendering
# ---------------------------------------------------------------------------

def validate_anchor(anchor: str, label: str) -> List[str]:
    errors: List[str] = []
    if MUTABLE_REF_RE.search(anchor):
        errors.append(f"ANCHOR_MUTABLE:{label}: mutable ref forbidden in {anchor!r}")
        return errors
    if (
        DOI_ANCHOR_RE.fullmatch(anchor)
        or GIT_ANCHOR_RE.fullmatch(anchor)
        or MONOLITH_ANCHOR_RE.fullmatch(anchor)
    ):
        return errors
    errors.append(f"ANCHOR_INVALID:{label}: disallowed or malformed anchor {anchor!r}")
    return errors


def _load_strip_files(repo_root: Path) -> List[Path]:
    strip_dir = repo_root / "strip"
    if not strip_dir.is_dir():
        return []
    return sorted(p for p in strip_dir.iterdir() if p.is_file() and p.suffix == ".yaml")


def _origin_surfaces(origin: str) -> set[str]:
    return {part for part in origin.split("_") if part}


def _order_surfaces(surfaces: set[str]) -> List[str]:
    ordered = [s for s in SURFACE_PRIORITY if s in surfaces]
    extras = sorted(s for s in surfaces if s not in SURFACE_PRIORITY)
    return ordered + extras


def _verify_strip(repo_root: Path) -> Tuple[List[Tuple[Path, Dict[str, Any]]], List[str]]:
    errors: List[str] = []
    files = _load_strip_files(repo_root)
    if not files:
        return [], ["STRIP_EMPTY: strip/ contains zero .yaml cards"]

    parsed: List[Tuple[Path, Dict[str, Any]]] = []
    seen_ids: Dict[str, int] = {}
    seen_origins: Dict[str, set[str]] = {}
    prev_id = ""
    prev_hash = ""

    for idx, path in enumerate(files, start=1):
        fname = path.name
        m = FILENAME_RE.fullmatch(fname)
        if not m:
            errors.append(f"CARD_FILENAME:{fname}: expected NNNN_CARD-NNNN.yaml")
            continue
        file_seq = int(m.group(1))
        file_cid = m.group(2)

        raw_bytes = path.read_bytes()
        try:
            card = parse_card_yaml(raw_bytes.decode("utf-8"), label=f"strip/{fname}")
        except ValueError as exc:
            errors.append(f"CARD_PARSE:{exc}")
            continue

        cid = str(card["CARD_ID"])
        seq = int(card["EPOCH_SEQ"])

        if not CARD_ID_RE.fullmatch(cid):
            errors.append(f"CARD_ID:{fname}: invalid CARD_ID {cid!r}")
        if cid != file_cid:
            errors.append(f"CARD_ID_MISMATCH:{fname}: filename has {file_cid}, body has {cid}")
        if seq != idx or file_seq != idx:
            errors.append(f"EPOCH_SEQ:{fname}: expected {idx}, got file={file_seq} body={seq}")
        if cid in seen_ids:
            errors.append(f"CARD_DUPLICATE:{fname}: duplicate CARD_ID {cid!r}")

        if idx == 1:
            if card["PREVIOUS"] != "GENESIS":
                errors.append(f"PREVIOUS:{fname}: first card must have PREVIOUS: GENESIS")
            if card["PREV_HASH"] != GENESIS_HASH:
                errors.append(f"PREV_HASH:{fname}: first card must use GENESIS hash")
        else:
            if card["PREVIOUS"] != prev_id:
                errors.append(
                    f"PREVIOUS:{fname}: expected {prev_id!r}, got {card['PREVIOUS']!r}"
                )
            if card["PREV_HASH"] != prev_hash:
                errors.append(
                    f"PREV_HASH:{fname}: expected {prev_hash}, got {card['PREV_HASH']}"
                )

        target = card["TARGET"]
        if idx == 1:
            if target != "GENESIS":
                errors.append(f"TARGET:{fname}: first card must have TARGET: GENESIS")
        else:
            if not isinstance(target, list) or not target:
                errors.append(f"TARGET:{fname}: cards after genesis require a non-empty TARGET list")
            else:
                if len(set(target)) != len(target):
                    errors.append(f"TARGET_DUP:{fname}: duplicate TARGET entry")
                for tgt in target:
                    if tgt not in seen_ids:
                        errors.append(
                            f"TARGET_DAG:{fname}: target {tgt!r} missing or not strictly earlier than {seq}"
                        )
                    elif seen_ids[tgt] >= seq:
                        errors.append(
                            f"TARGET_DAG:{fname}: target {tgt!r} violates reverse topological order"
                        )

        pos = str(card["POSITION"])
        coords = card["CIRCLE_COORDS"]
        try:
            expected_coords = list(position_to_circle_coords(pos))
        except ValueError as exc:
            errors.append(f"POSITION:{fname}: {exc}")
        else:
            if not isinstance(coords, list) or coords != expected_coords:
                errors.append(
                    f"CIRCLE_COORDS:{fname}: expected {expected_coords} for POSITION {pos!r}, got {coords}"
                )

        if card["SCOPE"] not in VALID_SCOPES:
            errors.append(f"SCOPE:{fname}: invalid SCOPE {card['SCOPE']!r}")
        if card["RELATION"] not in VALID_RELATIONS:
            errors.append(f"RELATION:{fname}: invalid RELATION {card['RELATION']!r}")
        if idx == 1 and card["RELATION"] != "GENESIS":
            errors.append(f"RELATION:{fname}: first card must have RELATION: GENESIS")
        if idx > 1 and card["RELATION"] == "GENESIS":
            errors.append(f"RELATION:{fname}: only first card may have RELATION: GENESIS")

        if card["RELATION"] == "VERIFIES" and isinstance(target, list) and target:
            own_surfaces = _origin_surfaces(str(card["ORIGIN"]))
            target_surfaces: set[str] = set()
            for tgt in target:
                if tgt in seen_origins:
                    target_surfaces.update(seen_origins[tgt])
            if not (target_surfaces - own_surfaces):
                errors.append(
                    f"SELF_VERIFY_FORBIDDEN:{fname}: VERIFIES requires at least one distinct target origin surface"
                )

        anchor = card["ANCHOR"]
        if anchor != "NONE":
            if not isinstance(anchor, list) or not anchor:
                errors.append(f"ANCHOR:{fname}: must be NONE or non-empty list")
            else:
                for item in anchor:
                    errors.extend(validate_anchor(str(item), fname))

        seen_ids[cid] = seq
        seen_origins[cid] = _origin_surfaces(str(card["ORIGIN"]))
        prev_id = cid
        prev_hash = hashlib.sha256(raw_bytes).hexdigest()
        parsed.append((path, card))

    return parsed, errors


def _escape_md_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("`", "'")


def select_consensus_thread(
    parsed: Sequence[Tuple[Path, Dict[str, Any]]],
) -> List[Tuple[Dict[str, Any], List[str]]]:
    """Select the earned red thread of consensus across stateless sessions.

    A card enters the thread iff:
      - ORIGIN == 'L01' (explicit Level 01 anchor),
      - directly targeted by an L01 card with RELATION in {'EXTENDS', 'VERIFIES'}, or
      - cross-surface RELATION == 'VERIFIES' (distinct target origin already verified).
    """
    card_by_id: Dict[str, Dict[str, Any]] = {
        str(card["CARD_ID"]): card for _path, card in parsed
    }
    l01_ratified_ids: set[str] = set()
    for _path, card in parsed:
        if card["ORIGIN"] == "L01" and card["RELATION"] in ("EXTENDS", "VERIFIES"):
            tgt = card["TARGET"]
            if isinstance(tgt, list):
                for tid in tgt:
                    if tid in card_by_id:
                        l01_ratified_ids.add(str(tid))

    ratifiers_by_id: Dict[str, set[str]] = {cid: set() for cid in card_by_id}
    for _path, later in parsed:
        if later["RELATION"] == "VERIFIES" or later["ORIGIN"] == "L01":
            tgt = later["TARGET"]
            if isinstance(tgt, list):
                later_surfaces = _origin_surfaces(str(later["ORIGIN"]))
                for tid in tgt:
                    if tid in ratifiers_by_id:
                        ratifiers_by_id[tid].update(later_surfaces)

    thread: List[Tuple[Dict[str, Any], List[str]]] = []
    for _path, card in parsed:
        cid = str(card["CARD_ID"])
        origin = str(card["ORIGIN"])
        relation = str(card["RELATION"])
        qualifies = (
            origin == "L01"
            or cid in l01_ratified_ids
            or relation == "VERIFIES"
        )
        if not qualifies:
            continue

        coalition = set(_origin_surfaces(origin))
        if relation == "VERIFIES" or origin == "L01":
            tgt = card["TARGET"]
            if isinstance(tgt, list):
                for tid in tgt:
                    if tid in card_by_id:
                        coalition.update(_origin_surfaces(str(card_by_id[tid]["ORIGIN"])))
        coalition.update(ratifiers_by_id[cid])
        thread.append((card, _order_surfaces(coalition)))
    return thread


def render_consensus_block(parsed: Sequence[Tuple[Path, Dict[str, Any]]]) -> str:
    lines = [
        CONSENSUS_START,
        "| `Ledd` | `Kort` | `Flater` | `Nivå` | `Omforent rød tråd` |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for step, (card, coalition) in enumerate(select_consensus_thread(parsed), start=1):
        idx_s = f"`{step:02d}`"
        cid = f"`{card['CARD_ID']}`"
        flater = f"`{'+'.join(coalition)}`"
        scope = f"`{card['SCOPE']}`"
        claim_text = _escape_md_cell(" ".join(str(card["CLAIM"]).split()))
        lines.append(f"| {idx_s} | {cid} | {flater} | {scope} | `{claim_text}` |")
    lines.append(CONSENSUS_END)
    return "\n".join(lines)


def render_atlas_block(parsed: Sequence[Tuple[Path, Dict[str, Any]]]) -> str:
    lines = [
        ATLAS_START,
        "| `Takt` | `Kort` | `Opphav` | `Oval` | `Sirkel` | `Nivå` | `Forhold` | `Mål` |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for _path, card in parsed:
        seq = f"`{int(card['EPOCH_SEQ']):04d}`"
        cid = f"`{card['CARD_ID']}`"
        origin = f"`{card['ORIGIN']}`"
        pos = f"`{card['POSITION']}`"
        dx, zx, dy, zy = (int(v) for v in card["CIRCLE_COORDS"])
        circle = f"`({dx},{zx},{dy},{zy})`"
        scope = f"`{card['SCOPE']}`"
        rel = f"`{card['RELATION']}`"
        tgt_val = card["TARGET"]
        tgt = f"`{tgt_val}`" if isinstance(tgt_val, str) else ", ".join(f"`{t}`" for t in tgt_val)
        lines.append(f"| {seq} | {cid} | {origin} | {pos} | {circle} | {scope} | {rel} | {tgt} |")
    lines.append(ATLAS_END)
    return "\n".join(lines)


def render_open_block(parsed: Sequence[Tuple[Path, Dict[str, Any]]]) -> str:
    lines = [
        OPEN_START,
        "| `Takt` | `Kort` | `Nivå` | `Åpent punkt på strimmelen` |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for _path, card in parsed:
        open_text = str(card["OPEN"]).strip()
        if open_text == "NONE":
            continue
        seq = f"`{int(card['EPOCH_SEQ']):04d}`"
        cid = f"`{card['CARD_ID']}`"
        scope = f"`{card['SCOPE']}`"
        escaped = _escape_md_cell(" ".join(open_text.split()))
        lines.append(f"| {seq} | {cid} | {scope} | `{escaped}` |")
    lines.append(OPEN_END)
    return "\n".join(lines)


def _replace_marker_block(text: str, start: str, end: str, replacement: str) -> str:
    if start not in text or end not in text:
        raise ValueError(f"Missing markers {start} / {end}")
    s_idx = text.index(start)
    e_idx = text.index(end)
    if e_idx < s_idx:
        raise ValueError(f"Reversed markers {start} / {end}")
    return text[:s_idx] + replacement + text[e_idx + len(end) :]


def _extract_marker_block(text: str, start: str, end: str) -> str | None:
    if start not in text or end not in text:
        return None
    s_idx = text.index(start)
    e_idx = text.index(end)
    if e_idx < s_idx:
        return None
    return text[s_idx : e_idx + len(end)]


# ---------------------------------------------------------------------------
# 4. Repository hygiene, AST zero-fp check & SHA-256 tree manifest
# ---------------------------------------------------------------------------

def iter_repo_files(repo_root: Path) -> List[Path]:
    out: List[Path] = []
    for p in sorted(repo_root.rglob("*")):
        if not p.is_file():
            continue
        rel_parts = p.relative_to(repo_root).parts
        if any(part in {".git", "build", "__pycache__", ".pytest_cache"} for part in rel_parts):
            continue
        if p.suffix in {".o", ".vvp", ".pyc"}:
            continue
        out.append(p)
    return out


def check_hygiene(repo_root: Path) -> List[str]:
    errors: List[str] = []
    files = iter_repo_files(repo_root)
    inline_math_span = re.compile(r"(?<!\$)\$(?!\$)([^$\n]+?)\$(?!\$)")
    collision_chars = set("-0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")

    for p in files:
        rel = p.relative_to(repo_root).as_posix()
        text = p.read_text(encoding="utf-8", errors="ignore")

        if rel != SELF_REL:
            for frag in FORBIDDEN_FRAGMENTS:
                if frag in text:
                    errors.append(f"LEAK:{rel}: contains forbidden fragment {frag!r}")
            if SAAS_PLASTIC_RE.search(text):
                errors.append(f"SAAS_BADGE:{rel}: forbidden badge pattern")

        if p.suffix == ".py":
            tree = ast.parse(text, filename=rel)
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and type(node.value).__name__ in (
                    FP_TYPE_NAME,
                    CPLX_TYPE_NAME,
                ):
                    errors.append(f"AST_NON_INT:{rel}:{getattr(node, 'lineno', 0)}")
                if isinstance(node, ast.Name) and node.id in (FP_TYPE_NAME, CPLX_TYPE_NAME):
                    errors.append(f"AST_NON_INT_NAME:{rel}:{getattr(node, 'lineno', 0)}")
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split(".", 1)[0]
                        if top in NETWORK_SDK_NAMES:
                            errors.append(f"NETWORK_SDK:{rel}:{node.lineno}: {alias.name}")
                if isinstance(node, ast.ImportFrom) and node.module:
                    top = node.module.split(".", 1)[0]
                    if top in NETWORK_SDK_NAMES or node.module == "urllib.request":
                        errors.append(f"NETWORK_SDK:{rel}:{node.lineno}: {node.module}")

        if p.suffix == ".md":
            lines = text.splitlines()
            in_code = False
            in_plate = False
            plate_width: int | None = None
            for lineno, line in enumerate(lines, start=1):
                stripped = line.strip()
                if stripped.startswith("```"):
                    if not in_code:
                        in_code = True
                        in_plate = stripped == "```text"
                        plate_width = None
                    else:
                        in_code = False
                        in_plate = False
                        plate_width = None
                    continue
                if in_plate:
                    if "\t" in line:
                        errors.append(f"PLATE_TAB:{rel}:{lineno}")
                    if line != line.rstrip(" "):
                        errors.append(f"PLATE_TRAILING_SPACE:{rel}:{lineno}")
                    if (line.startswith("+") and line.endswith("+")) or (
                        line.startswith("|") and line.endswith("|")
                    ):
                        if plate_width is None:
                            plate_width = len(line)
                        elif len(line) != plate_width:
                            errors.append(
                                f"PLATE_RAGGED:{rel}:{lineno}: len={len(line)} != {plate_width}"
                            )
                elif not in_code:
                    scrubbed = re.sub(r"`[^`]*`", "", line)
                    scrubbed = re.sub(r"\$\$[^$]+\$\$", " ", scrubbed)
                    for m in inline_math_span.finditer(scrubbed):
                        end_pos = m.end()
                        if end_pos < len(scrubbed) and scrubbed[end_pos] in collision_chars:
                            errors.append(f"MATHJAX_COLLISION:{rel}:{lineno}")

    return errors


def build_manifest(repo_root: Path) -> Dict[str, Any]:
    entries: Dict[str, str] = {}
    for p in iter_repo_files(repo_root):
        rel_str = p.relative_to(repo_root).as_posix()
        if rel_str == MANIFEST_NAME:
            continue
        entries[rel_str] = hashlib.sha256(p.read_bytes()).hexdigest()
    h = hashlib.sha256()
    h.update(MANIFEST_DOMAIN)
    for rel_path in sorted(entries):
        h.update(f"{entries[rel_path]}  {rel_path}\n".encode("utf-8"))
    return {
        "schema": "LILA_MANIFEST_V1",
        "claim_boundary": "L1_ORIENTATION_AND_STRIP_VERIFICATION_ONLY",
        "physical_authority": "NONE",
        "file_count": len(entries),
        "tree_sha256": h.hexdigest(),
        "files": entries,
    }


def seal_repo(repo_root: Path) -> Tuple[int, str]:
    """Re-seal card CIRCLE_COORDS/EPOCH_SEQ/PREVIOUS/PREV_HASH, auto-tables, and manifest."""
    files = _load_strip_files(repo_root)
    if not files:
        return 1, "[SEAL_KILL] strip/ contains zero .yaml cards"

    parsed: List[Tuple[Path, Dict[str, Any]]] = []
    prev_id = "GENESIS"
    prev_hash = GENESIS_HASH

    for idx, path in enumerate(files, start=1):
        card = parse_card_yaml(path.read_text(encoding="utf-8"), label=f"strip/{path.name}")
        card["EPOCH_SEQ"] = idx
        card["PREVIOUS"] = prev_id
        card["PREV_HASH"] = prev_hash
        card["CIRCLE_COORDS"] = list(position_to_circle_coords(str(card["POSITION"])))
        formatted = format_card_yaml(card)
        path.write_text(formatted, encoding="utf-8")
        raw_bytes = path.read_bytes()
        prev_id = str(card["CARD_ID"])
        prev_hash = hashlib.sha256(raw_bytes).hexdigest()
        parsed.append((path, card))

    atlas_path = repo_root / "ATLAS.md"
    open_path = repo_root / "OPEN.md"
    atlas_text = atlas_path.read_text(encoding="utf-8")
    open_text = open_path.read_text(encoding="utf-8")
    atlas_text = _replace_marker_block(
        atlas_text, CONSENSUS_START, CONSENSUS_END, render_consensus_block(parsed)
    )
    atlas_text = _replace_marker_block(
        atlas_text, ATLAS_START, ATLAS_END, render_atlas_block(parsed)
    )
    atlas_path.write_text(atlas_text, encoding="utf-8")
    open_path.write_text(
        _replace_marker_block(open_text, OPEN_START, OPEN_END, render_open_block(parsed)),
        encoding="utf-8",
    )

    # Verify strip & hygiene before sealing the tree manifest.
    errors = verify_repo(repo_root, check_manifest=False)
    if errors:
        return 1, "\n".join(f"[SEAL_KILL] {e}" for e in errors)

    manifest = build_manifest(repo_root)
    (repo_root / MANIFEST_NAME).write_text(
        json.dumps(manifest, indent=2, sort_keys=False) + "\n",
        encoding="utf-8",
    )
    return (
        0,
        f"[SEAL_OPEN] {len(parsed)} cards sealed, {manifest['file_count']} files -> "
        f"tree_sha256={manifest['tree_sha256']}",
    )


def verify_repo(repo_root: Path, check_manifest: bool = True) -> List[str]:
    parsed, errors = _verify_strip(repo_root)
    if not errors:
        atlas_path = repo_root / "ATLAS.md"
        open_path = repo_root / "OPEN.md"
        if not atlas_path.is_file():
            errors.append("MISSING_FILE:ATLAS.md")
        else:
            atlas_content = atlas_path.read_text(encoding="utf-8")
            actual_consensus = _extract_marker_block(
                atlas_content, CONSENSUS_START, CONSENSUS_END
            )
            if actual_consensus != render_consensus_block(parsed):
                errors.append("SYNC_DRIFT:ATLAS.md consensus block out of sync with strip/")
            actual_atlas = _extract_marker_block(
                atlas_content, ATLAS_START, ATLAS_END
            )
            if actual_atlas != render_atlas_block(parsed):
                errors.append("SYNC_DRIFT:ATLAS.md auto-table out of sync with strip/")

        if not open_path.is_file():
            errors.append("MISSING_FILE:OPEN.md")
        else:
            actual_open = _extract_marker_block(
                open_path.read_text(encoding="utf-8"), OPEN_START, OPEN_END
            )
            if actual_open != render_open_block(parsed):
                errors.append("SYNC_DRIFT:OPEN.md auto-table out of sync with strip/")

    errors.extend(check_hygiene(repo_root))

    if check_manifest:
        manifest_path = repo_root / MANIFEST_NAME
        if not manifest_path.is_file():
            errors.append(f"MISSING_MANIFEST:{MANIFEST_NAME}")
        else:
            recorded = json.loads(manifest_path.read_text(encoding="utf-8"))
            live = build_manifest(repo_root)
            if recorded != live:
                rec_files = recorded.get("files", {})
                live_files = live["files"]
                for k in sorted(set(rec_files) | set(live_files)):
                    if rec_files.get(k) != live_files.get(k):
                        errors.append(
                            f"MANIFEST_DRIFT:{k}: recorded={rec_files.get(k)} != live={live_files.get(k)}"
                        )
                if recorded.get("tree_sha256") != live.get("tree_sha256"):
                    errors.append("MANIFEST_TREE_DRIFT: tree_sha256 mismatch")

    return errors


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify or seal the Lila orientation repository.")
    parser.add_argument("--root", default=str(DEFAULT_REPO_ROOT), help="Repository root path.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--verify", action="store_true", help="Run all fail-closed verification checks.")
    group.add_argument("--seal", action="store_true", help="Seal strip hashes, auto-tables, and manifest.")
    args = parser.parse_args(argv)

    repo_root = Path(args.root).resolve()
    if args.seal:
        code, msg = seal_repo(repo_root)
        stream = sys.stdout if code == 0 else sys.stderr
        print(msg, file=stream)
        return code

    errors = verify_repo(repo_root, check_manifest=True)
    if errors:
        for err in errors:
            print(f"[LILA_KILL] {err}", file=sys.stderr)
        return 1

    manifest = build_manifest(repo_root)
    cards = _load_strip_files(repo_root)
    print(
        f"[LILA_OPEN] {len(cards)} cards & {manifest['file_count']} files verified "
        f"(0 leaks, 0 non-int AST, tree_sha256={manifest['tree_sha256'][:16]}...)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
