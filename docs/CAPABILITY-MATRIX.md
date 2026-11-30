# Ableton capability matrix, Phase 2 (Live 12.4.16, Faderhand 0.2.0; 2026-11-10)

Status:
- **Working**: performed in Live, read back, persisted through save and reopen where that applies, and proven
  audible where that applies. The test is named.
- **Partial**: works with a stated limit.
- **Untested**: built, not yet proven in Live.
- **Missing**: not built yet.
- **Unsupported**: the LOM can't do it; the alternative route is named.

Route: LOM (direct API), REC (real-time recording through the LOM), ALS (validated saved-set editing), UI (screen
automation), OFF (offline file processing).

## Automation (priority 1)

| Operation | Status | Route | Evidence / limit |
|---|---|---|---|
| list automatable parameters (mixer, devices, rack chains) | Working | LOM | `list_automatable_parameters` |
| Session clip envelopes: points (ramp/step), shapes (ramp, fade, sweep, hold, pulse, sine; linear/ease/exp/log) | Working | LOM | `tests/test_automation_session.py`: native Auto Filter and Vital, 8 bars |
| musical time (bar.beat.sixteenth → beats, no drift) | Working | — | values land on the intended bars to 1e-4 beat |
| read, copy, delete, validate (incl. loop wrap) | Working | LOM | wrap jump 0.0 |
| mixer volume, pan, sends, rack-chain device params, macros | Working | LOM | volume dip, reverb send rise and reset tested |
| Vital parameters | Working (after configuring) | ALS + LOM | **Vital 1.6.4 (universal) installed 2026-11-10 with the owner's yes: Live now lists and runs the VST3 natively**, with values in Vital's units ("69.6 semitones"); the cutoff measured −39.2 → −6.2 dB. The same IDs configure AU and VST3. The VST3 ignores @values (it restores its own state). Before that: Vital 1.0.7 was Intel-only, so Live loads only its AU, with 772 parameters hidden. a saved-set edit tool (not in the public release) adds them to the Configure list; then the cutoff is automatable: −51.8 → −10.0 dB measured |
| playback follows the envelope | Working | LOM + capture | in-Live capture at about 10 Hz |
| rendered audio reflects automation | Working | REC + OFF | Main resampled; per-bar RMS rises over bars 1–6, holds in 7, falls through 8 |
| persists through save and reopen | Working | — | Session and Arrangement, native and Vital |
| Arrangement automation | Working | REC | `record_arrangement_automation`: lanes can't be drawn through the LOM; recorded in real time instead, and playback matches to 0.005. `tests/test_automation_arrangement.py` |
| curve tension (control_coefficients) | Unsupported | — | no effect on 12.4.x; use dense ramp points (`curve=`) |
| copying session envelopes into the Arrangement | Unsupported on instrument tracks | — | measured: `duplicate_clip_to_arrangement` drops them; use REC |

## Routing and sidechain (priority 2)

| Operation | Status | Route | Evidence / limit |
|---|---|---|---|
| returns, sends in dB, buses, routing graph | Working | LOM | Phase 1 tests, re-run after reopen |
| Compressor sidechain: inspect, set source, S/C params | Working | LOM | `tests/test_sidechain.py`: 12.1 dB ducking on the beat; 1.6 dB with no trigger; 0.09 dB with S/C off; survives reopen |
| own-track sidechain refused | Working | — | — |
| other devices' sidechain source (Glue, Gate, Auto Filter, Multiband) | Untested on 12.4.16 | LOM | livebridge reports no routing on 12.4.5; check with `inspect_device_sidechain` |
| parallel effects bus | Working | LOM | an Echo return fed by sends, audibly measured (`test_returns.py`); a parallel rack (below) |

## Racks (priority 3)

| Operation | Status | Route | Evidence / limit |
|---|---|---|---|
| create Audio Effect / Instrument / MIDI / Drum Rack, add chains, insert devices in chains | Working | LOM | an 808 rack (Clean; EQ Eight HP 48 dB at 150 Hz plus Saturator); survives reopen |
| chain volume, pan, on/off | Working | LOM | blend −12.4 dB against −15.2 dB clean: no cancellation |
| show macros, set macro values | Working | LOM | — |
| map a macro to a parameter | Working | LOM marks + ALS | a saved-set edit tool (not in the public release): mark the target with a sentinel display value through the LOM, save, then the tool writes a `<KeyMidi>` block (channel 16, controller = macro index) and the range into a copy of the set and places the macro at the restored value. Tested: Grit → Saturator Drive 0–24 dB inside a rack chain; +4.7 dB audible; survives Live's own save and reopen |
| delete, reorder or duplicate chains; save a rack preset | Unsupported | UI / ALS | — |

