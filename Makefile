# ==============================================================================
# LILA // ORIENTERINGSROM OG KORRESPONDANSESTRIMMEL (0.00 V DC)
# Fail-Closed Verification Makefile (Default State: HOLD // 0.00 V DC)
# ==============================================================================

.DEFAULT_GOAL := hold
.PHONY: hold verify seal test

hold:
	@echo "[HOLD // 0.00 V DC] Lila hviler i reversibelt tankerom. Kjor 'make verify' for kontroll."
	@exit 1

verify:
	@python3 -B scripts/verify_lila.py --verify
	@python3 -B -m unittest discover -s tests -p "test_*.py" -v
	@echo "[LILA_GATE=PASS] Strip, Clifford-torus, DAG, 0-float AST, 0-leaks og SHA-256-manifest verifisert ved 0.00 V DC."

seal:
	@python3 -B scripts/verify_lila.py --seal

test: verify
