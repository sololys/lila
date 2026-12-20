#!/usr/bin/env python3
"""
Unit & fault-injection tests for Lila orientation room and strip verifier.

Pure Python 3.10+ stdlib, exact integer arithmetic (zero non-int AST nodes).
"""

from __future__ import annotations

from fractions import Fraction
import hashlib
from itertools import combinations, permutations, product
from math import factorial, gcd
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import verify_lila as vl  # noqa: E402


class TestCliffordTorusAndObservability(unittest.TestCase):
    def test_all_16_l2_states_round_trip(self) -> None:
        states = vl.all_l2_states()
        self.assertEqual(len(states), 16)
        seen_coords = set()
        for pos in states:
            coords = vl.position_to_circle_coords(pos)
            dx, zx, dy, zy = coords
            self.assertEqual(dx * dx + zx * zx, 1)
            self.assertEqual(dy * dy + zy * zy, 1)
            self.assertEqual(vl.circle_coords_to_position(coords), pos)
            seen_coords.add(coords)
        self.assertEqual(len(seen_coords), 16)

    def test_sphere_sum_2_partitions_into_16_legal_and_8_crosstalk(self) -> None:
        rng = (-2, -1, 0, 1, 2)
        legal = 0
        rejected = 0
        for dx in rng:
            for zx in rng:
                for dy in rng:
                    for zy in rng:
                        if dx * dx + zx * zx + dy * dy + zy * zy != 2:
                            continue
                        try:
                            vl.circle_coords_to_position((dx, zx, dy, zy))
                            legal += 1
                        except ValueError:
                            rejected += 1
        self.assertEqual(legal, 16)
        self.assertEqual(rejected, 8)

    def test_quotient_16_to_9_fiber_multiplicities(self) -> None:
        fibers: dict[tuple[int, int], list[str]] = {}
        for pos in vl.all_l2_states():
            dx, _zx, dy, _zy = vl.position_to_circle_coords(pos)
            fibers.setdefault((dx, dy), []).append(pos)
        self.assertEqual(len(fibers), 9)
        sizes = sorted(len(v) for v in fibers.values())
        self.assertEqual(sizes, [1, 1, 1, 1, 2, 2, 2, 2, 4])
        self.assertEqual(
            sorted(fibers[(0, 0)]),
            ["00:00", "00:11", "11:00", "11:11"],
        )

    def test_johnson_step_matches_j2_and_k4_normalizer(self) -> None:
        for b1 in (0, 1):
            for b0 in (0, 1):
                d, z = vl.axis_bits_to_dz(b1, b0)
                nb1, nb0 = vl.j2_step_bits(b1, b0)
                self.assertEqual(vl.axis_bits_to_dz(nb1, nb0), vl.j2_step_dz(d, z))
                # J_2^2 = -I_2
                b1_2, b0_2 = vl.j2_step_bits(nb1, nb0)
                self.assertEqual(vl.axis_bits_to_dz(b1_2, b0_2), (-d, -z))
                # J_2 * sigma_z * J_2^-1 == sigma_d
                inv_d, inv_z = z, -d
                conj_d, conj_z = vl.j2_step_dz(inv_d, -inv_z)
                self.assertEqual((conj_d, conj_z), (-d, z))

    def test_two_tick_observability_recovers_all_16_states(self) -> None:
        for pos in vl.all_l2_states():
            dx, zx, dy, zy = vl.position_to_circle_coords(pos)
            ndx, _nzx = vl.j2_step_dz(dx, zx)
            ndy, _nzy = vl.j2_step_dz(dy, zy)
            recovered = vl.reconstruct_from_two_ticks((dx, dy), (ndx, ndy))
            self.assertEqual(recovered, (dx, zx, dy, zy))
            self.assertEqual(vl.circle_coords_to_position(recovered), pos)

    def test_unknown_spin_gauge_invariance_and_quotient(self) -> None:
        l1_points = [vl.axis_bits_to_dz(b1, b0) for b1 in (0, 1) for b0 in (0, 1)]
        orbits: dict[tuple[int, ...], list[tuple[int, int, int]]] = {}
        invariants: dict[tuple[int, int], tuple[int, ...]] = {}
        for d0, z0 in l1_points:
            for eps in (-1, 1):
                orb = vl.visible_orbit_signed(d0, z0, eps, 8)
                self.assertEqual(orb, vl.visible_orbit_signed(d0, -z0, -eps, 8))
                orbits.setdefault(orb, []).append((d0, z0, eps))
                inv = (orb[0], -orb[1])
                self.assertEqual(inv, (d0, eps * z0))
                if inv in invariants:
                    self.assertEqual(invariants[inv], orb)
                else:
                    invariants[inv] = orb
        self.assertEqual(len(orbits), 4)
        self.assertTrue(all(len(members) == 2 for members in orbits.values()))

        # Independent axis signs on L_2: 64 pairs collapse to 16 distinct orbit pairs.
        indep_orbits: set[tuple[tuple[int, ...], tuple[int, ...]]] = set()
        for pos in vl.all_l2_states():
            dx, zx, dy, zy = vl.position_to_circle_coords(pos)
            for eps_x in (-1, 1):
                for eps_y in (-1, 1):
                    indep_orbits.add(
                        (
                            vl.visible_orbit_signed(dx, zx, eps_x, 8),
                            vl.visible_orbit_signed(dy, zy, eps_y, 8),
                        )
                    )
        self.assertEqual(len(indep_orbits), 16)

        # Shared global unknown clock sign: 32 pairs leave size 2 if (zx, zy) != (0, 0), else 1.
        global_fibers: dict[
            tuple[tuple[int, ...], tuple[int, ...]], set[tuple[int, int, int, int]]
        ] = {}
        for pos in vl.all_l2_states():
            coords = vl.position_to_circle_coords(pos)
            dx, zx, dy, zy = coords
            for eps in (-1, 1):
                key = (
                    vl.visible_orbit_signed(dx, zx, eps, 8),
                    vl.visible_orbit_signed(dy, zy, eps, 8),
                )
                global_fibers.setdefault(key, set()).add(coords)
        size_two = 0
        size_one = 0
        for states in global_fibers.values():
            sample = next(iter(states))
            if sample[1] == 0 and sample[3] == 0:
                self.assertEqual(len(states), 1)
                size_one += 1
            else:
                self.assertEqual(len(states), 2)
                self.assertIn((sample[0], -sample[1], sample[2], -sample[3]), states)
                size_two += 1
        self.assertEqual(size_one, 4)
        self.assertEqual(size_two, 12)

    def test_centralizer_barrier_k4_vs_j2k4_coset(self) -> None:
        l1_points = [vl.axis_bits_to_dz(b1, b0) for b1 in (0, 1) for b0 in (0, 1)]
        for d, z in l1_points:
            for op in vl.D4_K4_OPS:
                gd, gz = vl.apply_d4_operator(op, d, z)
                cd, cz = vl.apply_d4_operator("sigma_z", *vl.apply_d4_operator(op, d, -z))
                self.assertEqual((cd, cz), (gd, gz))
            for op in vl.D4_J2_COSET_OPS:
                gd, gz = vl.apply_d4_operator(op, d, z)
                cd, cz = vl.apply_d4_operator("sigma_z", *vl.apply_d4_operator(op, d, -z))
                self.assertEqual((cd, cz), (-gd, -gz))
                self.assertNotEqual((cd, cz), (gd, gz))

        # Centralizer barrier: every G in K_4 preserves degeneracy.
        for op in vl.D4_K4_OPS:
            for d0, z0 in l1_points:
                self.assertEqual(
                    vl.intervened_visible_trace(d0, z0, 1, op),
                    vl.intervened_visible_trace(d0, -z0, -1, op),
                )

        # Coset resolution: every G in J_2 * K_4 separates all 8 pairs.
        for op in vl.D4_J2_COSET_OPS:
            traces = {
                vl.intervened_visible_trace(d0, z0, eps, op)
                for d0, z0 in l1_points
                for eps in (-1, 1)
            }
            self.assertEqual(len(traces), 8)

        # Explicit check for G = J_2^(+1): 00 forward -> y_2 = -1, 11 backward -> y_2 = +1.
        trace_00_pos = vl.intervened_visible_trace(0, -1, 1, "j2_pos")
        trace_11_neg = vl.intervened_visible_trace(0, 1, -1, "j2_pos")
        self.assertEqual(trace_00_pos[3], -1)
        self.assertEqual(trace_11_neg[3], 1)

        # Shared global clock cross-axis parity at null point (0, 0).
        for eps in (-1, 1):
            for pos in ("00:00", "11:11"):
                dx, zx, dy, zy = vl.position_to_circle_coords(pos)
                y1x = vl.visible_orbit_signed(dx, zx, eps, 2)[1]
                y1y = vl.visible_orbit_signed(dy, zy, eps, 2)[1]
                self.assertEqual(y1x * y1y, 1)
            for pos in ("00:11", "11:00"):
                dx, zx, dy, zy = vl.position_to_circle_coords(pos)
                y1x = vl.visible_orbit_signed(dx, zx, eps, 2)[1]
                y1y = vl.visible_orbit_signed(dy, zy, eps, 2)[1]
                self.assertEqual(y1x * y1y, -1)

    def test_quotient_metric_submetry_and_dimension_law(self) -> None:
        states = vl.all_l2_states()
        coords_map = {s: vl.position_to_circle_coords(s) for s in states}
        fibers: dict[tuple[int, int], list[str]] = {}
        for s in states:
            fibers.setdefault(vl.visible_projection(s), []).append(s)

        # Hadamard similarity across all 16 * 16 = 256 pairs.
        pair_count = 0
        for a in states:
            for b in states:
                dh = vl.hamming_distance_pos(a, b)
                d2 = vl.circle_sq_distance(coords_map[a], coords_map[b])
                self.assertEqual(d2, 2 * dh)
                dl1 = vl.quotient_l1_distance(
                    vl.visible_projection(a),
                    vl.visible_projection(b),
                )
                self.assertEqual((dh - dl1) % 2, 0)
                pair_count += 1
        self.assertEqual(pair_count, 256)

        # Submetry across all 9 * 9 = 81 fiber pairs and internal diameter 2 * k(u).
        fiber_pairs = 0
        for u, f_u in fibers.items():
            nullity = sum(1 for c in u if c == 0)
            self.assertEqual(len(f_u), 2 ** nullity)
            diam = max(vl.hamming_distance_pos(a, b) for a in f_u for b in f_u)
            self.assertEqual(diam, 2 * nullity)
            for v, f_v in fibers.items():
                target_l1 = vl.quotient_l1_distance(u, v)
                for a in f_u:
                    self.assertEqual(
                        min(vl.hamming_distance_pos(a, b) for b in f_v),
                        target_l1,
                    )
                fiber_pairs += 1
        self.assertEqual(fiber_pairs, 81)

        # Binomial nullity & dimension law for n in (1, 2, 3, 4).
        for n in (1, 2, 3, 4):
            vis_total = 0
            state_total = 0
            c_nk = 1
            for k in range(n + 1):
                count_u = c_nk * (2 ** (n - k))
                vis_total += count_u
                state_total += count_u * (2 ** k)
                c_nk = (c_nk * (n - k)) // (k + 1)
            self.assertEqual(vis_total, 3 ** n)
            self.assertEqual(state_total, 4 ** n)

    def test_discrete_relational_time_pause_and_backward_curvature(self) -> None:
        states = vl.all_l2_states()
        for s in states:
            self.assertEqual(vl.relational_step_metrics(s, s), (0, 0, 0))
            self.assertEqual(vl.backward_curvature_l2(s, s, s), (0, 0, 0, 0))

        # Pure hidden-fiber flips advance relational time with zero visible step.
        self.assertEqual(vl.relational_step_metrics("00:00", "11:00"), (2, 0, 2))
        self.assertEqual(vl.relational_step_metrics("00:11", "11:00"), (4, 0, 4))

        # Causal 3-tick (k-2, k-1, k) curvature over all 16 * 4 signed trajectories.
        traj_count = 0
        for pos_km2 in states:
            c0 = vl.position_to_circle_coords(pos_km2)
            for eps_x in (-1, 1):
                for eps_y in (-1, 1):
                    dx1, zx1 = vl.j2_signed_step_dz(c0[0], c0[1], eps_x)
                    dy1, zy1 = vl.j2_signed_step_dz(c0[2], c0[3], eps_y)
                    pos_km1 = vl.circle_coords_to_position((dx1, zx1, dy1, zy1))
                    dx2, zx2 = vl.j2_signed_step_dz(dx1, zx1, eps_x)
                    dy2, zy2 = vl.j2_signed_step_dz(dy1, zy1, eps_y)
                    pos_k = vl.circle_coords_to_position((dx2, zx2, dy2, zy2))

                    c1 = (dx1, zx1, dy1, zy1)
                    kappa = vl.backward_curvature_l2(pos_km2, pos_km1, pos_k)
                    self.assertEqual(kappa, (-2 * c1[0], -2 * c1[1], -2 * c1[2], -2 * c1[3]))
                    self.assertEqual(sum(v * v for v in kappa), 8)
                    u0 = vl.visible_projection(pos_km2)
                    u2 = vl.visible_projection(pos_k)
                    self.assertEqual(u2[0] + u0[0], 0)
                    self.assertEqual(u2[1] + u0[1], 0)
                    traj_count += 1
        self.assertEqual(traj_count, 64)


