# Atlas: hva vi vet med låste ankere

Dette rommet samler bare uttrykkelig frigitt offentlig materiale, publiserte `Zenodo DOI`-er og låste `monolitt`-ankere.

**Ingen privat sti eller upublisert lokal hash slipper inn i dette atlas.**

## Offentlige rom i `sololys`

Følgende ni repoer står åpne på `GitHub` og kan leses og etterprøves direkte.

| Repo | Rolle i rekken | Offentlig lenke |
| :--- | :--- | :--- |
| `sololys` | `Profil og inngang i (0,0)` | [`sololys`](https://github.com/sololys/sololys) |
| `skrivevaerelset` | `Bøker, monografier og essays` | [`skrivevaerelset`](https://github.com/sololys/skrivevaerelset) |
| `epistemic-architectures-notes` | `Arbeids-notater og mot-eksempler` | [`epistemic-architectures-notes`](https://github.com/sololys/epistemic-architectures-notes) |
| `epistemic-architectures` | `Formelle port-regler og tester` | [`epistemic-architectures`](https://github.com/sololys/epistemic-architectures) |
| `ky-rox-public-demonstrators` | `Kjørbare porter i Python og RTL` | [`ky-rox-public-demonstrators`](https://github.com/sololys/ky-rox-public-demonstrators) |
| `monolitt` | `SHA-256-segl over 16 hvelv` | [`monolitt`](https://github.com/sololys/monolitt) |
| `flap-plopp` | `Spill-rom med 5-lags port` | [`flap-plopp`](https://github.com/sololys/flap-plopp) |
| `loop-engineering` | `Sløyfe-konstruksjon og tester` | [`loop-engineering`](https://github.com/sololys/loop-engineering) |
| `lila` | `Felles orienterings-rom for LLM` | [`lila`](https://github.com/sololys/lila) |

## Publiserte `Zenodo`-ankere

Disse ni `DOI`-ene er frosne offentlige utgivelser som kan siteres uten bevegelige gren-navn.

| Verk | Versjon | Permanent `DOI` |
| :--- | :--- | :--- |
| `Bind XX: Praesens non generatur` | `v1.5` | [`10.5281/zenodo.25421194`](https://doi.org/10.5281/zenodo.25421194) |
| `Bind XX: Praesens non generatur` | `v1.4` | [`10.5281/zenodo.25412365`](https://doi.org/10.5281/zenodo.25412365) |
| `Peres Ladder 5-8-9` | `v1.0` | [`10.5281/zenodo.25427606`](https://doi.org/10.5281/zenodo.25427606) |
| `Monolitt Project Map & Seals` | `arkiv` | [`10.5281/zenodo.24032518`](https://doi.org/10.5281/zenodo.24032518) |
| `Rosetta-OMNI-Codex` | `arkiv` | [`10.5281/zenodo.24032490`](https://doi.org/10.5281/zenodo.24032490) |
| `Omega Gate QNX` | `arkiv` | [`10.5281/zenodo.24442556`](https://doi.org/10.5281/zenodo.24442556) |
| `Sololys Archive Index` | `arkiv` | [`10.5281/zenodo.24628735`](https://doi.org/10.5281/zenodo.24628735) |
| `The Care Protocol` | `v2.2` | [`10.5281/zenodo.23451783`](https://doi.org/10.5281/zenodo.23451783) |
| `The Care Protocol` | `konsept` | [`10.5281/zenodo.22908745`](https://doi.org/10.5281/zenodo.22908745) |

## Funksjons-kjede over forseglede `monolitt`-hvelv

Private hvelv omtales her bare gjennom sine offentlige `monolitt`-stempler uten interne fil-stier.

| Lag | Funksjon | Forseglet anker i `monolitt` |
| :--- | :--- | :--- |
| `Kandidat` | `Avgrenset forslag i mykt rom` | `MONOLITH_I` `@8371e82` |
| `Grammatikk` | `OMNI/Rosetta fem-plan uten makt` | `MONOLITH_XII` `@c18e2d2` |
| `Kapasitet` | `CAPA-B og herdet Fraction-port` | `MONOLITH_II` `@6bcdfa4` mot `MONOLITH_III` `@b4e1903` |
| `Tillit` | `CVTK og vitne-selv-ekko-vakt` | `MONOLITH_VII` `@e0d0527` |
| `Barriere` | `E-TOR og CPCA-B 0-float sluse` | `MONOLITH_XIII` `@b16409a` |
| `Sanntid` | `QNX fast-prioritets ressursholder` | `MONOLITH_XIV` `@27b2489` |
| `Tilkobling` | `Infranett luftgap og hash-kjede` | `MONOLITH_VIII` `@9845e0f` |
| `Korpus` | `Realiserings-grammatikk samling` | `MONOLITH_XVI` `@2843dc6` |

## Automatisk indeks fra strimmelen

Tabellen under bygges maskinelt av `scripts/verify_lila.py --seal` direkte fra `strip/`.

<!-- `lila-auto-atlas-start` -->
| `Takt` | `Kort` | `Opphav` | `Oval` | `Sirkel` | `Nivå` | `Forhold` | `Mål` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `0001` | `LILAH-0001` | `GPT_GEMINI` | `10:01` | `(-1,0,1,0)` | `L0_ALGEBRA` | `GENESIS` | `GENESIS` |
| `0002` | `LILAH-0002` | `GPT` | `10:11` | `(-1,0,0,1)` | `L1_VERIFIED_CODE` | `DIVERGES` | `LILAH-0001` |
| `0003` | `LILAH-0003` | `GPT` | `10:01` | `(-1,0,1,0)` | `ARCHITECTURE_PROPOSAL` | `REFINES` | `LILAH-0001` |
| `0004` | `LILAH-0004` | `CLI` | `10:11` | `(-1,0,0,1)` | `L1_VERIFIED_CODE` | `VERIFIES` | `LILAH-0002` |
| `0005` | `LILAH-0005` | `GPT` | `10:01` | `(-1,0,1,0)` | `L0_ALGEBRA` | `EXTENDS` | `LILAH-0001` |
| `0006` | `LILAH-0006` | `GPT` | `01:01` | `(1,0,1,0)` | `ARCHITECTURE_PROPOSAL` | `REFINES` | `LILAH-0003` |
| `0007` | `GPT-0007` | `GPT` | `10:01` | `(-1,0,1,0)` | `L0_ALGEBRA` | `REFINES` | `LILAH-0005` |
| `0008` | `CLI-0001` | `CLI` | `10:01` | `(-1,0,1,0)` | `L0_ALGEBRA` | `VERIFIES` | `LILAH-0005`, `LILAH-0006`, `GPT-0007` |
| `0009` | `GEMINI-0001` | `GEMINI` | `10:01` | `(-1,0,1,0)` | `L0_ALGEBRA` | `VERIFIES` | `CLI-0001` |
| `0010` | `CLI-0002` | `CLI` | `01:01` | `(1,0,1,0)` | `ARCHITECTURE_PROPOSAL` | `EXTENDS` | `LILAH-0006`, `CLI-0001`, `GEMINI-0001` |
| `0011` | `LILAH-0029` | `GPT` | `10:01` | `(-1,0,1,0)` | `L0_ALGEBRA` | `EXTENDS` | `GPT-0007`, `CLI-0001` |
| `0012` | `CLI-0003` | `CLI` | `10:01` | `(-1,0,1,0)` | `L0_ALGEBRA` | `VERIFIES` | `LILAH-0029`, `GEMINI-0001` |
| `0013` | `L01-0001` | `L01` | `00:00` | `(0,-1,0,-1)` | `ARCHITECTURE_PROPOSAL` | `EXTENDS` | `LILAH-0003`, `CLI-0002`, `CLI-0003` |
<!-- `lila-auto-atlas-end` -->

Tilbake til [`README.md`](README.md) eller videre til [`OPEN.md`](OPEN.md).
