# Mandate · Europe
Buildless HTML/CSS/Canvas strategy sandbox. Serve `dist/` over HTTP; no build or external JavaScript dependencies required. The game has 50 selectable states, three scenario modes, monthly economy and elections, diplomacy, coalition defence, gradual territorial campaigns, and local browser saves. Campaigns can be exported to a file and imported on another browser or PC.

Country geometry: datasets/geo-countries, Natural Earth, public domain. Settlement data: GeoNames cities500, CC BY 4.0. Attribution and scenario limitations are available in-game. Data preparation is reproducible with `prepare.py`, Shapely, the geo-countries `countries.geojson` download saved as `countries-source.geojson`, and the GeoNames `cities500.zip` download saved as `cities.zip` in the repository root. The script writes the country atlas and a settlement manifest with a small startup core and 5-degree geographic tiles. `borders-grid.json` remains a separately versioned map-boundary cache.

Run logic checks with `node verify.cjs`. All country economy/force statistics are illustrative game values. The 2026 control mode uses the 18 November 2026 DeepStateMap reported-control polygon via [cyterat/deepstate-map-data](https://github.com/cyterat/deepstate-map-data/blob/main/data/deepstatemap_data_20261118.geojson). The upstream geometry is preserved; coastal hexes use the majority of sample points that fall inside Ukraine's legal boundary. It begins in October 2026 with an active Russia–Ukraine war. A shared control mesh starts from the dated occupation polygon; both sides can gain or recapture adjacent hex sectors each month. The starting occupation and all subsequent changes use the same fine combat hex grid. Strength, readiness, posture, aid, and local variation determine simulated movement. Ceasefires preserve current control; reloading never resets a running front. This is a game simulation, not a forecast. This is a dated snapshot, not live battlefield data. Occupation data is separately distributed under GPL-3.0; see dist/CONTROL-LICENSE.txt and dist/occupation.json for provenance. National election systems and alliance procedures are simplified.

## Run locally

```sh
python3 -m http.server 8000 --directory dist
```

Open http://localhost:8000. The campaign starts after core country and settlement data load. Additional settlement labels stream from geographic tiles as you zoom into the map. The repository’s existing AGPL-3.0 LICENSE is preserved. Third-party data retains its documented licenses.

## Regenerate country and settlement data

Place `countries-source.geojson` and `cities.zip` in the repository root, then run:

```sh
python3 -m pip install shapely
python3 prepare.py
```

`prepare.py` writes files relative to its own location, creates a small startup settlement core, and partitions remaining towns into 5-degree map tiles. It also writes a `parts` list in `dist/places.json` so the headless verifier can still load the complete dataset. The current `dist/borders-grid.json` boundary cache is maintained separately.

## Autonomous governments

`dist/simulation.js` implements seeded monthly AI decisions; `dist/warfare.js` implements shared territorial control. Country profiles have distinct economic, welfare, security, neutrality or influence priorities; these are illustrative game personalities. Non-player governments respond to budget pressure and public events, invest, recruit, improve relations, sign trade agreements and defence pacts, send Ukraine aid, and undergo modeled elections. They can send the player proposals for acceptance in Cabinet. Highly aggressive AI may initiate a campaign against a sufficiently weak, hostile rival; it checks coalition strength first. The player retains control of their own domestic policy. Inspect any country to see its agenda and latest decision.

Political power is earned monthly from approval: 1 point at 60–79%, 2 at 80–89%, and 3 at 90% or more. Points reset at each actual election, including elections delayed by a longer term. AI governments use the same system. Severity sets the cost at 20 points per level and scales approval and legitimacy changes. The Cabinet offers shorter or longer election intervals, three media-consolidation levels, and Supreme Rule. Media control slightly improves monthly approval, softens negative event impacts, and boosts the modeled election score; Supreme Rule also boosts the election score. Reversals cost the same points and invert the original approval and legitimacy changes.

In the 2026 control scenario, the Ukraine front runs even if the player chooses another country. Russia and Ukraine can select their posture in Forces. Save files from the previous static scenario are migrated; existing Russian gains from old Ukrainian campaigns are folded into control. Legacy paired invasions are consolidated by the warfare-v3 migration described below. Countries and economic statistics remain simplified. Use **Files** in the header to export a campaign or import a previously exported JSON save.

## Dissatisfaction and regional communities

National dissatisfaction is shown across the whole country; mapped regional scenarios add finer hex detail. A revolt requires at least 60% of a mapped area to be both 90% or more dissatisfied and part of one connected area. Current foreign control contributes to local grievance while it lasts. A transferred region can retain a separate, illustrative integration grievance after control changes. External conflicts do not automatically raise local dissatisfaction.

The named regional groups, hand-drawn outlines, initial shares, and independence or autonomy outcomes are illustrative gameplay inputs. They are not sourced census figures, verified population maps, or a complete account of any country's communities. The game has no population migration or ethnic-composition simulation. Territorial transfers create regional grievance scenarios; the forced-assimilation policy changes a gameplay share counter, not the simulated population or its movement.

A future country-composition feature should use aggregate, dated data with source, collection method, geography, uncertainty, and category definitions attached to each value. Keep ethnic, linguistic, national, and regional identity separate; allow overlapping identities and unknown or unreported values instead of forcing a single identity per person or area. A migration model would also need an explicit population stock and balanced inflow/outflow rules for ordinary migration and displacement. Avoid inferring identity from citizenship, language, borders, or a supposed kin state; let players turn the layer off and keep maps at a resolution that does not imply unsupported precision. These safeguards matter because group definitions and census methods differ across countries and years; the Council of Europe notes there is no common definition of national minority and emphasizes free self-identification, while UN guidance says group categories depend on national circumstances. Human-rights guidance also warns that poorly protected identity data can stigmatize groups or increase risk. See the [Council of Europe overview](https://www.coe.int/en/web/minorities/at-a-glance), [UN Statistics Division guidance](https://unstats.un.org/unsd/demographic/sconcerns/popchar/popcharmethods.htm), and [OHCHR guidance on data and discrimination](https://www.ohchr.org/sites/default/files/Documents/Issues/Minorities/GuidanceToolDiscrimination.pdf).

## Shared fronts and morale (warfare v3)

Every war now uses one shared line of control. `state.control` stores a single controller per fine global hex; the engine cannot paint two independent invasions over the same territory. The hex radius is 0.016 degrees of latitude (roughly 1.8 km), with a longitude adjustment; unlike the previous adaptive grids, Russia does not get enormous cells. Only the frontline band and actual control changes are stored. Land wars start on the actual shared border; non-adjacent wars use one supplied beachhead instead of mirrored invasions. Each turn chooses a front winner and advances connected sectors. Counterattacks prioritize lost home territory.

The initiating country gets a 25% initiative multiplier for exactly the first three resolved monthly turns. It is not renewed by resuming a ceasefire; the already-running 2026 Ukraine war gets no new opening bonus. Afterwards, force, readiness, morale, posture, coalition defence, fatigue, government support, debt and supply drive the outcome. Major-city capture or liberation raises the winner's morale and lowers the loser's: +/−2 for a city with at least 1% of its home country population, +/−4 at 2%, +/−7 at 5%, and +/−10 for a capital. The same thresholds apply to every country, using the illustrative country population in the game. Public support also changes. A six-month per-city cooldown prevents repeated capture farming. A capital held for three turns can contribute to capitulation only when military strength or morale has also collapsed.

Existing v2 Ukraine-front gains and ceasefires migrate to the finer grid. The old, contradictory paired generic invasions restart at their shared border; forces, budgets, political progress and all other save data are retained. Before converting such a browser save, the game keeps a backup under `mandate-before-shared-front` when storage space permits. New control, war age, morale and city cooldowns persist across saves.

## Occupation map rendering

The center and six interior points are sampled for each combat hex. Points outside Ukraine's legal polygon do not count toward occupation. A hex is Russian-controlled when more than half of its in-Ukraine samples fall inside the dated occupation polygon. At the coastline, sea-side samples do not count against the land majority; cells whose centers fall over water count as Ukrainian land only when at least four samples fall inside Ukraine. The same rule drives the base controller and cached occupation outline, so the displayed fill and combat control agree. Coasts remain clipped to the geographic country boundary. New advances, liberated cells and starting occupation use one consistent palette: occupied foreign territory is a darker shade (66% RGB brightness) of the controlling country; recovered home territory returns to its normal country shade. The same treatment applies to legacy occupations and capitulated countries. The legend identifies occupied fill and the frontline. This is a rendering update; saved territorial control and war progress do not reset.

Country fills, outlines, selection highlights, occupation clipping and map picking now use the same hex borders as combat. Borders are traced from a cached boundary band instead of rasterizing entire countries. Microstates smaller than one sector receive a single representative hex so they remain selectable. Ceasefires freeze control; the peace conference can now negotiate cessions and binding truces.

## Peace treaties

After agreeing a ceasefire, select the other country and choose **Negotiate peace treaty** in Foreign Affairs. The conference replaces the diplomacy panel while leaving the main map available. Paint **Demand**, **Offer**, or **Erase** hexes, choose a brush size, use **Pan** to navigate, or select already-occupied opponent sectors. Time pauses during drafting. Gold marks demands, blue marks concessions.

Set a whole-number truce duration from **1 to 50 years**, reparations from -30% to +30% of the payer's GDP, a 1–20-year payment period, and optional vassal status. Positive reparations are paid to you; negative amounts are paid by you. Demands can be rejected based on military leverage, occupation, fatigue, concessions, capitals and the scale of the terms. Rejected drafts remain editable.

Accepted cessions transfer in-game sovereignty and control; ceded sectors use the normal recipient colour instead of occupation shading. Monthly payments use available reserves and missed amounts remain due. Older reparation obligations survive renegotiation; new amounts are additional. Vassals pay monthly tribute at 1% of annual GDP, receive defensive ties, and cannot independently declare war on third countries. They can rebel against their overlord.

A binding truce expires after the chosen number of years. The diplomacy button changes to **Break truce & declare war** while it is in force. Breaking it costs legitimacy and approval, worsens international relations, cancels bilateral reparation schedules, and can cause third countries to impose sanctions and terminate trade. Sanctions reduce the targeted country's growth. AI governments respect their truces.

Treaties, titles, payment balances, vassal relationships, breach records and expiry dates persist in saves. Run `node verify.cjs` for the original simulation checks and `node verify-treaties.cjs` for the focused treaty regression tests.

City importance is relative to its home-country population. Using the current illustrative populations and settlement dataset, Tartu gives +/−7, Pärnu +/−4 and Viljandi +/−2 morale; Tallinn remains +/−10 as the capital. The six-month recapture cooldown remains in effect.

Forces conflict cards display both sides’ current territorial gains/losses as percentages of the opponent’s original country area. Area is latitude-weighted so northern hexes are not counted as equally large physical areas. Starting Russian occupation, captured sectors, treaty cessions and capitulation are included; recaptures reduce the net total. Ceasefire cards retain the percentages. These are net current-control metrics, not cumulative capture counts.

Treaty cessions now update sovereign country fills, border outlines, selection highlights and map picking. Obsolete shared-border segments are removed and new hex edges are traced, including ceded enclaves and holes. Occupation clipping retains the fixed geographic grid. Borders rebuild from saved territorial titles on load; earlier treaties do not need to be signed again.



## Display themes and desktop layout

Open **Appearance** in the header to choose Classic, Light, DesignVI, Metallic, Aero glass, or Minimal. The selected look applies to the interface and political map and is saved in this browser. On desktop screens wider than 1050 pixels, choose **Edit layout** and drag either divider to change the dashboard and map widths. Use **Reset widths** to restore the defaults. Layout editing stays off on mobile.
