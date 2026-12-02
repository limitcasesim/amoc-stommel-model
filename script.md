# Episode 1: I Built the Ocean Current That Keeps Europe Warm. Then I Broke It.

Runtime target: about 11:00 (1,727 spoken words + placeholders at ~165 wpm). Timestamps are estimates; Prompt B Phase 2 replaces them with real word timings from the voiceover.

Visual cue codes:
- CODE = rendered from my model output (Manim / matplotlib)
- MAP = Natural Earth vector map, glowing city dots
- CARD = number badge, source card or text card
- HF = Higgsfield B-roll clip (atmosphere only, never presented as data or real footage of an event). Tick YouTube's "altered or synthetic content" box when publishing.

Model placeholders: `{{...}}` values are filled from the Phase 1 model results. Do not record the voiceover until they are filled.

---

## 1. Script table

| Time | Section | Spoken words | Visual cue | On-screen text |
|---|---|---|---|---|
| 0:00 | Hook | I built the ocean current that keeps Europe warm, in code. Then I started pouring fresh water into it. A little at a time. | CODE: first frame is the two-box model already running, orange water flowing north on top, cyan returning below. Cut (2s) to a code editor scrolling the model file. Cut (2s) to a cyan "freshwater" drip falling into the northern box. | |
| 0:08 | Hook | For a long time, almost nothing happened. Then it collapsed. [pause] | CODE: the flow gauge reading 17 barely moving as the dial rises, then a fast collapse of the line. Half-second hold on near-black. | 17 |
| 0:14 | Hook | And the part I keep thinking about is what happened next. When I turned the water back down, to a level it had handled fine before, the current did NOT come back. | CODE: dial turns back to zero, gauge stays low. The hysteresis loop draws itself, the return path visibly separate from the way down. | Turned off. Still broken. |
| 0:22 | Hook | So if this happens to the real ocean, how cold do your winters get? I ran it five thousand times to find out. | CODE: 5,000 faint lines flash into a dense cloud for 2s, then hard cut to the dark Europe map with cities lighting up one by one. | 5,000 runs |
| 0:29 | Paradox | Start with a map. London sits at fifty-one and a half degrees north. Go straight west across the Atlantic, and at almost the same latitude you hit St. Anthony, a fishing town in Newfoundland. | MAP: North Atlantic. Dot on London, a dashed latitude line sweeps west across the ocean, lands on St. Anthony. | 51.5°N |
| 0:40 | Paradox | In January, London averages about five degrees above freezing. St. Anthony averages about minus ten. Same latitude. Same sun. Fifteen degrees apart. | CARD: two number badges side by side over the map, London +5°C (orange), St. Anthony −10°C (cyan). Gap bracket "15°C" animates between them. HF (3s) cut-in after "Same sun": frozen Newfoundland coastline at dawn. | +5°C / −10°C (January average) |
| 0:50 | The current | Part of the reason is a current. Warm, salty water flows north from the tropics along the surface of the Atlantic. Up near Greenland and Iceland, it gives its heat to the air. It gets cold, it gets heavy, and it sinks. Then it flows back south, kilometres down. | MAP: animated orange surface arrows from the Gulf of Mexico to the Nordic Seas. At Greenland/Iceland the arrows turn cyan and dive. Camera tilts to a cross-section showing the deep return flow heading south. HF (3s): steam rising off a dark North Atlantic in winter. | Warm, salty → north. Cold → sinks. |
| 1:08 | The current | Scientists call it the AMOC. The Atlantic Meridional Overturning Circulation. I'll just call it the current. | CARD: the four words build letter by letter, then collapse into "AMOC", then into "the current". | AMOC |
| 1:15 | The current | People usually describe it as a conveyor belt. I think a drain is closer. The pull comes from the north end, where the water sinks. Make that water lighter, and the drain starts to clog. | CODE: simple diagram, a basin with the plughole at the north end; water spirals down. A cyan layer of fresh water spreads over the plughole and the spiral slows. | The pull is in the north. |
| 1:28 | Honest caveat | To be fair, scientists still argue about how much of Europe's mild winter comes from the current and how much comes from the wind. A 2002 study led by Richard Seager gave most of the credit to the atmosphere. But in the big climate models, when the current switches off, northern Europe gets colder. A lot colder. | CARD: split screen, "Ocean" vs "Atmosphere" bars. Source card bottom-left. Hard cut on "A lot colder" to the Europe map flushing cyan. | Source: Seager et al. 2002, Q. J. R. Meteorol. Soc. |
| 1:49 | Scale | So how big is this thing? Oceanographers measure flow in Sverdrups. One Sverdrup is a million cubic metres of water, every second. Since 2004, a line of instruments strung across the Atlantic, called RAPID, has measured the current at about seventeen Sverdrups. | MAP: line of moorings appears across the Atlantic at 26.5°N, Florida to the Canaries. Each mooring pulses. Badge "1 Sv = 1,000,000 m³/s". | 1 Sverdrup = 1,000,000 m³ per second. Source: RAPID / Johns et al. 2023 |
| 2:03 | Scale | That's roughly eighty Amazon Rivers. It carries about one point two petawatts of heat north. That's around sixty times all the energy humans use. | CODE: 80 small river icons fill a grid in 2s. Cut to a heat bar dwarfing a tiny "all human energy use" bar (ratio drawn to scale, about 60:1). | ≈ 80 Amazons. 1.2 PW of heat |
| 2:13 | The dial | Seventeen. Hold on to that number. It's the flow, and it's the one number we'll follow for the rest of this video. | CARD: the persistent flow gauge appears for the first time, big and centered, reading 17 Sv, then shrinks to its permanent top-right position. | THE FLOW: 17 Sv |
| 2:22 | The model | Now, I can't simulate the whole ocean on my desk. So I used the oldest model of this current there is. Henry Stommel wrote it down in nineteen sixty-one. It has two boxes of water. One box is the warm, salty tropics. The other is the cold north. The difference in weight between them drives the flow. Cold makes the northern box heavy, and the flow speeds up. Fresh water makes it light, and the flow slows down. I scaled the model so its starting flow matches the seventeen Sverdrups that RAPID measures. | CODE (Manim): the Atlantic map dissolves into two boxes. Left box orange "Tropics", right box cyan "North", connected by pipes. A scale icon tips toward the heavier box; flow arrows speed up with "cold" and slow with "fresh". Source card. | Source: Stommel 1961, Tellus |
| 2:50 | The loop | There's a catch built in. The flow is what carries salt north. So if the flow weakens, less salt arrives. The north gets even fresher. And the flow weakens more. A loop that feeds itself. | CODE: salt particles ride the flow into the north box. Flow slows, fewer particles arrive, the box turns paler cyan, flow slows further. Circular arrow diagram "less flow → less salt → less flow" closes on itself. | Less flow → less salt → less flow |
| 3:04 | Two states | Two boxes and one loop. That's the whole model. And Stommel's big claim was that a system this simple can have two stable states. One where the current runs strong. And one where it barely runs, and even flows backwards. | CODE: the same two-box diagram shown twice side by side, left with strong flow (gauge 17), right with a trickle (gauge near 0). | Two stable states |
| 3:18 | Proof | Before I trust my code with anything, it has to pass a test. The textbooks describe exactly how this model should behave. A strong state. A weak state. And a fold, where the strong state stops existing. | CODE: clean axes appear. Dashed theory curve (S-shaped bifurcation diagram) draws itself: upper branch, lower branch, fold point marked. Source card. | Source: Stommel 1961; Cessi 1994, J. Phys. Oceanogr. |
| 3:32 | Proof | So I swept the freshwater dial from zero upward and solved for every steady state the model allows. Here's what the theory predicts. And here's my code, on top. Thirty-nine steady states from my code, and every one sits on the theory curve. [pause] Good. The model works. Now let's break it. | CODE: my solved steady states drop onto the dashed curve as orange dots, one per dial value. A small check mark appears at the fold. Pattern interrupt on "Now let's break it": hard cut to black, 0.5s. | ✓ Matches theory |
| 3:49 | Experiment 1 | Experiment one. I start the current at full strength. Seventeen. Then I turn the freshwater dial up, slowly, the way melt from Greenland would add up over decades. | CODE: time series panel, flow on the y-axis, dial on the x-axis. Dial graphic turns. HF (3s): meltwater river running off the Greenland ice sheet. | EXPERIMENT 1: add meltwater slowly |
| 4:00 | Experiment 1 | The dial goes up. The flow slips. Sixteen. Fifteen. Thirteen. Eleven. It's getting weaker, but smoothly. Nothing in this line looks like a cliff. | CODE: the line slides gently downward; gauge ticks 17 → 16.5 → 16 in sync with the words. Camera slowly pushes in. | 16.5 … 16 … |
| 4:14 | Re-hook | [pause] But here's where it gets weird. | Pattern interrupt: brief zoom on the line's tip, music drops out. | |
| 4:17 | The cliff | At one point two on the dial, the line doesn't bend. It falls. The flow drops from about five Sverdrups to below zero. The current is now running weakly backwards. [pause] | CODE: SLOW DOWN. The line collapses over 4–5 seconds. Gauge spins down. Half-second of near silence after the line. Music swell (first of two). | 5.1 → −1.8 Sv |
| 4:27 | Why | What happened was the salt loop. Once the flow got weak enough, it stopped bringing enough salt north to keep the water heavy. Less salt, less flow, less salt. The drain clogged. | CODE: back to the two-box diagram; the salt loop arrows spin faster and faster while the flow arrow shrinks to nothing. The drain icon fills with cyan. | The loop took over. |
| 4:39 | Undo | Fine, I thought. I'll turn the water back down. | CODE: hand-drawn style dial turning backwards. | |
| 4:43 | Hysteresis | So I did. I took the dial back to where the collapse happened. Nothing. Further. Still nothing. The current stayed weak until zero point nine, well below the point where it broke. | CODE: the line travels back left along the bottom branch, well past the collapse point, before jumping back up. "Nothing." and "Still nothing." each get a gauge flash showing the low value. | Still weak. |
| 4:57 | Hysteresis | That's called hysteresis. The way down and the way back up aren't the same road. To undo the collapse, easing off a little isn't enough. You'd have to cut the fresh water by about a quarter, down to a level the current used to shrug off. | CODE: full hysteresis loop highlighted, the two paths labeled "way down" and "way back". Shaded gap between the collapse point and the recovery point. | HYSTERESIS |
| 5:11 | Big models agree | Now, a fair objection. My dial isn't measured in real meltwater. Two boxes can't tell you how many tonnes of ice it takes. But the big models show the same shape. In a 2023 comparison, eight major climate models got a large dose of fresh water, and then it was switched off. Half of them recovered. The other half stayed weak. | CARD: 8 model icons in a row; water is added, then switched off; 4 bounce back (orange), 4 stay low (cyan). Source card. | Source: Jackson et al. 2023, Geosci. Model Dev. (NAHosMIP) |
| 5:34 | Experiment 2 | One run is one guess. And the real ocean has numbers nobody knows exactly. How hard the air cools the north. How much that cooling makes the water heavier. How fast salt differences even out. | CODE: three sliders appear, each wobbling across its published range. | EXPERIMENT 2: 5,000 runs |
| 5:47 | Experiment 2 | So I gave each of those a plausible range around the textbook values, and ran the model five thousand times. Every run, I turned the dial up until the current broke, and wrote down where it happened. | CODE: individual runs appear as faint orange lines, slowly at first, then faster, building into a dense cloud. Run counter in the corner. | Run 1 … 5,000 |
| 6:00 | Experiment 2 | The cliff moved a lot. In the earliest runs, it came at about half the dial of my first run. In the latest, at nearly twice. The middle half of all runs broke between about one point one and one point five. | CODE: the cloud's tipping points drop down into a histogram that forms bar by bar. Middle 50% shaded. | Middle half: 1.1 – 1.5 |
| 6:03 | No calendar | Here's the part that matters. The cliff had the same shape in every run. What changed was where it sat. And my model can't put a date on it. It has no calendar. It has two boxes. | CODE: 20 sample runs overlaid, all the same cliff shape at different positions. Cut to a blank calendar with a red question mark. | Same shape. Different place. |
| 6:17 | The experts | For dates, you need the researchers with big models and real measurements. And they disagree. | CARD: timeline axis 2025 → 2300 draws across the screen. | |
| 6:23 | The experts | In 2023, Peter and Susanne Ditlevsen used sea temperature records going back to 1870. They estimated a collapse between 2025 and 2095, most likely around the middle of the century. | CARD: bar on the timeline spanning 2025–2095, dot near 2057. Source card. | Ditlevsen & Ditlevsen 2023, Nat. Commun. |
| 6:34 | The experts | In 2024, René van Westen's team in Utrecht found a physics-based warning sign. Their result: the current is on course to tip. A 2025 follow-up put the start of a collapse as early as 2063 under medium emissions. | CARD: marker at 2063 on the timeline. Source cards for both papers. | van Westen et al. 2024, Sci. Adv.; van Westen et al. 2025, JGR Oceans |
| 6:48 | The experts | Also in 2025, Jonathan Baker's team at the Met Office pushed thirty-four climate models with extreme warming and extreme meltwater. The current weakened in all of them. It collapsed in none. Winds in the Southern Ocean kept it going. | CARD: 34 small model icons, all dim but none at zero. Quick map cut to the Southern Ocean with westerly wind arrows. Source card. | 34 models. 0 collapses. Baker et al. 2025, Nature |
| 7:03 | The experts | Sybren Drijfhout's team ran models past the year 2100. Under high emissions, the northern part of the current shut down by 2300 in seventy percent of runs. | CARD: timeline extends to 2300; a 70% bar fills. Source card. | 70% of runs by 2300 (high emissions). Drijfhout et al. 2025, Environ. Res. Lett. |
| 7:13 | The experts | The IPCC says the current will very likely weaken this century. It has medium confidence that there's no abrupt collapse before 2100. | CARD: the one comparison table, max 5 rows: Study / Estimate / Method. Hold it long enough to read (about 8s total across this and the next line). | IPCC AR6 WG1 (2021) |
| 7:22 | Right now | And right now? RAPID measured eighteen to nineteen Sverdrups in its first years, and fifteen to seventeen in the 2010s. But a 2025 study that tracked heat leaving the ocean found no decline since the 1960s. Twenty years of direct measurements is still a short record. | CODE: RAPID-style bar chart, 2004–08 vs 2011–20 (values from Johns et al. 2023). Then a flat line labeled "1963–2017, no decline". Source cards. | Johns et al. 2023; Terhaar et al. 2025, Nat. Commun. |
| 7:39 | Verdict | So here's where the science stands. Weakening is likely. A collapse this century is possible, and the published estimates run from likely to very unlikely. | CARD: two lines of text, the second one with a horizontal scale from "very unlikely" to "likely" with study markers scattered across it. | Weakening: likely. Collapse this century: disputed. |
| 7:48 | Find your city | So say it happens. What changes where you live? | Hard cut: Europe map, dark, cities start glowing. Region counter appears. | |
| 7:52 | Find your city | My two boxes can't answer that. A box doesn't have cities. For this part, I'm using one published study. Van Westen and Baatsen, 2025. They simulated a world two degrees warmer than before industry, with the current collapsed, and let the climate settle for centuries. To get the collapse at all, they had to push their model hard with fresh water. So this is a scenario, not a forecast. | CARD: the two-box diagram shrugs off screen. Source card held large for this whole beat. Persistent label appears top-left and stays for the whole section. | "Scenario from van Westen & Baatsen 2025, GRL: +2°C world, collapsed AMOC, after centuries" |
| 8:17 | Region 1 | Region one. The UK and Ireland. London's average winter: one point nine degrees. A once-a-decade cold snap: minus nineteen. Edinburgh: minus thirty. | MAP: zoom to the British Isles. London badge 1.9°C, then −19.3°C, Edinburgh −29.7°C. HF (3s): snow-covered London street at night. | Region 1 of 5. London −19°C, Edinburgh −30°C (1-in-10-year cold) |
| 8:26 | Region 2 | Region two. Scandinavia. Oslo's average winter: minus sixteen and a half. Its once-a-decade cold: close to minus forty-eight. In February, sea ice reaches the coasts of Norway and much of Britain. | MAP: zoom to Scandinavia. Oslo badges. Cyan sea-ice layer grows along the coasts. | Region 2 of 5. Oslo −16.5°C winter average, −48°C extreme |
| 8:38 | Region 3 | Region three. Western Europe. Paris, once a decade: minus eighteen. | MAP: zoom to France and Germany. Paris badge. | Region 3 of 5. Paris −18°C |
| 8:42 | Twist inside the study | One detail from that study surprised me. In a world four degrees warmer, a collapse doesn't make northern Europe colder than it used to be. The warming wins. That isn't good news. You trade the cold for heat. | MAP: same map, the cyan wash turns orange as a "+4°C" toggle flips. | Same study, +4°C world: no big cooling |
| 8:56 | Region 4 | Region four. The US East Coast. Here it's sea level, and it has already happened once. In 2009 and 2010, the current dipped by about thirty percent for a short time. Together with a shift in the winds, that pushed sea level north of New York City up by a hundred and twenty-eight millimetres in two years. | MAP: pan west to the US Northeast. A ruler graphic rises 128 mm. Source card. HF (3s): waves over a sea wall in a grey storm. | Region 4 of 5. +128 mm in 2 years. Goddard et al. 2015, Nat. Commun. |
| 9:17 | Region 5 | Region five. West Africa and India. A 2024 comparison of climate models, led by Maya Ben-Yami, found that with a collapsed current, rain in the West African monsoon drops by about twenty-nine percent. India's summer monsoon drops by about nineteen. | MAP: pan to West Africa, rain bar shrinks by 29%; pan to India, rain bar shrinks by 19%. Source card. | Region 5 of 5. −29% / −19% monsoon rain. Ben-Yami et al. 2024, Earth's Future |
| 9:32 | Twist | Now back to my five thousand runs. There was something in them I didn't go looking for. | Hard cut back to the ensemble cloud, dark, with the gauge returning top-right. | |
| 9:38 | Twist | Remember the slide before the cliff? The flow was dropping, but smoothly. Nothing in that number said: cliff ahead. | CODE: replay of the gentle slide from Experiment 1, gauge nearly frozen. | |
| 9:49 | Twist | So I tried something else. I gave the current a small shove and timed how long it took to settle back. Far from the cliff, the nudge faded fast. Right before the cliff, the same nudge took about nine times longer to fade. [pause] | CODE: two small "nudge" tests side by side, a ball in a bowl. Far from the cliff: deep bowl, ball snaps back. Near the cliff: shallow bowl, ball drifts back slowly. Timers under each. Music swell (second of two). | fast vs 9× slower |
| 10:06 | Twist | The warning isn't in how strong the current is. It's in how slowly it bounces back. Physicists call this critical slowing down. It's the same kind of signal the Ditlevsens looked for in real ocean data. One catch. A 2025 study from the University of Wisconsin showed that a system can slow down for other reasons too. So even the warning sign comes with a warning. | CARD: "CRITICAL SLOWING DOWN" builds. Source cards for Ditlevsen 2023 and the 2025 GRL critique. | The warning is in the recovery time. |
| 10:31 | Ending | Here's what I take from all of it. The current can look fine right up until it isn't. And once it flips, easing off isn't enough to flip it back. | CODE: the full hysteresis loop one last time, slowly redrawn. | |
| 10:42 | Ending | The model, the five thousand runs, and every number in this video are on GitHub. Check my work. | Screen recording style: the GitHub repo page (rendered mock of your own repo, not a real screenshot until the repo exists). | github.com/[your-channel]/amoc |
| 10:49 | Ending | Tell me where you're watching from, and how winters have changed where you live. | MAP: world map with a few glowing dots appearing, like comment pins. | Where are you watching from? |
| 10:54 | Ending | Next time, I give every car in a real city the same hurricane warning at the same moment, and watch who gets out. | CODE teaser: OpenStreetMap-style road network with thousands of dots starting to move and jam. | NEXT: evacuating a real city |
| 11:03 | Sign-off | I run the numbers, so you don't have to. | Channel logo on navy, 2s, cut to black. | |

