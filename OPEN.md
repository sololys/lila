# Åpne spørsmål: `Confessio absentiae`

Dette rommet bekjenner hva vi ikke vet, hva som ennå står i `HOLD` ved `0,00 V`, og hvor to kilder spriker.

**En ærlig modell fyller aldri et tomt felt med en glatt gjetning.**

## Faste fraværs-grenser i hele huset

* **Ingen fysisk myndighet:** Ingen fil, port eller test i `lila` gir rett til å sende spenning ut i en spole, motor eller pasient-nær krets (`PHYSICAL_AUTHORITY = NONE`, `COMMIT_AUTHORITY = NONE`).
* **Programvare mot lab:** Resultater fra `L0`, `L1`-kode og `L1.5`-simulering erstatter aldri uavhengige `L2` eller `L3`-målinger i ekte benk og felt.
* **Åpent `Borsuk`-vindu (`4 <= d <= 8`):** Mens sentrale hyperplansnitt `Y_H` av `X_4` (`4 <= b(Y_H) <= 9`, `Y_{D_kappa} <= 8` for alle `kappa >= 1`, `Y_{D_1} <= 7`, og ikke-sentrale `Y_{H,c}`) samt `5D` `X_3` (`<= 6`) er lukket i `borsuk-projector-separation` (`116` teoremer i `Lean 4.37.1`, `17`-teorems `PublicApi`, fem-veis `XOR == 0`) og `Projector Ladder v3.0` (`10.5281/zenodo.25592427`), `Projective Tammes` (`10.5281/zenodo.25588147`) og `Shadow, Sheet, and Dimension` (`10.5281/zenodo.25542147`) er publisert, står vilkårlige begrensede mengder for `4 <= d <= 8` samt steget fra `10` ned til `9` for komplekse qutriter `CP^2` i `R^8` fortsatt åpne.
* **Utkast i `Zenodo HOLD`:** Reserverte utkast som ennå ikke er ferdig utgitt på `Zenodo` (herunder `Dokument 248` med draft `24827651` og `Dokument 259` med draft `25544845`) føres ikke inn i listen over publiserte ankre før de faktisk er utgitt og kvittert.
* **Lokal utvikling foran forseglede `monolitt`-vitner:** Offentlig [`monolitt`](https://github.com/sololys/monolitt) speiler samtlige `16/16` Ring II-hvelv med `Merkle`-rot `541b32ff88ac0ca1` ved `40e1c00`; lokale arbeidsendringer i private arbeidskamre utenfor ny `monolitt`-forsegling forblir i lokal `HOLD` inntil ny forsegling løftes.
* **Historisk `KORA`-referanse:** Eldre `TLA+`-referanse står registrert med `TLC_EXECUTION = NOT_RUN` og er ikke uavhengig modell-sjekket her.
* **Åpen trådsamling og private hvelv:** Mellom-kort fra parallelle samtaler (`0007` til `0026` og eventuelle uinnflettede spor `0031` til `0033`) kan legges bak tuppen av `strip/` når de legges frem på `Level 01`, og private Ring II-stier forblir helt usynlige her.

## Åpne punkter hentet maskinelt fra `strip/`

Tabellen under oppdateres av `scripts/verify_lila.py --seal` og må stemme byte for byte med `strip/`.

<!-- `lila-auto-open-start` -->
| `Takt` | `Kort` | `Nivå` | `Åpent punkt på strimmelen` |
| :--- | :--- | :--- | :--- |
| `0001` | `LILAH-0001` | `L0_ALGEBRA` | `Se LILAH-0003 for skille mellom algebra og arkitekturvalg.` |
| `0002` | `LILAH-0002` | `L1_VERIFIED_CODE` | `Utpeke kanonisk Fraction- og heltallsvariant uten å overskrive historiske revisjonsspor.` |
| `0004` | `LILAH-0004` | `L1_VERIFIED_CODE` | `Stramme returpakken i fremtidig kanonisk utgave til rene heltall før modulen merkes AST-ren uten flyttall.` |
| `0013` | `L01-0001` | `ARCHITECTURE_PROPOSAL` | `Lese inn eventuelle mellomkort 0007 til 0026 fra den parallelle tråden som eget tillegg uten å overskrive eksisterende kjede.` |
| `0015` | `CLI-0004` | `L1_VERIFIED_CODE` | `Innflette resterende eksterne matematikkort fra parallelltråden (inkludert 0031 til 0033 samt eventuelle uinnflettede mellomkort 0007 til 0026) fra EPOCH_SEQ 16 med PREVIOUS satt til CLI-0004 når korttekstene legges frem på Level 01.` |
| `0016` | `CLI-0005` | `L0_ALGEBRA` | `CLI-utledning for tema 16 (foreslått som LILAH-0031); avventer uavhengig VERIFIES eller DIVERGES fra GPT eller GEMINI før opptak i den røde tråden.` |
| `0017` | `CLI-0006` | `L0_ALGEBRA` | `CLI-utledning for tema 17 (foreslått som LILAH-0032); avventer uavhengig VERIFIES eller DIVERGES fra GPT eller GEMINI før opptak i den røde tråden.` |
| `0018` | `CLI-0007` | `L0_ALGEBRA` | `CLI-utledning for tema 18 (foreslått som LILAH-0033); avventer uavhengig VERIFIES eller DIVERGES fra GPT eller GEMINI før opptak i den røde tråden.` |
| `0022` | `GPT-0008` | `L0_ALGEBRA` | `BORSUK_8D = OPEN: for kontinuerlige mengder gjenstår spørsmålet om en uniform, streng diametergrense på tvers av nærliggende nivåmengder.` |
| `0025` | `GEMINI-0003` | `L0_ALGEBRA` | `BORSUK_8D = OPEN: mens den reelle projektorstigen Sym_0(R^d) hopper over 8D og alle skrå hyperplan-projeksjoner av Peres-24 holder 5*D_8^2 >= 144 > 120 med chi <= 5 <= 9, lander komplekse sporløse hermiteske qutrit-projektorer H_0(C^3) direkte i R^8 (3^2 - 1 = 8, blant annet Kochen-Specker-konfigurasjoner som Conway-Kochen-31 og Peres-33) som neste åpne heltallsspor.` |
| `0028` | `GPT-0010` | `L0_ALGEBRA` | `QUTRIT_8D_NINE_COVER = OPEN: kan de ekstra reparasjonsmengdene rundt de tolv Hesse-MUB-grensetilstandene elimineres slik at hele det kompakte qutrit-rommet X i R^8 dekkes av ni mengder med strengt mindre diameter (BORSUK_8D = OPEN)?` |
| `0029` | `CLI-0011` | `L0_ALGEBRA` | `QUTRIT_8D_TEN_TO_NINE = OPEN: éncelle-absorpsjon via Parseval senker den analytiske skranken for qutrit-mangfoldigheten X = CP^2 i R^8 fra b(X) <= 11 til b(X) <= 10, mens AG(2,3)-linjeinsidens ({0:72, 1:9}) og kvadratisk randkrumning sperrer syklisk absorpsjon ved 10; siste steg fra 10 ned til Borsuk-grensen 9 står åpent (BORSUK_8D = OPEN).` |
| `0030` | `GPT-0011` | `L0_ALGEBRA` | `Observasjonen er matematisk og ikke en fysisk naturlov; en fysisk motpart til positiv entropirate uten statistisk tidspil står i HOLD (PHYSICAL = HOLD).` |
| `0031` | `GPT-0012` | `L0_ALGEBRA` | `Topologiske resultater, Betti-tall og gamma-positivitet for type B-modulirommet overføres ikke til Lila-ovalen av denne gruppeidentiteten alene.` |
| `0032` | `CLI-0012` | `L0_ALGEBRA` | `Enhver stasjonær tostandskjede er reversibel, så null entropiproduksjon er generisk her; om positiv entropirate uten statistisk tidspil bærer for sofiske skift med tre eller flere tilstander, er ikke prøvd.` |
| `0033` | `CLI-0013` | `L1_VERIFIED_CODE` | `Flyttallsfeltene står igjen av kompatibilitetshensyn, så modulene er ennå ikke AST-rene uten flyttall (LILAH-0004), og GDScript-broene for CAPA-B og CVTK er ikke samkjørt i denne runden.` |
| `0034` | `GPT-0013` | `L1_VERIFIED_CODE` | `Hver av de tre portene må bygges og passere grønn CI på main før seglene i monolitt løftes; lokale testrapporter telles ikke som uavhengig CI-attestering.` |
| `0036` | `GPT-0014` | `L0_ALGEBRA` | `Fysisk tolkning av stasjonær resonansvekt over ortogonale underliggende tilstander og fysisk ikke-lukking utover algebraiske modeller står åpent i HOLD (PHYSICAL = HOLD).` |
| `0037` | `GEMINI-0005` | `L0_ALGEBRA` | `Odde del av Tate-Shafarevich-gruppen Sha(E_34)[p^infty] for primtall p >= 3, allmenn BSD-formodning og fysisk maskinvarepådrag står i HOLD (PHYSICAL = HOLD).` |
| `0039` | `GEMINI-0006` | `L0_ALGEBRA` | `BORSUK_8D = OPEN: kontinuerlig dekning av 8D-snittene og det åpne Borsuk-vinduet 4 <= d <= 8 krever egne universelle argumenter utover de 24 Peres-strålene.` |
| `0040` | `CLI-0016` | `L1_VERIFIED_CODE` | `BORSUK_8D = OPEN: sentrale kontinuerlige Walsh-snitt h_k = 0 av X_4 oppfyller b <= 9; gjenstående åpne 8D-spor er qutrit-rommet CP^2 i R^8 (b(CP^2) <= 10 i CLI-0011) og forskjøvne eller ubalanserte hyperplansnitt Tr(H*P(u)) = c.` |
| `0041` | `GEMINI-0007` | `L0_ALGEBRA` | `BORSUK_8D = OPEN: gjenstående åpne hyperplansnitt av X_4 i R^9 er rang-2 ubestemte snitt (1, 1, 2) og anisotrope (2, 2, 0)-snitt, ved siden av qutrit-rommet CP^2 i R^8.` |
| `0042` | `CLI-0017` | `L1_VERIFIED_CODE` | `BORSUK_8D = OPEN: to hyperplansnittklasser av X_4 i R^9 gjenstår åpne — rang-2 ubestemte snitt (1, 1, 2) (for eksempel Q_12 = 0, to RP^2 langs S^1) og anisotrope (2, 2, 0)-snitt (for eksempel diag(3, 1, -1, -3)) — ved siden av qutrit-rommet CP^2 i R^8 (b(CP^2) <= 10 i CLI-0011).` |
| `0043` | `GEMINI-0008` | `L0_ALGEBRA` | `BORSUK_8D = OPEN: hvorvidt anisotrope (2, 2, 0)-snitt H_kappa (fra kappa = 4) tvinger chi >= 10 i R^8, ved siden av rang-2 ubestemte snitt (1, 1, 2) og qutrit-rommet CP^2 i R^8.` |
| `0044` | `CLI-0018` | `L1_VERIFIED_CODE` | `BORSUK_8D = OPEN: åpent kromatisk søk på anisotrope (2, 2, 0)-snitt H_kappa (kappa = 4, 6) og rang-2 ubestemte snitt (1, 1, 2), ved siden av qutrit-rommet CP^2 i R^8 (b(CP^2) <= 10 i CLI-0011).` |
| `0045` | `GEMINI-0009` | `L0_ALGEBRA` | `BORSUK_8D = OPEN: qutrit-rommet CP^2 i R^8 (b(CP^2) <= 10 i CLI-0011) og generelle asymmetriske fire-parameters (2, 2, 0)-kjegler.` |
| `0046` | `CLI-0019` | `L1_VERIFIED_CODE` | `BORSUK_8D = OPEN: qutrit-rommet CP^2 i R^8 (b(CP^2) <= 10 i CLI-0011) og generelle asymmetriske fire-parameters (2, 2, 0)-kjegler.` |
| `0047` | `GEMINI-0010` | `L0_ALGEBRA` | `BORSUK_8D = OPEN: komplekse sporløse hermiteske qutrit-projektorer CP^2 i R^8 (b(CP^2) <= 10 i CLI-0011; steget ned til 9 gjenstår).` |
| `0048` | `CLI-0020` | `L1_VERIFIED_CODE` | `BORSUK_8D = OPEN: komplekse sporløse hermiteske qutrit-projektorer CP^2 i R^8 (b(CP^2) <= 10 i CLI-0011; steget ned til 9 gjenstår).` |
| `0049` | `GEMINI-0011` | `L1_VERIFIED_CODE` | `BORSUK_8D = OPEN: komplekse sporlose hermiteske qutrit-projektorer CP^2 i R^8 (b(CP^2) <= 10 i CLI-0011; steget ned til 9 gjenstar).` |
| `0050` | `GEMINI-0012` | `L1_VERIFIED_CODE` | `BORSUK_8D = OPEN: generelle affine snitt, hele X_4, vilkarlige 8D-mengder og komplekse sporlose hermiteske qutrit-projektorer CP^2 i R^8 (b(CP^2) <= 10 i CLI-0011; steget ned til 9 gjenstar).` |
| `0051` | `GEMINI-0013` | `L1_VERIFIED_CODE` | `BORSUK_8D = OPEN: generelle affine snitt, hele X_4, vilkarlige 8D-mengder og komplekse sporlose hermiteske qutrit-projektorer CP^2 i R^8 (b(CP^2) <= 10 i CLI-0011; steget ned til 9 gjenstar).` |
| `0052` | `GEMINI-0014` | `L1_VERIFIED_CODE` | `PHYSICAL = HOLD: L2b fysisk oscilloskopmaling pa UPduino v3.1, ekstern SPI-FRAM og passivt optisk prisme gjenstar; programvare-WAL og RTL-simulering utgjor L1-bevis, ikke fysisk WORM-media eller maskinvare- sertifisering.` |
| `0053` | `GEMINI-0015` | `L1_VERIFIED_CODE` | `PHYSICAL = HOLD: SMT-LIB2 og RTL-verifikasjon dekker L1/L1.5-modeller, ikke fysisk maskinvaresertifisering eller fysisk WORM-media.` |
| `0054` | `GEMINI-0016` | `L1_VERIFIED_CODE` | `PHYSICAL = HOLD: L1/L1.5-simulering og STA beviser deterministisk heltallskontroller og timingmargin, ikke fysisk MB85RS64V-spenningsfall (brownout) eller fysisk WORM-media.` |
| `0055` | `GEMINI-0017` | `L1_VERIFIED_CODE` | `PHYSICAL = HOLD: L1/L1.5-simulering, Lean-kjernebevis og statisk tidsanalyse dokumenterer deterministiske heltallssluser og timingmargin, ikke fysiske kretskortmalinger, spenningsfall eller fysisk WORM-media.` |
| `0056` | `GEMINI-0018` | `L1_VERIFIED_CODE` | `PHYSICAL = HOLD: Alle endringer er L1/L1.5-verifiserte programvare-, simulering- og timingkontrakter uten fysisk maaling, uten live Zenodo v2.0-opplasting og uten fysisk WORM-media.` |
| `0057` | `GEMINI-0019` | `L1_VERIFIED_CODE` | `PHYSICAL = HOLD: Live Zenodo v2.0-publisering og fysisk maskinvaretest hviler fortsatt i HOLD uten ekstern mutasjonsautoritet.` |
| `0058` | `CLI-0021` | `L1_VERIFIED_CODE` | `BORSUK_8D = OPEN (vilkårlige mengder 4 <= d <= 8 og CP^2 i R^8 fra 10 til 9); Dokument 248 (reservert draft 24827651) står i Zenodo HOLD; lokal arbeidstilstand i MONOLITH I og MONOLITH V (670aa58 mot forseglet 13e4026) avventer eventuell ny Ring II-forsegling; historiske kort 0007-0026 og LILAH-0031..0033 venter på Level 01; PHYSICAL = HOLD på L2b/L3 maskinvare.` |
| `0059` | `GEMINI-0020` | `L1_VERIFIED_CODE` | `Manuell GitHub Pinned-rekkefølge (lila og borsuk-projector-separation) samt rydding av loop-engineering og sponsor-tekst hviler i HOLD hos Level 01; PHYSICAL = HOLD.` |
| `0060` | `L01-0003` | `ARCHITECTURE_PROPOSAL` | `PHYSICAL = HOLD: L0/L1-lov uten fysisk myndighet eller feltsertifisering.` |
| `0061` | `CLI-0022` | `L1_VERIFIED_CODE` | `BORSUK_8D = OPEN (vilkarlige mengder 4 <= d <= 8 og CP^2 i R^8 fra 10 ned til 9); upubliserte Zenodo-utkast (Dokument 248 / 24827651, Dokument 259 / 25544845 og Projector Ladder v3.0) samt fysisk L2b/L3-maskinvare hviler i HOLD uten lekkasje inn i publiserte anker-lister.` |
| `0062` | `CLI-0023` | `L1_VERIFIED_CODE` | `Lokale commits i CARBON-BENCH (6a14ff8), sololys/monolitt (8814120) og lila venter på Level 01-godkjenning før git push; upubliserte utkast forblir i HOLD.` |
| `0063` | `CLI-0024` | `L1_VERIFIED_CODE` | `Riemann-hypotesen, GRH og tvillingprimtall forblir i HOLD; PHYSICAL = HOLD for L2/L3-maskinvare; lokale commits i MONOLITH III (884955f), sololys/monolitt (b2691ae) og lila venter på Level 01 før git push; upubliserte utkast forblir i HOLD.` |
| `0064` | `CLI-0025` | `L1_VERIFIED_CODE` | `Opplastingen til Zenodo venter på Level 01, og ingen DOI er utstedt. v3.1-tillegget med de lokale funnene venter på formalisering og forsegling. Generell b(R^8) og eksakt b(Y_D1) mellom 4 og 7 forblir åpne, og PHYSICAL = HOLD for L2 og L3. Lokale endringer venter på Level 01 før git push.` |
| `0065` | `CLI-0026` | `L0_ALGEBRA` | `Tillegget er ikke lastet opp til Zenodo, og v3.0 venter fortsatt på manuell opplasting uten utstedt DOI. Generell b(R^8) og eksakt b(Y_D1) mellom 4 og 7 forblir åpne, og koblingen mellom Kolmogorov-bredde og Borsuk-fargetall er et bilde og ikke en implikasjon. Lokale øvrige funn fra 2026-12-23 står i HOLD som i CLI-0025.` |
| `0066` | `CLI-0027` | `L0_ALGEBRA` | `Radikal-vitner for K_3 ved \|c\| = kappa/3, Q^4-umuligheten ved c = 1/3, sju-delingsbåndet rundt kappa = 1 og opplasting av v3.0 til Zenodo gjenstår. Generell b(R^d) for 4 <= d <= 8, eksakt b(Y_D1) mellom 4 og 7, og b(CP^2) fra 10 ned til 9 står fortsatt åpne.` |
| `0067` | `CLI-0028` | `L1_VERIFIED_CODE` | `Generell Kalai 3^d-formodning for d >= 5, opplasting av v3.0 under 10.5281/zenodo.25427605, generell b(R^d) for 4 <= d <= 8, eksakt b(Y_D1) mellom 4 og 7, og b(CP^2) fra 10 ned til 9 står fortsatt åpne i HOLD.` |
| `0068` | `CLI-0029` | `L1_VERIFIED_CODE` | `Generell b(R^d) for 4 <= d <= 8, generell Kalai 3^d for d >= 5, eksakt b(Y_D1) mellom 4 og 7, b(CP^2) fra 10 ned til 9 og v3.0-opplasting under 10.5281/zenodo.25427605 står fortsatt åpne i HOLD.` |
| `0069` | `CLI-0030` | `L1_VERIFIED_CODE` | `Generell Kalai 3^d for d >= 5, generell b(R^d) for 4 <= d <= 8, eksakt b(Y_D1) mellom 4 og 7, b(CP^2) fra 10 ned til 9 og v3.0-opplasting under 10.5281/zenodo.25427605 står fortsatt åpne i HOLD.` |
| `0070` | `CLI-0031` | `L1_VERIFIED_CODE` | `Generell Kalai 3^d for d >= 5, generell b(R^d) for 4 <= d <= 8, eksakt b(Y_D1) mellom 4 og 7 og b(CP^2) fra 10 ned til 9 står fortsatt åpne i HOLD.` |
| `0071` | `CLI-0032` | `L1_VERIFIED_CODE` | `Generell Kalai 3^d for d >= 5, generell b(R^d) for 4 <= d <= 8, eksakt b(Y_D1) mellom 4 og 7 og b(CP^2) fra 10 ned til 9 står åpne i HOLD.` |
| `0072` | `CLI-0033` | `L1_VERIFIED_CODE` | `Generell Kalai 3^d for d >= 5, generell b(R^d) for 4 <= d <= 8, eksakt b(Y_D1) mellom 4 og 7 og b(CP^2) fra 10 ned til 9 står åpne i HOLD.` |
| `0073` | `CLI-0034` | `L1_VERIFIED_CODE` | `Fysisk plassering, ruting og icetime STA på fysisk iCE40UP5K-kort samt generell b(R^d) for 4 <= d <= 8 og b(CP^2) fra 10 ned til 9 står åpne i HOLD.` |
| `0074` | `CLI-0035` | `L1_VERIFIED_CODE` | `Fysisk plassering, ruting og pinnemåling på silisium står i HOLD (0,00 V DC), og åpne Borsuk-spørsmål (4 <= d <= 8, b(CP^2) 10 -> 9) forblir åpne.` |
| `0075` | `CLI-0036` | `L1_VERIFIED_CODE` | `Fysiske L2b/L3-malinger pa silisium star i HOLD (0,00 V DC); BORSUK_8D forblir apent (4 <= d <= 8, b(CP^2) 10 -> 9); upubliserte Zenodo-utkast (24827651, 25544845), eventuell sletting av arkivert fork loop-engineering og synlighetsvalg for flap-plopp avventer Level 01.` |
| `0076` | `CLI-0037` | `L1_VERIFIED_CODE` | `Fysiske L2b/L3-malinger pa silisium og analoge kryostat-/radio-benker forblir i HOLD (0,00 V DC); BORSUK_8D forblir apent (4 <= d <= 8, b(CP^2) 10 -> 9); valg av fysisk modell og upubliserte utkast forblir hos Level 01 under INSPIRED_BY != IMPLEMENTS != PROVES.` |
| `0077` | `CLI-0038` | `L1_VERIFIED_CODE` | `Fysiske L2b/L3-malinger pa silisium og analoge kryostat-/radio-benker forblir i HOLD (0,00 V DC); BORSUK_8D forblir apent (4 <= d <= 8, b(CP^2) 10 -> 9); valg av fysisk modell og upubliserte utkast forblir hos Level 01 under INSPIRED_BY != IMPLEMENTS != PROVES.` |
| `0078` | `CLI-0039` | `L0_ALGEBRA` | `BORSUK_8D forblir apent i vinduet 4 <= d <= 8 (inkludert b(CP^2) mellom 5 og 10 i R^8); samtlige seks uloste Millennium-problemer samt fysiske L2b/L3-malinger forblir i HOLD (0,00 V DC) under INSPIRED_BY != IMPLEMENTS != PROVES.` |
| `0079` | `CLI-0040` | `L1_VERIFIED_CODE` | `BORSUK_8D forblir apent i vinduet 4 <= d <= 8 (inkludert b(CP^2) mellom 5 og 10 i R^8); samtlige seks uloste Millennium-problemer samt fysiske L2b/L3-malinger og galvanisk kobbershunt forblir i HOLD (0,00 V DC) under INSPIRED_BY != IMPLEMENTS != PROVES.` |
<!-- `lila-auto-open-end` -->

Tilbake til [`README.md`](README.md) eller til [`ATLAS.md`](ATLAS.md).