## Resampling and audio editing (priority 4)

| Operation | Status | Route | Evidence / limit |
|---|---|---|---|
| record a track's output or the Main (Resampling) for exact bars | Working | LOM | `record_track_audio`: `fire(record_length)` works on 12.4.16; 8 beats exact. A slot past the last scene adds empty scenes (up to 16); a take written to a Temp Project is flagged |
| audio clip from file (Session slot or Arrangement) | Working | LOM | `create_audio_clip` |
| pitch coarse/fine, gain, warp on/off, warp mode, markers, loop | Working | LOM | survive reopen; the start marker is written while looping (Live ignores it otherwise) |
| warp markers add/move/remove | Working | LOM | — |
| reverse | Unsupported in LOM | OFF | `tools/wav_reverse.py`, then `create_audio_clip` |
| fades, consolidate, split, freeze, flatten | Unsupported | UI / OFF | — |
| audio-to-MIDI | Missing | UI | — |

## Plugins (priority 5)

| Operation | Status | Route | Evidence / limit |
|---|---|---|---|
| inventory, loads (196 entries) | Working | LOM | Phase 1 bench |
| version change check (Vital 1.0.7 → 1.6.4) | Working | REC + OFF | an 808 part (Vital preset "Bass - 808 Glide") re-rendered from a copy: LUFS, peak, RMS and bands match the 1.0.7 render (−21.12 LUFS each). The null doesn't cancel, but neither do two 1.6.4 renders (per-note randomness). `tools/compare_render_window.py` |
| parameters of large plugins (Serum 2, Vital, Analog Lab V…) | Partial | ALS | only Device On until configured; the ALS tool fills the Configure list (AU tested with Vital). **Live pushes each slot's stored value into the plugin on load**: pass `@value` or set values after reopening |
| presets (`presets`, `selected_preset_index`) | Untested here | LOM | livebridge: Serum 2 and Apple AUs report only "Default" |
| snapshots, A/B parameter sets, bypass | Working | LOM | Phase 1 `snapshot_device` / `restore_device_snapshot`, `set_device_on` |

## Rendering and project (priority 6)

| Operation | Status | Route | Evidence / limit |
|---|---|---|---|
| render without dialogs | Working | REC + OFF | resample the Main for N bars, then `tools/audio_check.py`. The file peak equals the meter (−12.38 dBFS), which confirms the meter offset |
| audio checks: duration, rate, channels, peak, true peak, LUFS, clipping, silence, loop seam | Working | OFF | `tools/audio_check.py` (targets: exploration −18.9, combat −15.4 LUFS) |
| Save | Working | UI | File > Save Live Set (background menu) |
| Save As | Working | UI | dialog under background control |
| Export Audio (Main) | Working | UI | `export_audio` (`tools/live_export.py`): File > Export Audio/Video by macOS Accessibility in the background, no full-screen control. Range fields stepped and read back, switches set by name, save panel by Go to Folder, the file moved to the requested path; an existing path is refused. Tested 2026-11-12 on Live 12.4.16: 8 bars at 140 BPM in 8.8 s, exact length (13.7143 s), Normalize on/off verified by peak; a long export waits for Live's render to finish. Tested again 2026-11-27 from Faderhand (macOS 27): 2 bars of a soloed track exported in 6.6 s, sample-identical to a real-time resample of the same bars (null −262.8 dB). One press on Save was lost on the first try; the exporter now presses again while the panel stays open, and cancels both windows if it never closes |
| Export stems (one track) | Unsupported | UI | the Rendered Track pop-up can't be opened by background control; record per-part stems in real time with `record_tracks_audio` |
| tempo, time signature, loop brace, playhead | Working | LOM | `set_song_time`. **Playback starts from the start marker (`Song.start_time`), not the playhead**: `position=` sets both (a render cued by the playhead alone started at beat 0) |
| project sample rate | Unsupported | UI | Settings > Audio sets Live's engine rate. Match it to your project's render rate |

## Arrangement and clips (priority 7)