---

## 2. Clean voiceover

The ready-to-record version is in `voiceover.txt` in this folder. It still contains the `{{...}}` model placeholders and `[pause]` marks. After Phase 1, the placeholders get the real numbers, and `[pause]` becomes ElevenLabs break tags when the audio is generated.

---

## 3. Pronunciation guide

| Word | Say it |
|---|---|
| AMOC | "AY-mock" |
| Meridional | "meh-RID-ee-uh-nul" |
| Stommel | "STOM-ul" |
| Sverdrup | "SVAIR-drupp" |
| Ditlevsen | "DIT-lev-sen" |
| René van Westen | "ruh-NAY van VES-ten" |
| Baatsen | "BAHT-sen" |
| Drijfhout | "DRAIF-howt" |
| Seager | "SEE-ger" |
| Ben-Yami | "ben-YAH-mee" |
| St. Anthony | "saint AN-thuh-nee" |
| Utrecht | "OO-trekt" |
| hysteresis | "hiss-tuh-REE-sis" |
| petawatts | "PET-uh-watts" |

---

## 4. YouTube description

I coded Henry Stommel's 1961 model of the Atlantic Ocean's overturning current, checked it against the theory, then added fresh water until it collapsed. Then I ran it 5,000 times with uncertain physics and compared the results with the latest research on what a collapse would mean for Europe, the US East Coast, West Africa and India.

