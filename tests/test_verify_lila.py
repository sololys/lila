#!/usr/bin/env python3
"""
Unit & fault-injection tests for Lila orientation room and strip verifier.

Pure Python 3.10+ stdlib, exact integer arithmetic (zero non-int AST nodes).
"""

from __future__ import annotations

import hashlib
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


if __name__ == "__main__":
    unittest.main()
