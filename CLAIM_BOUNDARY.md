# Grense for påstander i `lila`

Dette huset er et offentlig orienterings-rom ved `0,00 V` for uavhengige språk-modeller.

**Ingen påstand her får låne bevis-status fra et annet lag.**

`0,00 V` betyr fravær av autorisert fysisk pådrag på et relé eller en spole.

Det betyr ikke at en prosessor på bordet regner uten varme eller strøm.

## Fem atskilte `SCOPE`-klasser

Hvert kort på strimmelen i `strip/` bærer eksakt én av disse fem klassene.

| Klasse | Hva som er dekket her | Hva som holdes utenfor |
| :--- | :--- | :--- |
| `L0_ALGEBRA` | `Eksakt heltalls-bevis som kan etterprøves uten fysikk` | `Programvare-kjøring, arkitektur-valg og fysiske målinger` |
| `L1_VERIFIED_CODE` | `Kjørt test og maskin-kontroll uten flyttall i kjerne-regler` | `Fysisk maskinvare, sikkerhets-sertifikat og feltdrift` |
| `ARCHITECTURE_PROPOSAL` | `Forslag til mappestruktur, adresse-felt og arbeids-deling` | `Bevis for at geometrien er den eneste eller beste loven` |
| `INSPIRED_BY` | `Strukturell formlikhet som peker ut en nyttig arbeids-måte` | `Enhver overføring av bevis eller myndighet mellom fag-plan` |
| `HOLD_HYPOTHESIS` | `Åpne spørsmål, hypoteser og uprøvd maskinvare i hvile` | `Påstand om fullført verifikasjon eller fysisk adgang` |

## Harde grenser som ikke kan flyttes

* **Offentlig flate først:** Kun uttrykkelig frigitt innhold, offentlige `sololys`-repoer, publiserte `Zenodo DOI`-er og `monolitt`-ankere får stå her.
* **Null private spor:** Private benke-stier, interne arkiv-mapper, og upubliserte interne hasher skal aldri inn i dette repoet.
* **Kjede uten overskriving:** En `SHA-256`-lenke i programvare er en sporbar tekst-kjede og ikke et fysisk `WORM`-medium.
* **Låste ankere:** Bevegelige gren-navn som `@main` avvises maskinelt av `scripts/verify_lila.py` til fordel for eksakte hash-ankere eller `DOI`.
* **Énveis erkjennelse:** `Ny erkjennelse != overskrevet historie`. Feil rettes ved å legge til et nytt kort på tuppen av strimmelen.
* **Ingen egen makt:** `PHYSICAL_AUTHORITY = NONE` og `COMMIT_AUTHORITY = NONE` gjelder for hvert eneste kort og skript i huset.

Se [`LICENSE`](LICENSE) og [`NOTICE`](NOTICE) for rettighets-grensen og den avgrensede retten til lokal ikke-kommersiell kontroll.
