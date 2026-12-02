# Escape from Tarkov (EFT) environment / level design research

Prepared for ZODIAC WORLD-001 (research date 2026-12-02). Web research only.

**Conventions.** `SOURCED [Sn]` = figure read on the page listed as `Sn` in the Sources list at the end. `ESTIMATE` = my own derivation, labelled with its basis. `not found` = no source located. Source quality is noted because most per-map facts come from community guide sites, not from Battlestate Games (BSG). The official wiki (fandom) returned HTTP 403 to every fetch, so only its search-result snippets were seen (S26, S27). Community sites disagree on extract counts (see "Count discrepancies"). Patch level of most pages: 1.1.x - 1.3.x (2026).

## 0. Global facts about the EFT map set

- EFT has 13 locations; the data-driven site S1 lists 16 entries once variants (Night Factory, Ground Zero 21+, Lab Dark) are counted. SOURCED [S1] (snippet from search; the 10 maps in this task are all in its table).
- BSG's own description of its workflow: the team planned "the whole region, down to the finest details possible" (terrain, buildings, infrastructure, facilities, landmarks) and then divided it into raid maps. A location is made as: sketch + detailed concept -> architectural layout -> playable blockout and testing -> prop production -> placement by area -> final polish. Up to ten level designers and environment artists worked on locations. SOURCED [S14].
- Real-world prototypes: Russian-language forum posts say Interchange resembles the Mega Parnas mall in St Petersburg and that Streets resembles Moscow's New Arbat area. These are fan observations, not developer statements. SOURCED-as-anecdote [S30]. A blog (S31, snippet only) says the setting is based on St Petersburg and Sestroretsk; treat as low reliability.
- Map area: PCGamesN reports that "some Tarkov maps can cover as much as 800,000 square meters" (no per-map split). SOURCED [S16]. A 2015 pre-release article described the open city as "16 square kilometers" (a design intent that did not ship as one map). SOURCED [S17]. An SEO site claims Woods is "over 11 square kilometers"; this contradicts S16 and I treat it as unreliable [S29].
- Per-map dimensions in metres: **not found** in any consulted source. Several community articles note that multi-level maps (Reserve, Streets, Lab) have more accessible area than their footprint suggests (snippet of S32, not fetched).
- Streets of Tarkov was described by BSG's director as "enormous", with "unparalleled verticality", up to 100 entities (players + NPCs) live at once, and a staged rollout (centre first, suburbs later). SOURCED [S15] (reported interview, secondary article).

## 1. Customs

| Field | Finding |
|---|---|
| Raid time / players | 35 min; 10-12 PMC. SOURCED [S1][S2][S26] |
| Dimensions | not found |
| Character | Industrial zone adjacent to the factory area: customs terminal, fuel storage, offices, dorms, many other facilities [S28]. Described by one fan write-up as "a big rectangle" with many landmarks along the way [S18]. |
| Extracts | Counts vary: 10 PMC / 1 shared / 17 Scav (S1); 11 PMC / 16 Scav / 1 co-op (S2); 26 (S25); 28 (tarkovwiki, snippet). Types: always-open road/gate exits; **paid vehicle** (Dorms V-Ex); **co-op** (Boiler Room Basement, PMC + Scav together); **conditional** (ZB-1013 needs the power switch; Railroad Passage needs a signal flare; Smugglers' Boat and Smugglers' Bunker ZB-1012 need a note with code word "Voron"); no keycard extract mentioned. SOURCED [S2][S12] |
| Transits | 4 transit exits. SOURCED [S1] |
| Landmarks / districts | Dorms (2-3 storey buildings, many marked rooms, frequent PvP); Stronghold (fortified area); Crackhouse (multi-room fighting house); New Gas Station and Old Gas Station; Construction (unfinished buildings); Trailer Park; Boiler Room; Warehouse 4 and the factory area; ZB-1011 and ZB-1012 underground bunkers used as extracts; rocks and the hill above New Gas as sniper spots. SOURCED [S2][S12] |
| Verticality / underground | Dorms are multi-storey; bunker extracts (ZB-1011/1012) and Boiler Room Basement are the underground elements. Overall vertical complexity is low compared with Reserve/Streets. SOURCED [S2][S12] |
| Bosses / NPC zones | Reshala 60% (Dorms, New Gas Station or Stronghold); Stronghold can host the Goons and Cultist Priest + 4 Cultists; Partisan roams. SOURCED [S2] |
| Locked rooms | 36 different keys on the map; 17 quests need a key; 18 keys are for Dorms rooms (Dorms are the key-heavy zone). Total locked-door count: not found. SOURCED [S2] |
| Why it feels real | Functional industrial/administrative adjacencies (terminal, fuel, offices, dorms for workers, a stalled construction site) and distinct named clusters that give a navigation vocabulary. Interpretation, supported by S18. |