This is a simplified scenario model, not a forecast. The regional numbers come from published climate-model studies, named on screen and below.

Code and every number: [GITHUB LINK]

Chapters:
0:00 The experiment
0:31 Why London is warmer than Newfoundland
1:50 17 Sverdrups
2:24 Stommel's two-box model
3:26 Testing the code against theory
3:59 Turning up the fresh water
4:50 Turning it back down
5:20 What the big climate models show
5:42 5,000 runs
6:30 When? What the research says
8:16 What changes where you live
10:08 The warning sign
10:59 What I take from this

Sources:
- Stommel, H. (1961). Thermohaline convection with two stable regimes of flow. Tellus 13(2). https://doi.org/10.1111/j.2153-3490.1961.tb00079.x
- Cessi, P. (1994). A simple box model of stochastically forced thermohaline flow. Journal of Physical Oceanography 24.
- Seager, R. et al. (2002). Is the Gulf Stream responsible for Europe's mild winters? Q. J. R. Meteorol. Soc. 128. https://ocp.ldeo.columbia.edu/res/div/ocp/gs/pubs/Seager_etal_QJ_2002.pdf
- Johns, W. E. et al. (2023). Towards two decades of Atlantic Ocean mass and heat transports at 26.5°N. Phil. Trans. R. Soc. A 381(2262).
- Jackson, L. C. et al. (2023). Understanding AMOC stability: the North Atlantic Hosing Model Intercomparison Project. Geosci. Model Dev. 16, 1975.
- Ditlevsen, P. & Ditlevsen, S. (2023). Warning of a forthcoming collapse of the Atlantic meridional overturning circulation. Nature Communications 14. https://doi.org/10.1038/s41467-023-39810-w
- van Westen, R. M., Kliphuis, M. & Dijkstra, H. A. (2024). Physics-based early warning signal shows that AMOC is on tipping course. Science Advances 10, eadk1189. https://doi.org/10.1126/sciadv.adk1189
- van Westen, R. M. et al. (2025). Physics-based indicators for the onset of an AMOC collapse under climate change. JGR Oceans. https://doi.org/10.1029/2025JC022651
- Baker, J. A. et al. (2025). Continued Atlantic overturning circulation even under climate extremes. Nature 638, 987–994. https://doi.org/10.1038/s41586-024-08544-0
- Drijfhout, S. et al. (2025). Shutdown of northern Atlantic overturning after 2100 following deep mixing collapse in CMIP6 projections. Environ. Res. Lett. 20, 094062 (and corrigendum 20, 109502).
- Terhaar, J., Vogt, L. & Foukal, N. P. (2025). Atlantic overturning inferred from air-sea heat fluxes indicates no decline since the 1960s. Nature Communications. https://doi.org/10.1038/s41467-024-55297-5
- IPCC (2021). AR6 Working Group I, Chapter 4 and Chapter 9.
- van Westen, R. M. & Baatsen, M. L. J. (2025). European temperature extremes under different AMOC scenarios in the Community Earth System Model. Geophysical Research Letters. https://doi.org/10.1029/2025GL114611
- Goddard, P. B. et al. (2015). An extreme event of sea-level rise along the Northeast coast of North America in 2009–2010. Nature Communications 6.
- Ben-Yami, M. et al. (2024). Impacts of AMOC collapse on monsoon rainfall: a multi-model comparison. Earth's Future.
- Zimmerman, C. C., Wagner, T. J. W., Maroon, E. A. & McNamara, D. E. (2025). Slowed response of Atlantic Meridional Overturning Circulation not a robust signal of collapse. Geophysical Research Letters 52, e2024GL112415. https://doi.org/10.1029/2024GL112415
- Map data: Natural Earth (public domain).