| Operation | Status | Route | Evidence / limit |
|---|---|---|---|
| Session → Arrangement copy at a bar | Working | LOM | envelopes dropped on instrument tracks |
| delete an Arrangement clip | Working | LOM | `delete_arrangement_clip`, by start position (`at`) or index; scratch-guarded |
| create a MIDI clip in the Arrangement | Working | LOM | `create_arrangement_midi_clip` (Track.create_midi_clip) |
| move, copy, trim, split Arrangement clips | Working | LOM | `tests/test_arrangement_edit.py` proves each by null test on deterministic audio: split −215.6 dB, move −45.5 dB, head trim −39 dB (Live's automatic clip-edge fade). There's no move or resize API: a move is a verified copy plus delete through a temporary spot; an unlooped clip's span is its loop_start/loop_end |
| clip fades | Unsupported | OFF / UI | not in the LOM (Live adds a short automatic edge fade); render fades offline, or draw them in the UI |
| take lanes / comping | Untested | LOM | `Track.create_take_lane`, `take_lanes` exist on 12.4.16 |
| MIDI velocity / expression edits: velocity, chance, velocity range, release velocity, mute | Working | LOM | `get_clip_notes`, `set_note_expression` (`get_all_notes_extended`, `apply_note_modifications`). `tests/test_note_expression.py`: 18/18 on Live 12.4.16, in a Session and an Arrangement clip; nothing moved. Audible: a 3+3+2 hat pattern through Operator (Osc-A Lev < Vel 100%), resampled. Flat velocity 100 gave every 16th at -16.26 dBFS; the pattern gave -14.61 (110), -15.42 (105), -21.25 (75), -22.44 (70), r = 0.9997 with the velocities. Offline: `tests/offline/test_note_expression.py` |
| quantize notes: any grid, strength, swing, ends, a note selection | Working | LOM | `quantize_notes`, through the note API (`apply_note_modifications` moves notes; Live's own `Clip.quantize` has fixed grids and no selection). `tests/test_groove.py` on Live 12.4.16: strength 50 halfway, strength 100 on the 16ths with lengths kept, swing 66 with the 3 hats that now ran into the next shortened as Live does (predicted and read back), ends, collisions refused with nothing written |
| groove pool: list and load Live's grooves, change a groove, the Global Amount, assign a groove to a clip | Working | LOM | `list_grooves` (219 in the Core Library), `load_groove` (browser `load_item` puts a .agr in the pool, no clip changes), `set_groove` (timing, random, quantize 0-100 %, velocity -100..100 %, base), `set_groove_amount` (0-131.25 %), `set_clip_groove`, `get_groove_pool(clips=True)`. Audible: hats rendered with Swing 16ths 66 at Global Amount 100 moved every off 16th 41.7 ms late (a triplet at 120 BPM) and every on-beat 16th 0.0 ms |
| remove a clip's groove | Unsupported | LOM | `Clip.groove` refuses None and has no deleter on 12.4.16; set the groove's amounts to 0 or the Global Amount down |
| a pitch parameter follows a clip's notes | Working | LOM | `follow_notes`: one clip-envelope step per onset (lowest or highest note plus a transpose), as a MIDI note for note parameters or as Hz for frequency parameters. Session clips only (Arrangement clips have no clip envelopes in the API). Polled during playback: Roar's FB Note stepped E3, G3, A3 with the bass |
| amp-feedback bass chain (`build_feedback_bass`) | Working | LOM | One rack after the instrument: Auto Filter (Vowel), Saturator (Waveshaper, DC filter), Spectral Resonator, Roar (tuned feedback), EQ Eight (tilt), Limiter (-1 dB); presets subtle, growl, screaming. `tests/test_feedback_bass.py` on Live 12.4.16: 27 settings read back; every preset dies away after the notes (growl's rest bar reaches digital silence, screaming's 1.2 s resonator tail falls from -31.6 to -74 dBFS) and peaks at -1.0 dBFS or below, also with the bass 6 dB hotter; following the notes takes the static E3 resonance out of a G bar by 74.7 dB. Roar's loop self-oscillates and keeps ringing past its Fb Gate once Feedback x Shaper 1 Amt is too high (growl at 55 %, screaming at 65 % shaper); the presets sit below that edge |
| Spectral Resonator / Roar MIDI sidechain (resonance from another track's notes) | Unsupported | LOM | neither device exposes sidechain routing; Spectral Resonator's MIDI mode isn't a parameter; use `follow_notes` |
| search the browser by name; list this machine's plugins | Working | LOM | `search_browser` (every word in the name or folder path, best match first, one result per file), `list_plugins` (read from the browser, so no stored list). Measured on Live 12.4.16: the whole browser is about 27,000 items; the largest category (samples, 9,058) indexes in 0.41 s, instruments (2,729) in 0.27 s. Results' URIs loaded with `load_effect` (808 Pure rack, Glue Compressor). 198 plugins (89 AUv2, 47 VST, 62 VST3); preset files in plugin folders left out. An instrument loaded on an audio track makes Live create a new MIDI track: `load_effect` refuses it as not landing on the track. `tests/test_browser_search.py`: 11/11 on Live 12.4.16. Deleting a track holding the Vital VST3 hung Live 12.4.16 (2026-11-30), so the test loads no plugins |

## A/B (priority 8)

| Operation | Status | Route | Evidence / limit |
|---|---|---|---|
| preserve state, alternate, render both, loudness-match, measure, restore or keep | Working | LOM + REC + OFF | `tools/ab_compare.py SPEC.json [--keep A|B]` (`tests/specs/ab_808_grit.json`): Grit 40 vs 115 rendered 8 s each, B +3.5 LUFS, +9.5 dB mid share, −3.3 dB sub share; matched copies written; original restored. Scratch sets only. Reports numbers, never a verdict |

## Write protection 0.5.0 (current): no approval codes

the owner, 2026-11-10: "Will other people have to run the code? If so just remove it". The code flow (0.4.0) and the
"approval off" setting are gone. Edits run on any saved Set; untitled Sets are refused; deletes need a disposable Set;
transport that would record counts as an edit; stop always runs; loopback only. Offline: `tests/offline/test_policy.py`
16 tests. Live: see the 0.5.0 results below once run. The 0.3.0 and 0.4.0 sections that follow are history.

## Write protection (0.3.0)

| Operation | Status | Evidence |
|---|---|---|
| refuse every Set-changing command until the open Set is authorized | Working | `tests/test_e2e_release.py refuse`: 20 protected commands refused, the Set unchanged, inspection still working |
| authorization bound to the Set (path + `set_id` stored in it + session key); mismatched identity refused | Working | `refuse`: a wrong `set_id` and a wrong path were both refused |
| opening another Set ends it | Working | `switched`: the control script is re-created on Set load (new session key); writes refused |
| reopening needs a fresh authorization; built material survives | Working | `reopened`: 8/8 |
| Save As to a new path ends it | Working | Live check, 2026-11-10: authorized `Release E2E`, Save As to `Release E2E SaveAs` → status not authorized; the next write was refused and the authorization revoked with the reason "the open Set changed". The control script isn't re-created by Save As and the copy keeps its stored `set_id`, so the path check is what catches it |
| classifier, fail-closed logic, validation | Working | `tests/offline/test_policy.py`: 18 tests; every command classified, unknown = write |

## Write protection 0.4.0 (Faderhand), tested in Live 2026-11-10

All PASS on Live 12.4.16, macOS:
- **refuse 17/17:**
  - connection, name and version; reconnection after a dropped half-request;
  - 20 protected actions refused, the Set unchanged, inspection working;
  - a direct TCP write refused;
  - a wrong set_id or path refused;
  - a request alone grants nothing and its reply carries no code;
  - a write refused while approval is pending;
  - a wrong code refused and the request ended; a confirm without a request refused;
  - an expired code refused.
- **Codes read by the owner from Live's status bar:**
  - a replaced code refused, the right code granted, a replayed code refused;
  - a code requested before a Set switch is dead after it;
  - re-approval after a reopen works.
- **write 15/15** (incl. an Apple AU plugin), **switched 2/2**, **reopened 7/7**, **reapproved 2/2**, **untitled 3/3**.
- **Transport:**
  - launching an empty slot on an armed track is refused while unauthorized;
  - with Arrangement Record on, `continue` is refused and `stop` allowed (stop is always allowed: found in Live).
- **Approval off:** turning it off needs one code (refused otherwise, tested offline). With it off, an edit in a
  never-approved Set worked; untitled Sets are still refused.
- **Found and fixed in Live:**
  - the status bar clears a control script's message after a few seconds, so the code is re-shown every second;
  - `stop` was blocked while recording.
- **Offline:** 43 tests.

## Safety rules learned in Live (all enforced in code)

- An armed **or controller-armed (implicit)** MIDI track records silence over its clips during an Arrangement
  pass. The recorder selects the Main and refuses while any track is armed.
- A gesture begun in the tick that recording starts is dropped. The recorder waits half a beat.
- Stopping Session clips detaches tracks from the Arrangement: `back_to_arrangement` first.
- `play` right after a record launch restarts the transport and cuts the recording.
- Track meters read before mute and solo, and solo overrides mute (Phase 1).
