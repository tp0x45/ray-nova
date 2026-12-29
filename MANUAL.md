# Ray Nova — Pilot's Flight Manual (v0.9.1)

> Public preview: see [actual renderer gallery](docs/screenshots/GALLERY.md) and [Testing](TESTING.md). No obsolete captures are bundled.


## 1. Mission Objective
You pilot the **XF-14 Ray**, an experimental low-altitude aerospace interceptor deployed against the rogue **Mineral Armada**. Skim across the decks of eight massive Super-Dreadnoughts:
1. **Sector I — FERRUM** (*Orbital Foundry Platform*)
2. **Sector II — GLACIUM** (*Cryo-Glacier Harvester*)
3. **Sector III — PYRIUM** (*Magma Smelter Barge*)
4. **Sector IV — IRIDIUM PRIME** (*Command Dreadnought*)
5. **Sector V — TITANIUM** (*Asteroid Mining Carrier; runway LEFT*)
6. **Sector VI — NEXIUM** (*Deep Space Relay Carrier; runway RIGHT*)

7. **Sector VII — OBSIDIAN** (*Military Launch Carrier; runway LEFT*)
8. **Sector VIII — NOVA CORE** (*Central Orbital Fortress; runway RIGHT*)

After Sector VIII, the campaign-complete debrief appears. Enter starts the next arcade loop with retained score and increased enemy flight speed.

Destroy surface installations and enemy interceptor waves until the **`LAND NOW!`** alert flashes, then touch down on runway **`RWY-01`** to overload the reactor core and escape before detonation.

---

## 2. Two-Player Modes (Same Keyboard)
Press **`[P]`** on the Title Screen to cycle between three player modes:
1. **`1 PLAYER`** — Solo campaign across all eight sectors.
2. **`2P ALTERNATING (HOT-SEAT)`** — Classic Commodore 64 *Uridium* turn-based play: Player 1 (Cyan Ray) and Player 2 (Gold Ray) share the keyboard and swap turns whenever a pilot loses a ship or clears a sector, each tracking an independent score, sector progression and surface target damage.
3. **`2P CO-OP WINGMEN`** — Simultaneous two-ship sortie on the same keyboard! Player 1 flies the **Cyan XF-14 Ray** and Player 2 flies the **Gold XF-14 Ray** side-by-side to clear defense grids together while competing for individual kill points.


---

## 3. Flight Controls & Maneuvers
| Action | 1P / 2P Alternating | 2P Co-Op: Player 1 (Cyan) | 2P Co-Op: Player 2 (Gold) |
| :--- | :--- | :--- | :--- |
| **Thrust Left / Right** | `Left` / `Right` or `A` / `D` | `A` / `D` | `Left` / `Right` |
| **Strafe Up / Down** | `Up` / `Down` or `W` / `S` | `W` / `S` | `Up` / `Down` |
| **Fire Twin Plasma** | `Space` or `Z` | `Space` or `F` | `Enter`, `Right Ctrl` or `/` |
| **90° Knife-Edge Roll** | Hold `Shift` / `X` / `C` (or `Fire + Up/Down`) | Hold `Left Shift` or `Q` | Hold `Right Shift` |

### Key Tactical Maneuvers
- **180° Reverse-Flip:** Tap the horizontal key opposite your current flight direction while at speed. Your Ray executes a 220 ms banking turn with a synchronized velocity reversal and vertical lift pulse (fire briefly pauses)—ideal for shaking off pursuing homing mines.
- **90° Knife-Edge Roll:** Holding `Shift` (or holding `Fire` while strafing vertically) rolls your Ray 90° onto its wingtip, shrinking its vertical collision profile by **65%** so you can slice cleanly between narrow armored bulkheads.
- **Energy Shield:** Your Ray starts each sortie with an energy shield (`2` to `4` bars depending on difficulty) that absorbs enemy plasma hits and mine grazes. **Note:** Armored deck bulkheads are solid—always steer around or knife-edge past walls!


---

### Visual feedback (v0.6.3)
Twin cyan/gold beams have narrow bright cores without circular halos. Engine flames extend with speed; sparks are short directional streaks. A shield ring appears only briefly on shield damage. Destroyed surface installations leave visible wreck marks. During escape, warning tint and audio cues signal urgency.