---

## 5. Titles and thumbnails

Titles (under 60 characters):
1. I Broke the Ocean Current That Keeps Europe Warm (49)
2. I Ran the Atlantic's Collapse 5,000 Times (41)
3. The Current Didn't Come Back When I Stopped (43)

Thumbnail concepts (no more than 4 words of text):
1. Europe map half orange, half frozen cyan, the flow gauge at "0". Text: "IT DIDN'T COME BACK"
2. The collapsing line from Experiment 1, red cliff, dark background. Text: "5,000 RUNS"
3. London street under heavy snow (Higgsfield still) beside the −19°C badge. Text: "LONDON, −19°C?"

---

## 6. Claims list (status after recording)

Status: V = confirmed in a source read during research. C = check against the primary paper before recording (only secondary coverage was read, or a detail needs exact wording).

| # | Claim in the script | Source | Status |
|---|---|---|---|
| 1 | London is at about 51.5°N; St. Anthony, Newfoundland is at almost the same latitude (51.4°N) | Wikipedia coordinates | V |
| 2 | London January average about +5°C | Met Office 1991–2020 normals (Heathrow / London stations) | C (pull exact Met Office value) |
| 3 | St. Anthony January average about −10°C | Environment Canada 1991–2020 normals (via climatestotravel; Wikipedia table shows −11.8°C) | C |
| 4 | Warm salty surface water flows north, cools, sinks near Greenland/Iceland and returns south at depth | Carbon Brief AMOC explainer (2026), IPCC AR6 | V |
| 5 | A 2002 study led by Richard Seager gave most of the credit for Europe's mild winters to the atmosphere | Seager et al. 2002 | V |
| 6 | When the current switches off in big climate models, northern Europe gets much colder | van Westen et al. 2024; van Westen & Baatsen 2025; Carbon Brief | V |
| 7 | 1 Sverdrup = 1 million m³/s | Carbon Brief explainer | V |
| 8 | RAPID (since 2004) measures about 17 Sv (16.9 ± 1.2 Sv, 2004–2020) | Johns et al. 2023 via Carbon Brief | V |
| 9 | 17 Sv is roughly 80 Amazon Rivers | Amazon mean discharge ≈ 209,000 m³/s (≈ 0.21 Sv); 17 / 0.21 ≈ 81 | C (confirm discharge figure) |
| 10 | It carries about 1.2 PW of heat north | Ben Moat (NOC), RAPID, via Carbon Brief | V |
| 11 | That's about 60 times all human energy use | World primary energy ≈ 620 EJ/yr ≈ 19.7 TW (Energy Institute Statistical Review 2024); 1.2 PW / 19.7 TW ≈ 61 | C |
| 12 | Henry Stommel's two-box model, 1961; two stable regimes of flow | Stommel 1961 | V |
| 13 | Salt-advection feedback: weaker flow brings less salt north, which weakens the flow more | Stommel 1961; standard textbook result | V |
| 14 | The model has a fold (saddle-node) and hysteresis | Cessi 1994; Thual & McWilliams 1992 | V (also confirmed by our own Phase 1 tests) |
| 15 | 2023 comparison: eight major climate models given a large freshwater dose; half recovered after it stopped, half stayed weak | Jackson et al. 2023 (NAHosMIP): 8 CMIP6 models, half recovered | V |
| 16 | Ditlevsen & Ditlevsen 2023: SST records since 1870; collapse 2025–2095 (95% range), most likely mid-century | Ditlevsen & Ditlevsen 2023 | V |
| 17 | van Westen et al. 2024: physics-based warning sign; AMOC on course to tip | van Westen et al. 2024, Sci. Adv. | V |
| 18 | 2025 follow-up: collapse could begin as early as 2063 under medium emissions | van Westen et al. 2025, JGR Oceans (via Carbon Brief) | C (confirm 2063 and scenario wording in the paper) |
| 19 | Baker et al. 2025 (Met Office): 34 climate models, extreme warming and meltwater; weakened in all, collapsed in none; Southern Ocean winds sustain it | Baker et al. 2025, Nature (abstract) | V |
| 20 | Drijfhout et al. 2025: northern AMOC shutdown by 2300 in 70% of high-emission runs | Drijfhout et al. 2025 corrigendum | V |
| 21 | IPCC: very likely decline this century; medium confidence of no abrupt collapse before 2100 | IPCC AR6 WG1 | V |
| 22 | RAPID: 18–19 Sv in 2004–08, 15–17 Sv in 2011–2020 | Johns et al. 2023 via Carbon Brief | V |
| 23 | 2025 study using air-sea heat flux: no decline 1963–2017 | Terhaar et al. 2025 | V |
| 24 | van Westen & Baatsen 2025: +2°C world, collapsed AMOC, equilibrium after centuries, strong freshwater forcing needed to offset a model bias | van Westen & Baatsen 2025 via Carbon Brief | V |
| 25 | London average winter 1.9°C; 1-in-10-year cold −19.3°C | same | V |
| 26 | Edinburgh 1-in-10-year cold −29.7°C; Paris −18°C | same | V |
| 27 | Oslo average winter −16.5°C; 1-in-10-year cold −47.9°C | same | V |
| 28 | Sea ice reaches the coasts of Norway and much of Britain in February | same (Carbon Brief summary) | C |
| 29 | In a +4°C world with collapse, no major cooling of northern Europe | same | V |
| 30 | 2009–10: AMOC dipped about 30%; with a wind shift (NAO), sea level north of NYC rose 128 mm in two years | Goddard et al. 2015: 128 mm north of NYC; 30% AMOC downturn plus negative NAO | V |
| 31 | Ben-Yami et al. 2024: West African monsoon rain −29%, Indian summer monsoon −19% (multi-model mean, collapsed AMOC) | Ben-Yami et al. 2024, Earth's Future: −29.07% and −18.76%, four-model mean | V |
| 32 | Critical slowing down is the type of signal Ditlevsen & Ditlevsen used | Ditlevsen & Ditlevsen 2023 | V |
| 33 | 2025 University of Wisconsin study: slowing can happen without an approaching collapse | Zimmerman et al. 2025, Geophys. Res. Lett. (UW–Madison / UNC Wilmington) | V (add full title to the description) |
| 34 | All model values (1.22, 5.1 / −1.8, 0.90, 1.1–1.5, 9×) | build/model/results.json; validation max error 1.5e-14 over 39 points; 6 tests pass | V |

---

## 7. Model values to fill after Phase 1

| Placeholder | What it needs |
|---|---|
| `Thirty-nine steady states from my code, and every one sits on the theory curve.` | One sentence on how well the solved steady states match the analytic curve (for example "They land on the same curve."). Only say what the validation plot shows. |
| `1.22` | Dial value where the strong state disappears (the fold), in the dial units shown on screen |
| `5.1` / `−1.8` | Flow just before and just after the collapse, in Sverdrups (model scaled so the strong state = 17 Sv) |
| `0.90` | Dial value where the weak state disappears on the way back |
| `The cliff moved a lot. In the earliest runs, it came at about half the dial of my first run. In the latest, at nearly twice. The middle half of all runs broke between about one point one and one point five.` / `Middle half: 1.1 – 1.5` | One or two spoken sentences: spread of tipping points across 5,000 runs and the middle-50% range. On-screen text: the range |
| `fast` / `9× slower` | E-folding recovery time after a small perturbation, far from and close to the fold, in model years (state the scaling) |

If a model result doesn't support a sentence (for example, the slowing-down effect is weak), that sentence gets rewritten before recording, not forced.