## 2. Reserve

| Field | Finding |
|---|---|
| Raid time / players | 40 min; 9-11 PMC. SOURCED [S1][S3][S21] |
| Dimensions | not found |
| Character | A secret Federal Reserve military base with a bunker network underneath; moving between surface and underground is central to navigation. SOURCED [S3] |
| Extracts | 11 named exits (S3, S21): Armored Train (shared, timed); Heating Pipe, Hole in the Wall by the Mountains, Checkpoint Fence, Depot Hermetic Door (Scav); Exit to Woods (needs Minefield map), Cliff Descent, D-2 (needs a switch); Sewer Manhole; Bunker Hermetic Door (switch); Scav Lands (co-op). Armored Train is single-use, appears with 16-12 min left and stays 7 min; Bunker Hermetic Door stays open 4 min. SOURCED [S3][S21]. S1 counts 3 PMC / 4 shared / 4 Scav. |
| Transits | 3 transit exits (Customs, Woods, Lighthouse). SOURCED [S1][S3] |
| Landmarks / districts | K buildings (warehouses), White Knight (repair building), Black Bishop and Black Pawn (barracks, in S21), Storage Bunker, Command Bunker, D-2 bunker network, underground depot warehouses, armored train station, an observatory-dome sniper post and underground parking (S18). SOURCED [S3][S18][S21] |
| Verticality / underground | Strongly layered: aboveground barracks vs underground bunker and warehouses; D-2 lever triggers a Raider group. Floor counts: not found. SOURCED [S3][S21] |
| Bosses / NPC zones | Glukhar 60% (K Buildings, White Knight, Barracks, Storage Bunker) with six guards; Raiders 40% in groups of 2-3 at K Buildings and Command Bunker. SOURCED [S3] |
| Locked rooms | 31 keys, all RB-series; 6 quests need a key. SOURCED [S3] |
| Why it feels real | A base has a believable hierarchy (barracks, repair, storage, command), wear and traces of occupation; the train/bunker extracts are tied to plot infrastructure. Interpretation of S18. |

## 3. Interchange

| Field | Finding |
|---|---|
| Raid time / players | 40 min; 11-15 PMC. SOURCED [S1] |
| Dimensions | not found |
| Character | Centred on the ULTRA shopping mall with a power station, parking garage and surrounding ground. SOURCED [S4][S19] |
| Extracts | 9 entries in S4 (6 PMC, 2 Scav, 1 shared) and 6/1/2 in S1. Types: paid vehicle (Power Station V-Ex); switch-activated (Saferoom Exfil); co-op (Scav Camp); flare (Path to River); open PMC+Scav exits (Railway, Emercom Checkpoint, Hole in the Fence). No keycard extract. SOURCED [S4] |
| Transits | 2. SOURCED [S1] |
| Landmarks | OLI, IDEA, Goshan, Kiba Arms, mall central area; Techlight on the 2nd floor; EMERCOM medical unit; Power Station; underground parking with a Tagilla hideout beneath the mall. SOURCED [S4][S19] |
| Verticality / underground | Several levels in the mall plus underground car park and utility tunnels; most fights are indoor, close range. Floor count: not found. SOURCED [S4][S19] |
| Bosses / NPC zones | Killa 60% (Center, OLI, IDEA, Goshan; Center most common; 890 HP, no escorts); Tagilla 35% (any store corridor). SOURCED [S4] |
| Locked rooms | 13 keys; 3 quests need a key. Kiba Arms (best weapon loot) needs an outer-door key AND an inner-grate key (two-stage lock). SOURCED [S4] |
| Design note | A fan article says the perimeter used to feel "flat and exposed", pushing players to stay in the mall; a later expansion added hilly terrain, foliage and a village/FOB with a flare extract to break lines of sight. SOURCED [S19] |

## 4. Streets of Tarkov