## 4. Commander Radio Comms & Early Warnings
During flight, Command Control transmits filtered radio callouts accompanied by an animated **CMD RADIO** banner at the top of the HUD:
- **Incoming Wave Alerts (`1.1s` advance warning):** *"Warning! Bogeys inbound!"*, *"Alert! Interceptor squadron approaching!"*, or *"Caution! Armored drones entering airspace!"*
- **Tactical & Critical Alerts:** *"Proximity alert! Homing mine deployed!"*, *"Shields critical! Evade enemy fire!"*, *"Mayday! Last Ray on station — fly smart!"* (final reserve craft), *"Defense grid down! Runway clear — land now!"*, and *"Reactor destabilized — punch out of the blast zone!"* (core overload victory).

---

## 5. Target & Hazard Identification
- **Enemy Squadrons:**
  - *Crimson Dart Scouts* (fast sine-wave formations; `150` pts, `+500` Wave Wipe bonus).
  - *Viper Interceptors* (twin-prong assault fighters).
  - *Aegis Shield Drones* (armored purple drones requiring `2` hits; `220` pts).
- **Surface Installations:**
  - *Radar Arrays*, *Pressurized Fuel Silos*, *Tracking Plasma Turrets*, and *Reactor Cooling Cores*. Points and HP vary by sector; late-sector cores may require five hits.
- **Homing Mines (Immune to normal fire):** Launched from glowing deck ports. Weapons cannot destroy them—bait them into sharp turns until their internal fuel timer expires, or collect an EMP capsule to clear nearby mines.

---

## 6. Runway Landing & Reactor Overload Minigame
Once enough surface installations or fighter waves are destroyed, **LAND NOW!** flashes and **RWY-01** illuminates in green. Align with the runway and release thrust to slow below the landing speed threshold. Touchdown is automatic; the short 0.5-second landing/arming animation lowers the craft visually. Release Fire.

