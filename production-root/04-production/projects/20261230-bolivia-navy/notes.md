# Fact-Check Notes & Sources — Bolivia's Landlocked Navy (2026-12-30)

## Verified Core Numbers & Dates

| Fact | Value Used in Script | Status / Hedge |
|---|---|---|
| Bolivian Navy personnel | `~5,000` active personnel | Hedged (`roughly five thousand`) |
| Former Pacific coastline lost | `~400 km` | Hedged (`four hundred kilometers`, rounded; sources vary ~250–380 mi / ~400 km) |
| Territory ceded (War of the Pacific / 1904 Treaty) | `~120,000 km²` | Hedged (`roughly one hundred twenty thousand`; sources range 120,000–154,000 km²) |
| Lake Titicaca elevation | `3,812 m` / `12,500 ft` | Exact widely accepted figure |
| 1874 Boundary Treaty tax freeze | `25 years` | Verified |
| 1878 export tax (Pres. Hilarión Daza) | `10 centavos` per quintal | Verified (Antofagasta Nitrate and Railway Co.) |
| Occupation of Antofagasta | `Feb 14, 1879` | Verified (also scheduled asset-auction date) |
| Secret Peru–Bolivia defensive alliance | Signed `Feb 6, 1873`; revealed/confirmed to Chile `Mar 21, 1879` | Verified (Chile declared war on both Apr 5, 1879) |
| Treaty of Peace and Friendship | `Oct 20, 1904` | Verified: Art. III Arica–La Paz railway (opened May 1913); Art. IV **£300,000** sterling cash in two £150,000 installments; Art. VI perpetual free commercial transit |
| Modern Bolivian Navy | `1963` (*Fuerza Fluvial y Lacustre*) / `1966` expanded | Verified |
| *Día del Mar* | `March 23` (Eduardo Abaroa, Battle of Topáter, 1879) | Verified |
| Charaña Accord | `Feb 8, 1975` (Banzer & Pinochet) | Verified; killed after Peru objected under Art. 9 of the `1929 Treaty of Lima` |
| *BoliviaMar* (Ilo, Peru) | `1992`, `5 km` strip, `99-year` renewable lease (to 2091) | Verified; non-sovereign, tourism/trade only, largely undeveloped w/ weathered monument |
| Giant maritime flag (*El Banderazo*) | `Mar 10, 2018`, `196.5 km` | Verified (La Paz–Oruro highway) |
| ICJ ruling (*Bolivia v. Chile*) | Case filed `2013`; verdict `Oct 1, 2018`, **`12 to 3`** | Verified: Chile has no legal obligation to negotiate sovereign access |

## Disputed Items & Myth Check

- **The "Carnival Telegram" legend:** Popular lore claims Hilarión Daza hid a telegraph dispatch so La Paz could finish Carnival. Primary/modern Bolivian historical reassessment notes **La Paz had no direct telegraph line to the coast in Feb 1879**; news traveled physically across the Andes and reached La Paz around Feb 25 (Carnival Tuesday), when mobilization began immediately. Script flags this as `"Mostly political spin."`
- **Blame for starting the war:** Framed symmetrically (`Chile says... Bolivia says...`) — Chile points to the broken 1874 tax freeze; Bolivia points to resource interests and British nitrate capital backing Chilean control.
- **1904 Treaty fairness:** Bolivia argues it was signed under post-war duress; Chile cites sovereign treaty validity, £300k, the Arica–La Paz railway, and duty-free port transit under Art. VI.
- **Economic loss:** Avoided citing a single disputed GDP-loss percentage without primary econometric backing.

## Great-Circle Distances (computed in Python, R = 6371 km)

- La Paz → Lake Titicaca: **144 km**
- La Paz → Arica: **321 km**
- La Paz → Ilo: **365 km**
- La Paz → Antofagasta: **831 km**
- Santiago → Antofagasta: **1,090 km**
- Lima → Antofagasta: **1,469 km**
- La Paz → The Hague: **10,300 km**
- Antofagasta → London: **10,784 km**

## Primary & Reputable Sources

- ICJ Case Page (`Bolivia v. Chile`, Oct 1, 2018 judgment, 12–3): https://www.icj-cij.org/case/153
- Britannica — War of the Pacific: https://www.britannica.com/event/War-of-the-Pacific
- U.S. Office of the Historian — War of the Pacific / secret alliance context: https://history.state.gov/
- 1904 Treaty of Peace and Friendship summary & articles (III, IV, VI): https://en.wikipedia.org/wiki/Treaty_of_Peace_and_Friendship_(1904)
- Charaña Accord (1975) & 1929 Treaty of Lima Art. 9 veto: https://en.wikipedia.org/wiki/Chara%C3%B1a_Accord
- *BoliviaMar* (Ilo, Peru, 1992): https://en.wikipedia.org/wiki/Boliviamar
- Bolivian Navy (*Armada Boliviana*): https://en.wikipedia.org/wiki/Bolivian_Navy
- Al Jazeera — ICJ 12–3 ruling reaction: https://www.aljazeera.com/news/2018/10/1/un-court-rules-chile-not-obliged-to-negotiate-bolivia-sea-access
- Carnival myth / telegraph reality (La Paz, Feb 1879): https://eju.tv/ (historical archive citing *El Comercio* of La Paz, 1879)

## Engine Upgrades Required for This Build (per SKILL.md §10)

Keep the locked palette (`#EFEBE3`, `#1D1C20`, `#F1EDE4`, `#EDBD2E`) intact:
1. `atlas.py`: Re-center window on **South America + Atlantic + Western Europe** (e.g. `LON0=-92, LON1=18, LAT0=-56, LAT1=64`, oversized margins for rotated/Dutch-tilt shots), highlight Bolivia + separable Atacama lost-coast overlay + Lake Titicaca marker + 1870s/modern dashed borders.
2. `figures.py`: Add code-drawn halftone cut-outs for patrol boat, sailor/admiral cap, nitrate sack, gavel, locomotive/railway strip, copper ingot/battery, rusting arch monument, and generic leader/dictator silhouettes.
3. `mapscene.py`: Extend camera tuple to `(x, y, z, ang, sx, sy)` with rotation around `(W/2, H/2)` + impact shake + 1D horizontal whip-pan blur kernel + full-frame B-roll cutaway modes (`clip`, `grid`, `split`, `dossier`, `prop_desk`, `timeline`, `ransom_drop`).
4. `render.py`: Add music-bed track with keyframed ducking/hard-stops + richer SFX (`whoosh`, `gavel/stamp`, `riser`) + final `loudnorm=I=-14:TP=-1.0:LRA=11` pass.
5. `timing.py` / `auto_timing.py`: Run on the **tightened** `vo.mp3` after the ffmpeg silence-trim/tempo pass.