| Field | Finding |
|---|---|
| Raid time / players | 40 min; 12-16 PMC (highest of all maps). SOURCED [S1][S5] |
| Dimensions | not found (BSG's director calls it "enormous" [S15]; a pre-release article said it would be the largest map per square metre of playing area, snippet only [S33]). |
| Character | City centre: office blocks, apartments, hotels, shopping mall, restaurant, car dealership, construction, underground garage. SOURCED [S5][S18][S22] |
| Extracts | S1: 11 PMC / 1 shared / 7 Scav; S5: 12 PMC / 8 Scav / 1 co-op; S25: 19. Types: paid taxi V-Ex (base fare 5,000 RUB per person, up to four players); flare extracts (Courtyard, Klimov Street); code-word note extract (Smugglers' Basement, note "Onyx", dropped by Kaban at 70%); co-op (Pinewood Basement); an elevator extract (Stylobate, behind the bar on Beluga's third floor); sewer/catacomb/crane/crash-site exits. SOURCED [S5][S22] |
| Transits | 3 (Ground Zero, Interchange, The Lab). SOURCED [S1][S5] |
| Landmarks | LexOs car dealership, Klimov Shopping Mall, Concordia apartments, Pinewood Hotel, Ministry of the Interior Academy, Beluga restaurant, Cardinal apartment complex, Primorsky Avenue, Expo Checkpoint. SOURCED [S5][S22] |
| Verticality / underground | "Unparalleled verticality" (rooftops, skybridge); Sewer River, catacombs, basements. SOURCED [S15][S22]. Rooms and signs of damage make it read as "a real society disrupted by war" [S18]. |
| Bosses / NPC zones | Kaban 60% (car dealership; 4 guards + 2 special guards + 1-2 snipers; 1,300 HP); Kollontay (Klimov mall or Academy; 1,055 HP). SOURCED [S5] |
| Locked rooms | 48 keys, 19 quests need a key (both the highest of any map in S5). The Primorsky 46-48 skybridge key serves three quests. SOURCED [S5] |
| Production note | Reported performance difficulty of a huge, dense, vertical map. SOURCED [S15] |

## 5. Ground Zero

| Field | Finding |
|---|---|
| Raid time / players | 30 min; 9-10 PMC (standard, level cap 20); "21+" variant 9-12. SOURCED [S1][S10] |
| Dimensions | not found |
| Character | Office towers around the TerraGroup headquarters; early-game map holding the opening quests of four traders. No boss in the standard version. SOURCED [S10] |
| Extracts | 9 (4 PMC / 1 Scav / 4 shared). Includes paid vehicle (Police Cordon V-Ex), flare (Mira Ave), code-word note (Tartowers Sales Office, "Adaptation"), co-op (Scav Checkpoint, Pinewood Basement), open shared exits. SOURCED [S10] |
| Transits | 1 (Streets). SOURCED [S1] |
| Landmarks | TerraGroup science office, Unity Credit Bank, Horse restaurant, underground parking. SOURCED [S10] |
| Locked rooms | 5 keys; only 1 quest needs a key. SOURCED [S10] |
| Design role | Onboarding territory: low lock count, no boss, quests of all four early traders in one place. SOURCED [S10] |

## 6. Woods

| Field | Finding |
|---|---|
| Raid time / players | 35 min; 10-14 PMC. SOURCED [S1][S6][S28] |
| Dimensions | not found (an SEO page claims >11 km2; unreliable [S29]) |
| Character | Wide forest, sparse buildings, long sightlines, mostly ranged fights; difficulty rated Easy. Fan analysis: woods, rocks and mountains create sniper positions; water limits traversal; expanded villages add a sense of isolation. SOURCED [S6][S18] |
| Extracts | S1: 7 PMC / 3 shared / 8 Scav; S6: 20 (9 PMC, 10 Scav, 1 co-op); S25: 18. Types: paid vehicle (Bridge V-Ex); flare (Power Line Passage); map-gated (Railway Bridge to Tarkov needs the Minefield map); co-op (Friendship Bridge); roadblocks, bunkers and the like. No keycard extract. SOURCED [S1][S6] |
| Transits | 4 (Factory, Reserve, Lighthouse, Customs). SOURCED [S1][S6] |
| Landmarks | Lumber Mill / Old Sawmill, Northwest Scav Bunker, Rundown/Sunken Village, Railway Bridge to Tarkov, Train Depot, Emercom Base, UN and RUAF roadblocks, ZB-014/ZB-016 bunkers. SOURCED [S6][S28] |
| Bosses / NPC zones | Shturman 60% at Lumber Mill with 2-4 guards (812 HP, always drops his stash key); Cultist Priest 20% with four Cultists west of Lumber Mill or in the village; Goons 20% at the Scav Bunker; Partisan 25%. SOURCED [S6] |
| Locked rooms | Only 4 keys; 2 quests need a key. SOURCED [S6] |

## 7. Shoreline

| Field | Finding |
|---|---|
| Raid time / players | 45 min (longest of the ten); 10-14 PMC. SOURCED [S1][S27] |
| Dimensions | not found |
| Character | Centred on the Health Resort (West Wing and East Wing) with coastline, pier, greenhouses, weather station, sunken village, HEP station; port terminal feature. SOURCED [S7][S27] |
| Extracts | S1: 11 PMC / 1 shared / 7 Scav; S7: 19 (11 PMC, 7 Scav, 1 co-op); S25: 18. Types: paid vehicle (Road to North V-Ex); code-word note (Mountain Bunker, "Heartbeat", from Sanitar); co-op (Smugglers' Path); boat, tunnel, cliff, railway exits. SOURCED [S1][S7] |
| Transits | 4 (Lighthouse, Terminal, The Labyrinth, ...). SOURCED [S1][S7] |
| Verticality / underground | Resort is multi-floor (room numbers up to 328 appear in quest keys); Admin Basement and Mountain Bunker are underground exits. SOURCED [S7] |
| Bosses / NPC zones | Sanitar 60% (Pier or Greenhouses, 2-4 guards, 1,270 HP); Cultist Priest ~17% (resort wings or NE of Sunken Village); Goons 20% at Weather Station; Partisan 25%. SOURCED [S7] |
| Locked rooms | 32 keys; 26 are Health Resort rooms; 9 quests need a key. SOURCED [S7] |

## 8. Lighthouse

| Field | Finding |
|---|---|
| Raid time / players | 40 min; 10-12 PMC. SOURCED [S1][S8][S23] |
| Dimensions | not found |
| Character | Cape Dalniy: coastal main road, water treatment plant, mountain chalets, lighthouse island/peninsula, substation; BTR vehicle patrols the road. SOURCED [S8][S23] |
| Extracts | S8: 12 (5 PMC / 5 Scav / 2 shared); S1: 5 / 2 / 5. Types: paid vehicle (Road to Military Base V-Ex, single use); map-gated (Passage by the Lake needs Minefield map); co-op (Side Tunnel); timed train (Armored Train arrives with 20-15 min left, stays 7 min); not every PMC spawn gets Southern Road/Northern Checkpoint. SOURCED [S8][S23] |
| Transits | 4 (Shoreline, Reserve, Woods, Icebreaker); using one disables all other extracts. SOURCED [S1][S8] |
| Landmarks | Water treatment plant (most map quests), chalets, lighthouse island, main road, UN checkpoint added mid-road, hovercraft stop at the water-cottage pier. SOURCED [S8][S20][S23] |
| Verticality / underground | Mountain slopes; patch 1.1.5.0 added mountain underground passages and a tunnel through the cliffs. SOURCED [S20][S23] |
| Bosses / NPC zones | Zryachiy 100% on the island (1,655 HP); Rogues 100%, moved from the water plant to the chalets in 1.1.5.0; Partisan 25%; Goons 20% at the chalet. SOURCED [S8] |
| Locked rooms | 19 keys; 7 quests need a key; one key opens 8 locked containers rather than a door. SOURCED [S8] |
| Rework rationale | BSG's 2026 rework (as reported): isolate PMC spawns so players do not spawn near each other; add cliffs, rocks and vegetation for cover at raid start; add a mid-road checkpoint for cover; remove landmines except boundary and island; relocate the hostile faction to the chalets so the quest-heavy plant is less lethal. A player post (snippet only) complained of spawn camping and sniping at the primary paths/chokepoints [S34]. SOURCED [S20]. |

## 9. Factory

| Field | Finding |
|---|---|
| Raid time / players | 20 min; 7-8 PMC (shortest and smallest). SOURCED [S1][S9] |
| Dimensions | not found ("Tarkov's smallest map", S9) |
| Character | Enclosed buildings of the Polikhim plant: tight corridors, narrow stairwells, courtyard, cellars. Fan note: an intentional exception to the larger-map pattern, built for close-quarters combat. SOURCED [S9][S18] |
| Extracts | S9: 7 PMC / 3 Scav; S1: 6 / 1 / 2; S25: 9. Gate-based exits; Smugglers' Passage needs note "Ark". SOURCED [S9] |
| Landmarks | Med Tent, Cellars, Courtyard, Office, Camera Bunker, numbered gates. SOURCED [S9] |
| Bosses / locks | Tagilla 35% (any Scav spawn, no escorts). Keys: 2 (one opens 3 doors, one keycard opens 1 door). SOURCED [S9] |

## 10. The Lab

| Field | Finding |
|---|---|
| Raid time / players | 30 min; 8-10 PMC. SOURCED [S1][S11] |
| Dimensions | not found |
| Character | TerraGroup's underground research complex with basement, first and second floors; clean, abandoned spaces; no Scavs, only Raider AI; entry requires a keycard (paid/risked cost). SOURCED [S11][S18] |
| Extracts | 7 (4 PMC / 3 shared). Switch-powered: Hangar Gate, Parking Gate, Sewage Conduit (drains the channel), three elevators (must be powered). Ventilation Shaft needs no switch but cannot be used with a backpack. SOURCED [S11] |
| Transits | 1 (Streets). SOURCED [S1][S11] |
| NPC zones | Timed Raider groups: 60% on the 2nd floor at 5 min and on the 1st floor at 15 min; two basement groups at 45% around minutes 7 and 13; further groups triggered by switches. SOURCED [S11] |
| Locked rooms | 12 keycards/keys listed; colour-coded keycards (Red/Green/Yellow/Blue/Violet) each open 1 door; Black keycard opens 4 doors; arsenal, manager's office, weapons testing area and residential unit have their own keys. SOURCED [S11] |

## 11. Cross-map observations

- Transit network: Ground Zero <-> Streets <-> Interchange / Lab; Customs <-> Factory, Reserve, Interchange, Shoreline; Woods <-> Factory, Customs, Reserve, Lighthouse; Shoreline <-> Lighthouse, Terminal, Labyrinth. Maps are separate raids but narratively one region. SOURCED [S1][S2][S3][S5][S6][S7][S8]
- Extract taxonomy used across maps: always-open; side-specific (PMC vs Scav); conditional on an action (switch, flare, minefield map, note with code word); co-op (PMC + Scav together); paid vehicle; timed (armored train); backpack-restricted (Lab vent); keycard is a *map-entry* cost (Lab) rather than an extract type. SOURCED [S2][S3][S4][S5][S8][S11][S13]
- Boss placement: bosses are anchored to a named landmark with a spawn probability (Reshala 60% Customs, Glukhar 60% Reserve, Killa 60% Interchange, Shturman 60% Woods, Sanitar 60% Shoreline, Kaban 60% Streets; Zryachiy 100% Lighthouse). SOURCED [S2][S3][S4][S5][S6][S7][S8]
- Key density tracks the building type: dense room-key clusters sit in residential/hotel/resort buildings (Dorms 18 keys; Health Resort 26 keys), not in open terrain. SOURCED [S2][S7]

### Count discrepancies (do not copy a single number)
Customs 24-28 extracts; Streets 19-20; Woods 18-20; Shoreline 18-19; Interchange 8-9; Reserve 10-11; Lighthouse 11-12; Factory 9-10. Each site counts per-side exits, shared exits and transits differently. SOURCED [S1][S2][S4][S5][S6][S7][S8][S9][S25] (also tarkovwiki.com snippets).

## 12. Design principles (synthesis)

Each principle: statement -> evidence/inference. "Inference" = my synthesis from the sourced facts above, not a developer quote.

1. **Plan the region first, cut raid maps second.** Design a coherent geography (terrain, infrastructure, landmarks) and then slice playable territories. Evidence: BSG workflow [S14]. Action: author a regional master map even if only one slice ships.
2. **Run the full production ladder per location**: concept -> architectural layout -> playable blockout -> playtest -> props -> placement -> polish. Do not decorate before the blockout is play-tested. [S14]
3. **One signature landmark cluster per quadrant.** Every map has a named cluster that doubles as a navigation word (Dorms, Stronghold, Resort, K Buildings, Mall, Lumber Mill). Give each ZODIAC district a unique silhouette and a one-word name. [S2][S3][S6][S7]
4. **A single dominant "heart" plus an outer ring that matters.** Interchange's mall dominated the raid because its perimeter was flat and empty; adding cover, terrain and a village made the outside viable. Design the outer ring with POIs, cover and an extract, not as filler. [S19][S24]
5. **Give every spawn at least two viable opening routes and every high-value area at least three entry directions** (this is a published design-framework rule, not EFT data). [S24]
6. **Chokepoints plus bypasses.** Expect 1-3 convergence zones that account for most player fights (the guide estimates 70%); put a loop, a flank or a vertical bypass next to each. Estimate-grade evidence. [S13] Inference: build each chokepoint with a bypass of different risk.
7. **Loot-risk gradient.** Sparse near spawn (0-150 m), denser along approach corridors (150-400 m), concentrated at the central POI, rising again near extracts. Guide-site figure, not BSG data. [S13] Qualitative tiers (low / medium / high risk) per district. [S24]
8. **Spawn-to-extract crossing paths.** Opposing spawns form 3-7 paired clusters along the long axis; opposing PMCs are predicted 100-150 m away within ~30 s. Keep spawn-to-spawn contact out of the first 10-20 s unless the zone is meant to be hot. [S13][S24] Lighthouse's rework isolated spawns for exactly this reason. [S20]
9. **Layered extract taxonomy.** Mix always-open, conditional (switch/flare/item), co-op, paid vehicle and timed exits so that each raid ends with a decision. Use 7-11 PMC-side exits on 10-14-player maps (see Numbers). [S1][S2][S5][S8]
10. **Make extracts discoverable but costly to camp**: separate them from high-value areas, give multiple approaches, cover and exposed stretches. [S24]
11. **Locked high-value rooms, but gate by building function.** Room keys cluster where rooms exist (Dorms 18, Resort 26, Interchange stores). Use two-stage locks for the best loot (Kiba Arms outer door + inner grate). [S2][S7][S4]
12. **Layered interiors.** Real buildings have corridors, stairs, back-of-house, basements and roof access; give high-value POIs at least two retreat directions and a short loop instead of a maze or open hall. [S24][S4][S22]
13. **Verticality as a first-class route type**: underground (Reserve bunker, Lighthouse cliff tunnel), rooftops/skybridges (Streets), elevators (Streets Stylobate, Lab). Each vertical layer should have a different risk/information profile (sound carries vertically). [S3][S15][S20][S13]
14. **Vary map identity on purpose.** Factory = close quarters and 20 min; Woods = long sightlines; Interchange = indoor mall; Lab = sealed, keycard-gated; Streets = dense and vertical. Do not clone one layout formula. [S9][S18]
15. **Match raid length and player count to area, with a fast and a slow map in the roster.** Observed range: 20-45 min and 7-16 players. [S1]
16. **A newcomer map.** Ground Zero has no boss, few locks (5 keys, 1 quest key) and the opening quests of four traders. Provide one low-lock, low-lethality territory. [S10]
17. **Faction/NPC zones tied to places, with probabilities.** Anchor each boss to 2-4 named landmarks with a spawn chance (mostly 60%, 100% for the signature boss) so raids differ without changing geometry. [S2]-[S8]
18. **Environmental storytelling through function and wear.** Barracks, repair, storage and command on a base; broken signage, damaged rooms in a city; clean abandoned labs. Players read the history without exposition. [S18]
19. **Natural, plausible boundaries.** Water, cliffs, rail lines, roadblocks and minefields close the map; minefield-marked maps and an optional minefield map as an extract condition make the edge part of play. [S6][S3][S8][S20]
20. **Sound and sightline design.** Hard surfaces and corners bend sound by roughly 60-90 degrees; use materials and layout to make information partial. Guide-site claim. [S13]
21. **Combat distance bands** for blockouts: 0-15 m close, 15-35 m short-medium, 35-80 m medium-long, >80 m long; a cover or pause point every 15-30 m. Design-framework figures, not EFT measurements. [S24]
22. **Allow staged growth.** Release the dense centre first and extend the suburbs later (Streets); rework maps on telemetry-visible problems (Lighthouse spawn camping, Interchange perimeter). [S15][S20][S19]
23. **Budget performance from day one for large dense maps.** BSG used LODs, imposters, constrained draw calls, reuse, atlases and culling scripts, and noted large-map cost (Lighthouse launch performance issues, Streets optimisation difficulty). [S14][S15]
24. **Plan transits as part of the world.** Adjacent maps connect by named exits, giving the territory a coherent regional geography across raids. [S1][S3][S5]
25. **Use real-world urban/industrial references for adjacency logic** (mall + car park + substation; barracks + repair + storage), while keeping the fiction original. Anecdotal evidence for EFT [S30]; apply as method, not as a data claim.

## 13. Numbers worth copying

Source keys resolve to URLs in the Sources list. All values below are in game raid terms. "est." is mine.

| Metric | Value | Status |
|---|---|---|
| Raid time range, 10 maps | 20 min (Factory) - 45 min (Shoreline); modal 40 min | SOURCED [S1] |
| Raid time by map | Customs 35, Factory 20, Ground Zero 30, Interchange 40, Lighthouse 40, Reserve 40, Shoreline 45, Streets 40, Woods 35, Lab 30 | SOURCED [S1] |
| Players (PMC) by map | Customs 10-12, Factory 7-8, Ground Zero 9-10 (21+: 9-12), Interchange 11-15, Lighthouse 10-12, Reserve 9-11, Shoreline 10-14, Streets 12-16, Woods 10-14, Lab 8-10 | SOURCED [S1] |
| Largest map area | up to 800,000 m2 for some maps | SOURCED [S16] |
| Per-map area / dimensions | not found | not found |
| Same 800,000 m2 as a square | about 894 m x 894 m (about 56 x 56 Minecraft chunks at 1 block = 1 m) | ESTIMATE (arithmetic on S16) |
| Players per 100,000 m2 if a map were at the 800,000 m2 upper bound | roughly 1.25-2.0 (10-16 PMC); real density on smaller maps is higher; excludes AI | ESTIMATE |
| Extracts per map (PMC / both / Scav), S1 | Customs 10/1/17; Factory 6/1/2; Ground Zero 4/4/1; Interchange 6/1/2; Lighthouse 5/2/5; Reserve 3/4/4; Shoreline 11/1/7; Streets 11/1/7; Woods 7/3/8; Lab 4/3/0 | SOURCED [S1] |
| Total extracts per map, S25 | Customs 26, Factory 9, Woods 18, Shoreline 18, Reserve 10, Lighthouse 11, Interchange 8, Lab 7, Ground Zero 7, Streets 19 (133 total) | SOURCED [S25] |
| Transit exits | Customs 4, Factory 3, Ground Zero 1, Interchange 2, Lighthouse 4, Reserve 3, Shoreline 4, Streets 3, Woods 4, Lab 1 | SOURCED [S1] |
| Key-locked content (keys / quests needing a key) | Customs 36 / 17; Reserve 31 / 6; Interchange 13 / 3; Streets 48 / 19; Woods 4 / 2; Shoreline 32 / 9; Lighthouse 19 / 7; Factory 2 / quest count not stated (key used in 2 quests, keycard in 1); Ground Zero 5 / 1; Lab 12 keycards-keys | SOURCED [S2][S3][S4][S5][S6][S7][S8][S9][S10][S11] |
| Room keys clustered in one building | Dorms (Customs) 18 keys; Health Resort (Shoreline) 26 keys | SOURCED [S2][S7] |
| Locked-door count per map | not found (only "doors per key" in tables) | not found |
| Boss chance | Reshala 60, Glukhar 60, Killa 60, Shturman 60, Sanitar 60, Kaban 60, Tagilla 35 (Interchange, Factory), Zryachiy 100, Partisan 25, Goons 20 | SOURCED [S2]-[S9] |
| Concurrent entities on Streets | up to 100 (players + NPCs) | SOURCED [S15] (reported interview) |
| Armored train timing | Reserve appears 16-12 min left, stays 7 min; Lighthouse appears 20-15 min left, stays 7 min | SOURCED [S21][S23] |
| Spawn-pair prediction | opposing PMC about 100-150 m away in about 30 s; 3-7 paired spawn clusters | SOURCED [S13] (guide site, not BSG) |
| Loot-density bands | 0-150 m sparse; 150-400 m denser; central POI concentrated | SOURCED [S13] (guide site) |
| Convergence zones | 1-3 chokepoints, roughly 70% of PMC fights | SOURCED [S13] (guide estimate) |
| Combat distance bands | 0-15 / 15-35 / 35-80 / >80 m | SOURCED [S24] (framework, not EFT) |
| BSG location team size | up to 10 level designers + environment artists per location | SOURCED [S14] |
| Texture-memory hint | removing a few distant props can save 10-15 MB VRAM each | SOURCED [S14] |
| Extract target for a 10-14 player ZODIAC map | 8-12 PMC-usable exits including 2-3 conditional, 1 co-op, 1 paid | ESTIMATE (derived from S1/S2/S5/S6/S7) |
| Key-locked rooms target | 15-35 keys on a dense map; 2-5 on a sparse outdoor map | ESTIMATE (derived from S2-S9 range 2-48) |

## 14. Gaps and caveats

- No official dimension data; any ZODIAC scale decision must use the 800,000 m2 upper bound as the only anchor, or play-test blockouts.
- Extract and key counts come from third-party sites that disagree by 1-4 entries and track different patches.
- Several principles (5, 6, 7, 8, 20, 21) come from a guide site or a design whitepaper that explicitly says its numbers are framework values, not telemetry; use them as starting targets, not as facts about EFT.
- The Medium analyses (Fischer; Sidharth Nair) and the official wiki, namu.wiki, minecraft-style pages could not be fetched (HTTP 403/503).

## Sources

(Consulted by fetch unless marked "snippet" = seen only in search-result text.)

- S1 https://senseos.gg/guides/escape-from-tarkov/tarkov-maps/
- S2 https://tarkovkit.com/en/guides/map-guide/customs
- S3 https://tarkovkit.com/en/guides/map-guide/reserve
- S4 https://tarkovkit.com/en/guides/map-guide/interchange
- S5 https://tarkovkit.com/en/guides/map-guide/streets-of-tarkov
- S6 https://tarkovkit.com/en/guides/map-guide/woods
- S7 https://tarkovkit.com/en/guides/map-guide/shoreline
- S8 https://tarkovkit.com/en/guides/map-guide/lighthouse
- S9 https://tarkovkit.com/en/guides/map-guide/factory
- S10 https://tarkovkit.com/en/guides/map-guide/ground-zero
- S11 https://tarkovkit.com/en/guides/map-guide/the-lab
- S12 https://www.goontrackertarkov.com/guides/customs-map-guide
- S13 https://guildorder.com/games/tarkov/guides/map-reading-principles
- S14 https://80.lv/articles/escape-from-tarkov-game-tech-overview
- S15 https://insider-gaming.com/streets-of-tarkov-update-nikita/
- S16 https://www.pcgamesn.com/escape-from-tarkov/fragmentary-order-maps-4x-bigger
- S17 https://www.gamepressure.com/newsroom/escape-from-tarkov-is-a-russian-response-to-the-division/z6114
- S18 https://vocal.media/gamers/tarkov-s-map-design-is-perfect-here-s-why
- S19 https://vocal.media/gamers/interchange-received-tarkov-s-best-expansion-here-s-why
- S20 https://insider-gaming.com/tarkov-lighthouse-update-revealed-battlestate/
- S21 https://escapefromtarkov.party/en/maps/reserve/
- S22 https://escapefromtarkov.party/en/maps/streets-of-tarkov/
- S23 https://escapefromtarkov.party/en/maps/lighthouse/
- S24 https://raw.githubusercontent.com/momowangOUO/extraction-shooter-map-level-design-whitepaper/main/README.en.md
- S25 https://tarkov.innerpulse.net/
- S26 https://escapefromtarkov.fandom.com/wiki/Customs (snippet only; fetch returned 403)
- S27 https://escapefromtarkov.fandom.com/wiki/Shoreline (snippet only)
- S28 https://tarkov.dev/map/woods?lng=en and https://tarkov.dev/maps (snippets only; map blurbs, Woods duration/players/landmark names)
- S29 https://www.playescapefromtarkov.com/escape-from-tarkov-woods/ (snippet only; unreliable)
- S30 https://www.playground.ru/escape_from_tarkov/forum/realnye_prototipy_lokatsij-1574886 (snippet only; forum)
- S31 https://gamequery.blog/what-city-is-tarkov-based-on (snippet only; low reliability)
- S32 https://mosqueras.com/size-of-every-tarkov-map/ (snippet only; page unreadable)
- S33 https://omninesia.wordpress.com/2020/12/14/escape-from-tarkov-shows-a-map-of-streets-of-tarkov/ (snippet only)
- S34 https://tarkov.community/posts/155/lighthouse-rework (snippet only; player post)
- Also seen as snippets: https://tarkovwiki.com/maps ; https://progameguides.com/escape-from-tarkov/escape-from-tarkov-customs-map-spawn-extraction-points/
- Not fetchable: https://fischerdesign.medium.com/tarkov-breaking-the-rules-ae67fde10848 (403); https://medium.com/@sidharthnairprd/how-to-make-your-perfect-extraction-looter-shooter-a-case-study-part-2-3eee5bfdccea (403); https://en.namu.wiki/w/Streets%20of%20Tarkov (403)