class TestTwoStateBalanceAndTypeB(unittest.TestCase):
    """CLI-0012: exact checks of GPT-0011 (two-state balance) and GPT-0012 (W(B_n))."""

    P = {
        ("A", "A"): Fraction(1, 2),
        ("A", "B"): Fraction(1, 2),
        ("B", "A"): Fraction(1),
        ("B", "B"): Fraction(0),
    }
    PI = {"A": Fraction(2, 3), "B": Fraction(1, 3)}

    def _prob(self, word: tuple[str, ...]) -> Fraction:
        p = self.PI[word[0]]
        for a, b in zip(word, word[1:]):
            p *= self.P[(a, b)]
        return p

    def test_stationary_balance_and_inverse(self) -> None:
        pi, P = self.PI, self.P
        self.assertEqual(pi["A"] * P[("A", "A")] + pi["B"] * P[("B", "A")], pi["A"])
        self.assertEqual(pi["A"] * P[("A", "B")], Fraction(1, 3))
        self.assertEqual(pi["B"] * P[("B", "A")], Fraction(1, 3))
        # Column-stochastic T and its algebraic inverse [[0, 2], [1, -1]].
        T = [[Fraction(1, 2), Fraction(1)], [Fraction(1, 2), Fraction(0)]]
        Tinv = [[Fraction(0), Fraction(2)], [Fraction(1), Fraction(-1)]]
        prod = [[sum(T[i][k] * Tinv[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
        self.assertEqual(prod, [[1, 0], [0, 1]])
        self.assertTrue(any(v < 0 for row in Tinv for v in row))
        # Entropy rate: row A is a fair binary choice (exactly 1 bit), row B is
        # deterministic (exactly 0 bit), so H = pi_A * 1 + pi_B * 0 = 2/3 bit per tick.
        self.assertEqual(pi["A"] * 1 + pi["B"] * 0, Fraction(2, 3))
        # M = 2T has characteristic roots 2 and -1: lambda^2 - lambda - 2 = 0.
        for lam in (2, -1):
            self.assertEqual(lam * lam - lam - 2, 0)

    def test_all_16382_histories_time_symmetric_with_closed_weight(self) -> None:
        total = 0
        legal = 0
        fib = [0, 1]
        while len(fib) < 20:
            fib.append(fib[-1] + fib[-2])
        for length in range(1, 14):
            legal_len = 0
            for word in product("AB", repeat=length):
                total += 1
                pw = self._prob(word)
                self.assertEqual(pw, self._prob(word[::-1]))
                if pw == 0:
                    self.assertIn("BB", "".join(word))
                    continue
                legal_len += 1
                m = length - 1
                e = 1 + word.count("B") - (word[0] == "B") - (word[-1] == "B")
                self.assertEqual(3 * (2 ** m) * pw, 2 ** e)
            self.assertEqual(legal_len, fib[length + 2])
            legal += legal_len
        self.assertEqual(total, 16382)
        self.assertEqual(legal, 1594)

    def test_fiber_preserving_stabilizer_is_k4_wreath_and_quotient_is_w_bn(self) -> None:
        axis_points = ((1, 0), (-1, 0), (0, 1), (0, -1))
        for n in (1, 2, 3):
            dim = 2 * n
            pts = []
            for axes in product(axis_points, repeat=n):
                vec: list[int] = []
                for d, z in axes:
                    vec += [d, z]
                pts.append(tuple(vec))
            on_torus = set(pts)
            stab = fiber = kernel = 0
            images: set[tuple[tuple[tuple[int, ...], tuple[int, ...]], ...]] = set()
            for perm in permutations(range(dim)):
                for signs in product((1, -1), repeat=dim):
                    def act(v: tuple[int, ...]) -> tuple[int, ...]:
                        out = [0] * dim
                        for i in range(dim):
                            out[perm[i]] = signs[i] * v[i]
                        return tuple(out)
                    if any(act(v) not in on_torus for v in pts):
                        continue
                    stab += 1
                    induced: dict[tuple[int, ...], tuple[int, ...]] = {}
                    consistent = True
                    for v in pts:
                        src = tuple(v[2 * i] for i in range(n))
                        w = act(v)
                        dst = tuple(w[2 * i] for i in range(n))
                        if induced.setdefault(src, dst) != dst:
                            consistent = False
                            break
                    if not consistent:
                        continue
                    fiber += 1
                    images.add(tuple(sorted(induced.items())))
                    if all(a == b for a, b in induced.items()):
                        kernel += 1
            n_fact = factorial(n)
            self.assertEqual(stab, (8 ** n) * n_fact)
            self.assertEqual(fiber, (4 ** n) * n_fact)
            self.assertEqual(kernel, 2 ** n)
            self.assertEqual(len(images), (2 ** n) * n_fact)
        orders = [(2 ** n) * factorial(n) for n in (1, 2, 3, 4, 9)]
        self.assertEqual(orders, [2, 8, 48, 384, 185794560])


class TestLiveRepoAndFaultInjection(unittest.TestCase):
    def _copy_repo(self, dst: Path) -> None:
        for item in vl.iter_repo_files(REPO_ROOT):
            rel = item.relative_to(REPO_ROOT)
            target = dst / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)

    def test_live_repository_passes_all_gates(self) -> None:
        errors = vl.verify_repo(REPO_ROOT, check_manifest=True)
        self.assertEqual(errors, [])

    def test_tampered_prev_hash_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._copy_repo(root)
            card2 = root / "strip" / "0002_LILAH-0002.yaml"
            text = card2.read_text(encoding="utf-8")
            parsed = vl.parse_card_yaml(text)
            parsed["PREV_HASH"] = "f" * 64
            card2.write_text(vl.format_card_yaml(parsed), encoding="utf-8")
            errs = vl.verify_repo(root, check_manifest=False)
            self.assertTrue(any(e.startswith("PREV_HASH:") for e in errs), errs)

    def test_swapped_previous_card_id_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._copy_repo(root)
            card3 = root / "strip" / "0003_LILAH-0003.yaml"
            parsed = vl.parse_card_yaml(card3.read_text(encoding="utf-8"))
            parsed["PREVIOUS"] = "LILAH-0001"
            card3.write_text(vl.format_card_yaml(parsed), encoding="utf-8")
            errs = vl.verify_repo(root, check_manifest=False)
            self.assertTrue(any(e.startswith("PREVIOUS:") for e in errs), errs)

    def test_forward_target_cycle_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._copy_repo(root)
            card2 = root / "strip" / "0002_LILAH-0002.yaml"
            parsed = vl.parse_card_yaml(card2.read_text(encoding="utf-8"))
            parsed["TARGET"] = ["LILAH-0003"]
            card2.write_text(vl.format_card_yaml(parsed), encoding="utf-8")
            errs = vl.verify_repo(root, check_manifest=False)
            self.assertTrue(any(e.startswith("TARGET_DAG:") for e in errs), errs)

    def test_mutable_main_anchor_fails_closed(self) -> None:
        errs = vl.validate_anchor("git:sololys/monolitt@main", "test_card.yaml")
        self.assertTrue(any(e.startswith("ANCHOR_MUTABLE:") for e in errs), errs)

    def test_private_path_leak_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._copy_repo(root)
            bad = root / "OPEN.md"
            leak_tok = "/" + "home/" + "sololyset/secret"
            bad.write_text(bad.read_text(encoding="utf-8") + f"\n{leak_tok}\n", encoding="utf-8")
            errs = vl.verify_repo(root, check_manifest=False)
            self.assertTrue(any(e.startswith("LEAK:") for e in errs), errs)

    def test_atlas_drift_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._copy_repo(root)
            atlas = root / "ATLAS.md"
            text = atlas.read_text(encoding="utf-8")
            atlas.write_text(text.replace("LILAH-0001", "LILAH-9999", 1), encoding="utf-8")
            errs = vl.verify_repo(root, check_manifest=False)
            self.assertTrue(any(e.startswith("SYNC_DRIFT:ATLAS.md") for e in errs), errs)

    def test_prev_hash_matches_raw_bytes(self) -> None:
        c1_bytes = (REPO_ROOT / "strip" / "0001_LILAH-0001.yaml").read_bytes()
        c2 = vl.parse_card_yaml(
            (REPO_ROOT / "strip" / "0002_LILAH-0002.yaml").read_text(encoding="utf-8")
        )
        self.assertEqual(c2["PREV_HASH"], hashlib.sha256(c1_bytes).hexdigest())

    def test_self_verification_same_origin_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._copy_repo(root)
            prev_path = vl._load_strip_files(root)[-1]
            prev_card = vl.parse_card_yaml(prev_path.read_text(encoding="utf-8"))
            next_seq = int(prev_card["EPOCH_SEQ"]) + 1
            prev_hash = hashlib.sha256(prev_path.read_bytes()).hexdigest()
            card = {
                "CARD_ID": "CLI-0099",
                "EPOCH_SEQ": next_seq,
                "PREVIOUS": str(prev_card["CARD_ID"]),
                "PREV_HASH": prev_hash,
                "TARGET": ["CLI-0002"],
                "ORIGIN": "CLI",
                "POSITION": "10:01",
                "CIRCLE_COORDS": [-1, 0, 1, 0],
                "ROOT": "ARCHITECTURE",
                "SCOPE": "L1_VERIFIED_CODE",
                "ANCHOR": "NONE",
                "RELATION": "VERIFIES",
                "CLAIM": "Selvverifikasjon skal avvises.",
                "EVIDENCE": "Syntetisk feiltest.",
                "OPEN": "NONE",
            }
            (root / "strip" / f"{next_seq:04d}_CLI-0099.yaml").write_text(
                vl.format_card_yaml(card), encoding="utf-8"
            )
            errs = vl.verify_repo(root, check_manifest=False)
            self.assertTrue(any(e.startswith("SELF_VERIFY_FORBIDDEN:") for e in errs), errs)

    def test_unverified_single_surface_card_excluded_from_consensus_thread(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._copy_repo(root)
            prev_path = vl._load_strip_files(root)[-1]
            prev_card = vl.parse_card_yaml(prev_path.read_text(encoding="utf-8"))
            seq_a = int(prev_card["EPOCH_SEQ"]) + 1
            seq_b = seq_a + 1
            prev_hash = hashlib.sha256(prev_path.read_bytes()).hexdigest()
            proposal = {
                "CARD_ID": "GPT-0098",
                "EPOCH_SEQ": seq_a,
                "PREVIOUS": str(prev_card["CARD_ID"]),
                "PREV_HASH": prev_hash,
                "TARGET": [str(prev_card["CARD_ID"])],
                "ORIGIN": "GPT",
                "POSITION": "01:10",
                "CIRCLE_COORDS": [1, 0, -1, 0],
                "ROOT": "EXPLORATION",
                "SCOPE": "HOLD_HYPOTHESIS",
                "ANCHOR": "NONE",
                "RELATION": "EXTENDS",
                "CLAIM": "Enkeltforslag uten uavhengig kontroll.",
                "EVIDENCE": "Ingen kryssprove enda.",
                "OPEN": "Venter paa uavhengig prove.",
            }
            p_path = root / "strip" / f"{seq_a:04d}_GPT-0098.yaml"
            p_path.write_text(vl.format_card_yaml(proposal), encoding="utf-8")
            parsed, errs = vl._verify_strip(root)
            self.assertEqual(errs, [])
            thread_ids = [str(c["CARD_ID"]) for c, _ in vl.select_consensus_thread(parsed)]
            self.assertNotIn("GPT-0098", thread_ids)

            verifier = {
                "CARD_ID": "CLI-0099",
                "EPOCH_SEQ": seq_b,
                "PREVIOUS": "GPT-0098",
                "PREV_HASH": hashlib.sha256(p_path.read_bytes()).hexdigest(),
                "TARGET": ["GPT-0098"],
                "ORIGIN": "CLI",
                "POSITION": "10:01",
                "CIRCLE_COORDS": [-1, 0, 1, 0],
                "ROOT": "EXPLORATION",
                "SCOPE": "L1_VERIFIED_CODE",
                "ANCHOR": "NONE",
                "RELATION": "VERIFIES",
                "CLAIM": "Uavhengig kontroll bekrefter forslaget.",
                "EVIDENCE": "Syntetisk kryssprove OK.",
                "OPEN": "NONE",
            }
            (root / "strip" / f"{seq_b:04d}_CLI-0099.yaml").write_text(
                vl.format_card_yaml(verifier), encoding="utf-8"
            )
            parsed2, errs2 = vl._verify_strip(root)
            self.assertEqual(errs2, [])
            thread2 = {str(c["CARD_ID"]): flater for c, flater in vl.select_consensus_thread(parsed2)}
            self.assertNotIn("GPT-0098", thread2)
            self.assertIn("CLI-0099", thread2)
            self.assertEqual(thread2["CLI-0099"], ["GPT", "CLI"])

    def test_consensus_block_drift_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._copy_repo(root)
            atlas = root / "ATLAS.md"
            text = atlas.read_text(encoding="utf-8")
            atlas.write_text(
                text.replace("`Ledd`", "`Feil`", 1),
                encoding="utf-8",
            )
            errs = vl.verify_repo(root, check_manifest=False)
            self.assertTrue(
                any("consensus block out of sync" in e for e in errs),
                errs,
            )


class TestHesseQutrit8D(unittest.TestCase):
    """Exact zero-float Eisenstein Z[omega] checks for Hesse SIC-9 & MUB-12 in H_0(C^3)."""

    ZERO = (0, 0)
    ONE = (1, 0)
    W = (0, 1)
    W2 = (-1, -1)

    @staticmethod
    def zw_add(x: tuple[int, int], y: tuple[int, int]) -> tuple[int, int]:
        return (x[0] + y[0], x[1] + y[1])

    @staticmethod
    def zw_neg(x: tuple[int, int]) -> tuple[int, int]:
        return (-x[0], -x[1])

    @staticmethod
    def zw_conj(x: tuple[int, int]) -> tuple[int, int]:
        return (x[0] - x[1], -x[1])

    @staticmethod
    def zw_mul(x: tuple[int, int], y: tuple[int, int]) -> tuple[int, int]:
        a1, b1 = x
        a2, b2 = y
        return (a1 * a2 - b1 * b2, a1 * b2 + b1 * a2 - b1 * b2)

    @staticmethod
    def zw_norm2(x: tuple[int, int]) -> int:
        a, b = x
        return a * a - a * b + b * b

    @classmethod
    def zw_dot3(
        cls,
        u: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
        v: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
    ) -> tuple[int, int]:
        acc = cls.ZERO
        for k in range(3):
            acc = cls.zw_add(acc, cls.zw_mul(cls.zw_conj(u[k]), v[k]))
        return acc

    @classmethod
    def zw_norm2_3(
        cls, u: tuple[tuple[int, int], tuple[int, int], tuple[int, int]]
    ) -> int:
        d = cls.zw_dot3(u, u)
        if d[1] != 0:
            raise AssertionError(f"Non-real squared norm {d}")
        return d[0]

    @classmethod
    def hesse_sic_9(
        cls,
    ) -> list[tuple[tuple[int, int], tuple[int, int], tuple[int, int]]]:
        omegas = (cls.ONE, cls.W, cls.W2)
        rays = []
        for wk in omegas:
            nw = cls.zw_neg(wk)
            rays.append((cls.ZERO, cls.ONE, nw))
        for wk in omegas:
            nw = cls.zw_neg(wk)
            rays.append((nw, cls.ZERO, cls.ONE))
        for wk in omegas:
            nw = cls.zw_neg(wk)
            rays.append((cls.ONE, nw, cls.ZERO))
        return rays

    @classmethod
    def hesse_mub_bases(
        cls,
    ) -> list[list[tuple[tuple[int, int], tuple[int, int], tuple[int, int]]]]:
        z, o, w, w2 = cls.ZERO, cls.ONE, cls.W, cls.W2
        return [
            [(o, z, z), (z, o, z), (z, z, o)],
            [(o, o, o), (o, w, w2), (o, w2, w)],
            [(w, o, o), (o, w, o), (o, o, w)],
            [(w2, o, o), (o, w2, o), (o, o, w2)],
        ]

    @classmethod
    def ray_to_h0_8d(
        cls, u: tuple[tuple[int, int], tuple[int, int], tuple[int, int]]
    ) -> list[int]:
        n2 = cls.zw_norm2_3(u)
        mat = [
            [
                cls.zw_add(
                    cls.zw_mul((3, 0), cls.zw_mul(u[i], cls.zw_conj(u[j]))),
                    (-n2, 0) if i == j else cls.ZERO,
                )
                for j in range(3)
            ]
            for i in range(3)
        ]
        # Diagonal entries must be purely real and traceless.
        assert mat[0][0][1] == 0 and mat[1][1][1] == 0 and mat[2][2][1] == 0
        assert mat[0][0][0] + mat[1][1][0] + mat[2][2][0] == 0
        a01, b01 = mat[0][1]
        a02, b02 = mat[0][2]
        a12, b12 = mat[1][2]
        return [
            mat[0][0][0],
            mat[1][1][0],
            2 * a01 - b01,
            2 * a02 - b02,
            2 * a12 - b12,
            b01,
            b02,
            b12,
        ]

    @staticmethod
    def int_matrix_rank(rows: list[list[int]]) -> int:
        if not rows:
            return 0
        work = [list(r) for r in rows]
        m = len(work)
        n = len(work[0])
        rank = 0
        for col in range(n):
            pivot_row = None
            for r in range(rank, m):
                if work[r][col] != 0:
                    pivot_row = r
                    break
            if pivot_row is None:
                continue
            work[rank], work[pivot_row] = work[pivot_row], work[rank]
            piv = work[rank][col]
            for r in range(rank + 1, m):
                fac = work[r][col]
                if fac == 0:
                    continue
                new_row = [piv * work[r][c] - fac * work[rank][c] for c in range(n)]
                g = 0
                for val in new_row:
                    av = val if val >= 0 else -val
                    g = gcd(g, av)
                if g > 1:
                    new_row = [val // g for val in new_row]
                work[r] = new_row
            rank += 1
            if rank == m:
                break
        return rank

    def test_h0_c3_split_5_plus_3_real_collapse_vs_hesse_rank_8(self) -> None:
        # Purely real Z^3 rays (including Conway-Kochen-style (1,2,0) rays)
        # collapse identically into S^2_0(R^3) (imaginary so(3) coords == 0, rank 5).
        real_rays_int = [
            (1, 0, 0), (0, 1, 0), (0, 0, 1),
            (1, 1, 0), (1, -1, 0), (1, 0, 1), (1, 0, -1), (0, 1, 1), (0, 1, -1),
            (1, 1, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1),
            (1, 2, 0), (2, 1, 0), (1, -2, 0), (0, 1, 2), (2, 0, 1),
        ]
        real_rows = []
        for x, y, z in real_rays_int:
            vec = self.ray_to_h0_8d(((x, 0), (y, 0), (z, 0)))
            self.assertEqual(vec[5:], [0, 0, 0])
            real_rows.append(vec)
        self.assertEqual(self.int_matrix_rank(real_rows), 5)

        # The 9 Hesse SIC rays over Z[omega] span the full 8D space H_0(C^3).
        sic = self.hesse_sic_9()
        sic_rows = [self.ray_to_h0_8d(s) for s in sic]
        self.assertTrue(any(row[5:] != [0, 0, 0] for row in sic_rows))
        self.assertEqual(self.int_matrix_rank(sic_rows), 8)

    def test_hesse_sic_9_and_mub_12_exact_2design_and_overlaps(self) -> None:
        sic = self.hesse_sic_9()
        self.assertEqual(len(sic), 9)
        for s in sic:
            self.assertEqual(self.zw_norm2_3(s), 2)

        # All 36 SIC-SIC pairs satisfy |<s_i, s_j>|^2 = 1/4 (unnormed norm2 == 1, denom 4).
        sic_pairs = 0
        for i, j in combinations(range(9), 2):
            n2 = self.zw_norm2(self.zw_dot3(sic[i], sic[j]))
            self.assertEqual(4 * n2, 4)
            sic_pairs += 1
        self.assertEqual(sic_pairs, 36)

        # Exact 1-design operator identity: sum_i s_i s_i^dag == 6 * I_3 (sum p_i = 3).
        s_mats = [
            [[self.zw_mul(s[a], self.zw_conj(s[b])) for b in range(3)] for a in range(3)]
            for s in sic
        ]
        for a in range(3):
            for b in range(3):
                acc = self.ZERO
                for m in s_mats:
                    acc = self.zw_add(acc, m[a][b])
                expected = (6, 0) if a == b else self.ZERO
                self.assertEqual(acc, expected)

        # Exact 2-design operator identity: sum_i (s_i s_i^dag) x (s_i s_i^dag) == 3 * (I_9 + F_9).
        for a, b, c, d in product(range(3), repeat=4):
            acc = self.ZERO
            for m in s_mats:
                acc = self.zw_add(acc, self.zw_mul(m[a][c], m[b][d]))
            id_term = 1 if (a == c and b == d) else 0
            swap_term = 1 if (a == d and b == c) else 0
            self.assertEqual(acc, (3 * (id_term + swap_term), 0))

        bases = self.hesse_mub_bases()
        mubs = [vec for basis in bases for vec in basis]
        self.assertEqual(len(mubs), 12)
        mub_norms = [self.zw_norm2_3(m) for m in mubs]
        self.assertEqual(mub_norms, [1, 1, 1] + [3] * 9)

        # All 108 SIC-MUB overlaps: 36 zeros and 72 halves (8 half, 4 zero per SIC cell).
        zero_cnt = 0
        half_cnt = 0
        for s in sic:
            cell_zeros = 0
            cell_halfs = 0
            for idx, m in enumerate(mubs):
                ov2 = self.zw_norm2(self.zw_dot3(s, m))
                denom = 2 * mub_norms[idx]
                if ov2 == 0:
                    zero_cnt += 1
                    cell_zeros += 1
                else:
                    self.assertEqual(2 * ov2, denom)
                    half_cnt += 1
                    cell_halfs += 1
            self.assertEqual((cell_zeros, cell_halfs), (4, 8))
        self.assertEqual((zero_cnt, half_cnt), (36, 72))

        # All 66 MUB-MUB pairs: 12 orthogonal (4 * K_3) and 54 cross-basis at overlap 1/3.
        orth_pairs = 0
        cross_pairs = 0
        for a, b in combinations(range(12), 2):
            ov2 = self.zw_norm2(self.zw_dot3(mubs[a], mubs[b]))
            denom = mub_norms[a] * mub_norms[b]
            same_basis = (a // 3) == (b // 3)
            if same_basis:
                self.assertEqual(ov2, 0)
                orth_pairs += 1
            else:
                self.assertEqual(3 * ov2, denom)
                cross_pairs += 1
        self.assertEqual((orth_pairs, cross_pairs), (12, 54))

    def test_single_cell_absorption_11_to_10_and_ag23_concurrency_lock(self) -> None:
        sic = self.hesse_sic_9()
        bases = self.hesse_mub_bases()
        mubs = [vec for basis in bases for vec in basis]

        # Focus on cell s_9 (index 8): split each basis into 1 zero-overlap state and 2 half-overlap states.
        s9 = sic[8]
        i1: list[int] = []
        i2: list[int] = []
        for r, basis in enumerate(bases):
            zeros = []
            halfs = []
            for k, vec in enumerate(basis):
                ov2 = self.zw_norm2(self.zw_dot3(s9, vec))
                idx = 3 * r + k
                if ov2 == 0:
                    zeros.append(idx)
                else:
                    self.assertEqual(2 * ov2, 2 * self.zw_norm2_3(vec))
                    halfs.append(idx)
            self.assertEqual(len(zeros), 1)
            self.assertEqual(len(halfs), 2)
            i1.append(halfs[0])
            i2.append(halfs[1])

        # Both I_1 and I_2 are independent sets of size 4; every orthogonality edge inside
        # cell s_9 links one member of I_1 to its basis partner in I_2.
        for grp in (i1, i2):
            for a, b in combinations(grp, 2):
                ov2 = self.zw_norm2(self.zw_dot3(mubs[a], mubs[b]))
                self.assertGreater(ov2, 0)
        for r in range(4):
            self.assertEqual(self.zw_dot3(mubs[i1[r]], mubs[i2[r]]), self.ZERO)

        # Exhaustive check over all 3^4 = 81 8-state vertex covers of 4 * K_3:
        # histogram of how many SIC cells contain all 4 omitted states as zero-overlap.
        hist: dict[int, int] = {}
        for omitted in product(range(3), repeat=4):
            o_vecs = [bases[r][omitted[r]] for r in range(4)]
            count = 0
            for s in sic:
                if all(self.zw_dot3(s, ov) == self.ZERO for ov in o_vecs):
                    count += 1
            hist[count] = hist.get(count, 0) + 1
        self.assertEqual(hist, {0: 72, 1: 9})


if __name__ == "__main__":
    unittest.main()