**Reactor sabotage:** a white marker moves back and forth along a colored bar. Press Fire (Space/Z; either pilot's Fire in co-op) when the marker is closest to the center of the green zone. The displayed SYNC percentage and BASE BONUS are the potential reward: 1,000–10,000 points. The exact center is worth 10,000. PERFECT indicates at least 90% sync; GOOD at least 72%; LOW SYNC below that. The mini-game is not pass/fail: even a poor press or the 7-second timeout triggers overload (timeout gives 1,000). The reward is not paid until escape succeeds; difficulty adjusts it (Easy ×0.8, Medium ×1, Hard ×1.5).

**Emergency takeoff and escape:** the Ray turns toward the nearest end of the carrier, visually lifts off and has 4.5 seconds to cross the indicated boundary. Hold the matching thrust key (Left/Right or A/D; co-op uses its existing controls). In TITANIUM and OBSIDIAN escape LEFT; on other stock sectors escape RIGHT. The first part of the escape shows the timing result and pending base bonus. Hazards are non-damaging during escape; a pilot who fails to leave loses a craft. If nobody escapes, retry the sector with remaining lives or reach Game Over. A surviving co-op pilot can complete the sector. Successful escape triggers a short destruction burst and debrief showing actual difficulty-adjusted awarded points and campaign progress; Enter continues.


---

## 7. Display, Camera & System Hotkeys
- **`[V]` — Live Camera Projection Switch:** Toggle anytime between **Classic 2.5D Top-Down** and **Oblique 3D Slant** (*kosa 2.5D projekcija*).
- **`[R]` (Title Screen) — Video Mode:** Cycle classic DOS (`640x400`, `640x480`, `800x600`, `1024x768`, `1280x960`) and widescreen (`1280x720`, `1280x800`, `1440x900`, `1600x900`, `1920x1080`) resolutions.
- **`[F11]`** Fullscreen | **`[M]`** Cycle Audio (`SFX + RADIO VOICE` / `OFF (MUTED)` / `SFX ONLY`) | **`[P]`** Pause | **`[F1]`** Quick Help | **`[Esc]`** Return to Title


## 8. Scores and persistence

The title displays a single global best individual score. Selected difficulty, projection, audio mode, mixer volumes, player mode and resolution are restored on next launch. Settings and scores are stored outside the repository (see [Upgrade](UPGRADE.md)). The scanner uses violet ticks for remaining surface targets; T and W indicate remaining targets and cleared/required waves. F1 works from the title as well as during flight; P pauses active flight, reactor and escape.

## 9. Industrial deck and audio mixer

The surface service bays are flat, non-collidable decoration: FERRUM uses ventilation louvers, GLACIUM cooling pipes, PYRIUM thermal fins, IRIDIUM PRIME symmetrical armored panels, TITANIUM armored machinery and NEXIUM data conduits, OBSIDIAN blast shutters and NOVA CORE armored energy channels. Mine-port shutters animate as the global mine timer approaches launch (a port is not guaranteed to launch). Raised bulkheads remain solid. Radar, turret, fuel and core installations retain their original hitboxes, health and point values. Their angular wrecks are cosmetic. Enemy silhouettes and the player's wing panels have been refined without changing gameplay. Thin plasma beams remain unchanged from v0.6.1.

Press **F2** on the title or during play to open the audio mixer. Up/Down selects Music, Sound FX, Engine or Radio. Left/Right changes the selected volume by 5%; Home restores defaults (40/80/35/85% respectively). Enter, Esc or F2 closes the mixer. During play the mixer pauses the simulation and continuous audio layers; title music remains available for adjustment. M still cycles the original master audio modes (OFF mutes all; SFX ONLY disables radio speech but allows music/engine; SFX + RADIO VOICE enables all layers). Set Music to 0 for classic effects-only play, and Engine to 0 if desired. Settings are saved automatically.

Original procedural music changes with the title, normal flight, reactor and escape phases. The turbine blends a low and high harmonic loop according to the fastest living unescaped craft, with a stronger escape bed. Radio activity ducks music and engine. The alarm repeats during escape and accelerates near the deadline. Stage-clear fanfare plays without the combat loop. Audio is generated at startup, not downloaded; this may add a short launch delay. No new audio files or asset rebuild are needed for source execution.

## 10. Current release screenshots

Run `python capture_screenshots.py` to create title, classic combat, oblique co-op, reactor, help, pause, escape, stage-clear, beam, mixer, eight sector showcases, touchdown, finale, matched classic/oblique installations and left escape captures in `docs/screenshots/`. See [screenshot index](docs/screenshots/README.md).

## 11. Oblique installation visibility

The slanted view now uses projected solid meshes for the four installation types and their wrecks. Radar masts rise above the deck, turrets have armored rotating twin barrels, fuel silos have tall cylindrical tanks, and cores have raised energy assemblies. Dark sides, brighter upper surfaces and ground shadows increase contrast. The higher artwork does not increase hitboxes or create new walls. Classic view retains the previous sprite artwork.


## 12. Arcade bonuses and supply capsules (v0.7.0)

**Chain:** Destroy a fighter or surface installation with your plasma within 2.5 seconds of the previous credited kill. Kills 1–2 earn x1, 3–4 x2, 5–6 x3, 7–8 x4, 9 and later x5. The HUD shows chain, multiplier and remaining time. Taking a real hit (including a shield hit), timeout, landing or a new sortie resets the chain. Wave-wipe, reactor, pickup and near-miss rewards do not receive the combo multiplier. Difficulty still adjusts the awarded points.

| Capsule | Effect |
|---|---|
| SHIELD (green +) | Restores one shield bar, up to capacity; if full, awards 150 base points. |
| RAPID (gold chevrons) | Faster twin-plasma fire for 8 seconds of combat; recollect to refresh, not stack. |
| EMP (violet lightning) | Automatically clears hostile plasma and mines within 250 logical units of the collecting craft, and delays nearby living fighters' next shot by at least 2 seconds. No kill points; no damage to installations or fighters. |

Every fourth credited combat kill across living pilots attempts a drop in a safe nearby location; types rotate SHIELD, RAPID, EMP. A capsule lasts 12 seconds, flashes near expiry, and is collected automatically by flying within range. At most three capsules are present. In co-op the closest living pilot receives the pickup; ties go to P1. Each pilot keeps an independent kill chain. On death rapid fire is lost, while uncollected capsules remain until expiry or stage/turn reset. Landing removes all capsules and rapid fire.

**Near miss:** Dodge hostile plasma within 18 logical units of your actual hitbox, then move safely away. A completed close pass gives 100 base points, at most once per bolt per pilot, with a 0.8-second per-pilot reward cooldown. No bonus for invulnerable pilots, collisions or grazing walls.

The old global high score remains; in v0.9.0 an extra life is awarded every 20,000 points (formerly 10,000); the new scoring system makes scores and lives easier to gain, so pre-v0.7.0 records are not directly comparable. These values are initial playtest tuning. See screenshot index for staged matched views `22_arcade_classic.png` and `23_arcade_oblique.png`, generated locally.


## 13. Enemy formations (v0.7.2)

- **Scout Sweep:** five light fighters in a staggered sinusoidal line, direct single shots.
- **Interceptor Wedge:** five fast fighters in a V, with limited vertical tracking and short, capped lead on their single shots.
- **Armored Column:** five slow two-hit drones in a staggered column; paired spread bolts at a slower cadence.
- **Split Flank:** two separated pairs and a trailing central fighter; modest tracking and short lead.

Patterns rotate by sector. All formations still contain five enemies; destroy all five with plasma for the existing wave-wipe bonus and progress toward runway unlock. The HUD, radio, controls, pickup effects and collision rules are unchanged. Final sectors are ordinary carrier missions, not a new boss mechanic. On NOVA CORE, sabotage and escape as usual, then continue into a faster loop or return to the title.


## 14. Volumetric oblique view and EMP feedback (v0.7.3)

Use V to switch views. In oblique view, bulkheads are visibly taller, with ribs and a yellow base lip indicating their footprint. Collision rules are unchanged: do not confuse the roof silhouette with the footprint. The XF-14 and enemy fighters have shaded 3D-style geometry; bank, knife-edge roll and reverse flip change its orientation. Supply capsules rotate above the deck but pickup still uses the same 37-unit world-space radius. Classic view retains its prior graphics.

Fly through a violet EMP capsule; no button or stored charge. A half-second segmented electrical pulse and a dedicated sound identify activation. `EMP: 7 CLEAR / 2 JAM`, for example, means seven hostile bolts/mines removed and two nearby living fighters had their firing timers postponed. A timer already above two seconds is not shortened. Fighters continue moving and remain dangerous on contact; surface turrets are not jammed. Other pilots' shots are safe. Shield and rapid-fire pickups have separate audio cues.

## 15. Arcade front end (v0.8.0)

**Hall of Fame:** press H (controller X) on the title. The top ten individual pilot scores are ranked together across difficulty and player modes; each row identifies difficulty, mode (1P, 2A, 2C) and pilot. At game over, or when returning to title from a completed sector debrief, qualifying scores prompt for three initials. Type A–Z/0–9 or use Left/Right to choose a position and Up/Down to change the character. Enter/A saves; Esc/B skips. In multiplayer, eligible pilots enter initials sequentially. Equal scores do not displace an existing tenth-place record. The previous scalar best remains visible as the legacy best, not a fabricated leaderboard entry. Quitting a live mission does not create a leaderboard entry.

**Gamepad:** common raw SDL mapping: left stick axes 0/1 or first D-pad hat, A/button 0 fire, B/button 1 roll, X/button 2 scores on title or retry after game over, Y/button 3 camera, Back/button 6 return, Start/button 7 pause or confirm. A confirms in menus. Keyboard settings P/D/R/F2 remain available. In co-op the two connected pads are assigned to P1/P2 in connection order; either can control the single active pilot in solo/hot-seat. Keyboard and pads can be combined, opposite directions cancel. Unplugging a pad clears its input; other pad keeps its slot. Mapping varies by controller/OS; physical device testing is pending and there is no remapping screen yet.

**Attract:** leave the title idle for 18 seconds. The automated pilot plays a separate simulation for up to 24 seconds or until game over. Title music continues; demo effects and radio are suppressed. Press a key or move/press a pad control to return to title. Demo points never enter your save.

**Retry:** after game over, finish or skip initials entry, then F5 (controller X) starts a new run at FERRUM with the current settings. Enter/A returns to title. Existing records are retained; retry resets lives, run score and progression.

## 16. Release candidate diagnostics (v0.9.0)

F3 toggles the FPS, mean frame time in milliseconds and fixed simulation steps for the latest frame. Loss of window focus pauses active flight, reactor or escape; resume with P or Start. The 20,000-point extra-life interval is provisional. See [Distribution](DISTRIBUTION.md) for Windows and Linux packages.

## 17. Public preview

Version 0.9.1 changes only public presentation and release infrastructure. Sector IV is now IRIDIUM PRIME; its internal ID and geometry are unchanged. Source edition, MIT, AS IS; see [README](README.md) and [Distribution](DISTRIBUTION.md).
