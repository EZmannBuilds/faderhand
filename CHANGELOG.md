# Changelog

## Unreleased

- **Knowledge pack** (`skill/faderhand/knowledge/`): seven lessons, as `LESSONS.md` and `lessons.json` (schema
  `faderhand.knowledge/1`). Two are sourced drill conventions; five are measured findings, offline and in Live:
  - Live's "808 Pure" rings on after note-off, so shorter notes make no low-end space;
  - gating and ducking the 808 solve different problems;
  - how deep to duck the 808 under the kick;
  - thinning hats makes space but costs top end;
  - printed stems give an exact wetness ground truth.

  The lessons come from a private training lab that is not part of Faderhand: only cleared lessons ship. No
  preferences, project decisions, song material, generator output or non-commercial model output. `SKILL.md` routes
  to the pack. New offline test: `tests/offline/test_knowledge_pack.py`.
- **Four commands from the development line**, now in the Remote Script's extensions (`EXT_VERSION` 0.3.0, loaded
  with `reload_extensions`, no Live restart) and the MCP server (83 tools):
  - **`find_parameter`**: every parameter with a given name on any device of a track, racks and nested racks
    included, with the address `set_device_parameter` takes.
  - **`set_parameter_by_name`**: sets that parameter wherever it is. An ambiguous name writes nothing and lists every
    match (narrow it with `prefer` or `device_name`).
  - **`cut_arrangement_range`**: empties a stretch of the Arrangement on one or more tracks, splitting the clips that
    cross its edges. It deletes, so it runs only in a disposable Set, like the other deletes.
  - **`record_tracks_audio`**: records several tracks' outputs in one real-time pass, one take per destination track.
- **MIDI velocity and expression edits** (roadmap item; `EXT_VERSION` 0.4.0, 85 tools in 13 groups):
  - **`get_clip_notes`**: a MIDI clip's notes with their ids, velocity, chance, velocity range, release velocity and
    mute, filtered by pitch, time range or grid position, with a velocity summary per 16th of the bar.
  - **`set_note_expression`**: changes those on existing notes, nothing added, removed or moved. Velocity takes one
    base (a value, a pattern cycled per onset, or a ramp), then scale, offset and a seeded humanize, kept in 1-127.
    Every changed note is read back; `dry_run` shows the plan without writing.
  - Offline: `tests/offline/test_note_expression.py` (a fake clip with Live's note API). In Live:
    `tests/test_note_expression.py`, 18/18 on Live 12.4.16. Rendered through Operator, a 3+3+2 hat pattern moved
    each 16th's peak with its velocity (-14.6 dBFS at 110 to -22.4 at 70; flat velocity gave one level).
  - The README's group counts are corrected for the commands above.
- **The installed development line, brought into main** (`EXT_VERSION` 0.5.0, 86 tools). Two commands the
  installed Remote Script had changed since PR #3 ported the new ones:
  - **`delete_arrangement_clip`** finds the clip by its start (`at`, a song position) as well as by `index`,
    refuses an index out of range instead of deleting from the end, and reports what it deleted. It is now an MCP
    tool too. Like the other deletes, it runs only in a disposable Set.
  - **`record_track_audio`** checks the slot before it changes any routing. A slot just past the last scene adds
    empty scenes (up to 16) instead of failing with "list index out of range", and an occupied slot is refused. The
    status warns when Live wrote the take into a Temp Project because the Set isn't in a project folder yet.
  - Offline: `tests/offline/test_arrangement_and_recording.py` (fake Live objects). Not yet run in Live from main;
    the code is the installed copy's, which the score bus session used in Live (23 takes on one track).
  - With this, every command in the installed copy matches main, so the installed copy can be replaced with main.
- **`export_audio`** (87 tools), from the older ableton-tooling server: an offline export of the Main, faster than
  real time, through Live's own File > Export Audio/Video. `tools/live_export.py` drives the window with macOS
  Accessibility in the background, without taking the screen. It steps the range fields and reads them back, sets
  the window's switches by name, saves under a unique name and moves the file to the path asked for. It refuses an
  existing path, and it keeps waiting while Live renders a long export. Main only: background control can't open the
  Rendered Track pop-up. macOS only, and it needs Accessibility permission. Offline:
  `tests/offline/test_export_audio.py`. In Live (2026-11-27), a soloed export matched a real-time resample of the
  same bars sample for sample. One fix over the older copy: a press on Save can be lost, so the exporter presses
  again while the save panel stays open, and cancels both windows if it never closes (the older copy left Live
  behind an open panel). With this, Faderhand's server has every tool the ableton-tooling server had.
- **Groove and quantize** (roadmap item; `EXT_VERSION` 0.6.0, 94 tools in 14 groups):
  - **`quantize_notes`** moves notes toward a grid through the note API. It takes a note value or beats, a
    strength, MPC-style swing and optional ends, with the same note selection as `set_note_expression`.
    - Notes that would land on the same spot as another of their pitch are refused, with nothing written.
    - A note that now runs into the next of its pitch is shortened, as Live does, and the reply lists it.
    - Every moved note is read back.
  - **The groove pool:** `list_grooves` and `load_groove` (Live's 219 Core Library grooves and the User Library's),
    `get_groove_pool`, `set_groove` (timing, random, velocity, quantize, base), `set_groove_amount` (the Global
    Amount, 0-131.25 %) and `set_clip_groove`. Live's API can't remove a clip's groove.
  - `probe` paths gain `item:N` and `child:NAME` steps, to reach the groove pool and the browser.
  - Offline: `tests/offline/test_groove.py`. In Live: `tests/test_groove.py`, 13/13 on Live 12.4.16. A render with
    Swing 16ths 66 at Global Amount 100 moved every off 16th 41.7 ms late and left the on-beat 16ths in place.
- **Amp-feedback bass** (`build_feedback_bass`, `follow_notes`; `EXT_VERSION` 0.7.0, 96 tools in 15 groups),
  requested on 2026-11-16 and kept until now in the older ableton-tooling backlog. It is a tuned resonance fed back
  through distortion, like an amp feeding back, that tracks the bass. Stock devices, in one rack after the
  instrument: Auto Filter (Vowel), Saturator (Waveshaper), Spectral Resonator, Roar (tuned feedback), EQ Eight
  (tilt) and a Limiter at -1 dB. Three presets: subtle, growl, screaming.
  - Live's API can't route Spectral Resonator's or Roar's MIDI sidechain. So `follow_notes` writes the clip's notes
    into clip-envelope steps on Spectral Resonator's Freq and Roar's FB Note. It works on any note or frequency
    parameter, Session clips only.
  - Measured in Live, `tests/test_feedback_bass.py` passes 15/15:
    - every preset dies away after the notes and peaks at -1 dBFS or below, also with a 6 dB hotter bass;
    - following the notes takes the static resonance out of the G bar by 74.7 dB.
  - Roar's feedback self-oscillates and rings on past its Fb Gate when Feedback times Shaper 1 Amt is too high (the
    first growl at 55 % did), so the presets sit below that edge.
  - Offline: `tests/offline/test_feedback_bass.py`. It also checks every preset parameter name against the names
    Live 12.4.16 reported.
- **Browser search** (roadmap "better plugin discovery"; `EXT_VERSION` 0.8.0, 98 tools in 16 groups):
  - **`search_browser`** finds devices, presets, racks and plugins by name: every word, any order, in the name or
    its folder path. The device itself ranks before presets that mention it, and a file listed in several views
    comes back once with `also_at`. Samples, clips, packs and the current project are searched when asked. Each
    result has a `uri` for `load_effect`.
  - **`list_plugins`** lists this machine's plugins by format (AUv2, VST, VST3) and vendor, read from Live's browser
    now, so no list is stored. Preset files inside plugin folders are left out.
  - Categories are indexed on first use and kept until `refresh=True`. On Live 12.4.16 the whole browser was about
    27,000 items, and no category took more than 0.5 s.
  - Offline: `tests/offline/test_browser_search.py`. In Live: `tests/test_browser_search.py`, 11/11 on Live 12.4.16.

## v0.7.0-alpha.1 (2026-11-21)

Adds the Faderhand agent skill in `skill/faderhand/`. The MCP server and Remote Script are unchanged apart from the
version: still 79 tools, same port, same safety guards. `tooling_info` now reports version `0.7.0`.

- **`skill/faderhand/`: the Faderhand agent skill**, installed on its own. `SKILL.md` routes Live tasks, MIDI
  measurement, blueprint execution and Vital units.
  - Live recipes and safety rules (`daw/`) and calibrated Vital preset units (`vital/`).
  - `tools/midi_check.py` measures a MIDI file against genre ranges and lists what to revise. The ranges come from
    Groove MIDI, PDMX and Mutopia aggregates, or from documented first principles (`tools/TARGETS.md`,
    `tools/PROVENANCE.md`). Trap and drill report "no target yet": no cleared source covers them.
  - `tools/preflight.py` (checks that a planned silence or entrance really happens in the render) and
    `tools/audition.py` (measures candidate sounds for one part: articulation, tail, reach, colour and, in the mix,
    audible share).
  - Corpus tools that rebuild the aggregate numbers from the cleared sources only (`tools/corpus/`).
  - A ten-task benchmark with its scorer, blind A/B tooling and the 2026-11-18 results (`evaluation/`).
- **Music Production Blueprint v0 and 0.2** (`skill/faderhand/blueprint/`): a JSON Schema, a validator with semantic
  checks, a converter from an existing song's MIDI, and an example built on the benchmark's own fixture.
- **Tests:** 17 new offline tests (12 blueprint, 3 preflight, 2 audition); the offline suite has 53. CI now installs
  `mido` and `jsonschema`.
- **Separate skills, bundled on the website.** The AI Music Studio and WavRead skills stay in their own repositories,
  and the MIDI knowledge pages moved to the Studio. `docs/ARCHITECTURE-AND-DELIVERY-PLAN.md` has the split, the
  bundle proposal, the regression plan and the next phases.

## v0.6.0-alpha.1 (2026-11-14)

- **Renamed to Faderhand, for Ableton Live 12.** The control script folder and class are now `Faderhand`
  (status bar: "Faderhand: listening on port 9878"), `tooling_info` reports name `Faderhand` and version `0.6.0`,
  the MCP server id is `faderhand`, and the docs, issue-template links and security advisory URL point to
  https://github.com/EZmannBuilds/faderhand. Tool behavior, port, safety guards and the server file path
  (`server/ableton_tooling_server.py`) are unchanged.
- **Back-compat.** `tools/install_remote_script.sh` installs `Faderhand` and also updates an already existing
  `WavReadBridge` folder, so an old Control Surface slot keeps listening on 9878 (enable only one of the two).
  The server reads `FADERHAND_HOST` / `FADERHAND_PORT` first, then falls back to `WAVREAD_BRIDGE_HOST` /
  `WAVREAD_BRIDGE_PORT`. Existing `claude mcp add wavread-bridge` configs keep working until removed. The Set
  identity key (`wavread.set_id`) is unchanged so earlier Sets keep their identity.

## v0.5.0-alpha.1 (2026-11-10)

- **Approval codes removed.** Tools now edit whichever saved Set is open, with no approval step. `authorize_set`,
  `confirm_authorization`, `set_approval_mode` and `revoke_authorization` are gone (79 tools). Unsaved Sets are still
  refused, deletions still need a disposable Set, recording through transport still counts as a write, and stop
  always runs. Work on copies of Sets that matter.
- In Live (12.4.16, macOS): connection 4/4 and the delete guard 3/3 pass. The full edit suite last passed under 0.4.0.

## v0.4.0-alpha.1 (2026-11-10)

First public release, as WavRead MCP Bridge. An experimental developer preview.

- Write protection: every Live Set opens read-only, and edits need that Set to be approved. One central classifier
  covers every command; unknown commands count as writes. Approval ends on a Set switch, Save As or reload.
- Input checks: loopback-only connections, a 1 MB request cap, validated command names, parameters and audio paths.
- Edits need a one-time code that Live shows in its status bar (`authorize_set`, then `confirm_authorization`).
  Codes can be turned off after one approval (`set_approval_mode`). Untitled Sets are refused, recording through
  transport counts as a write, and an approval idles out after 30 minutes.
- The control script is named WavReadBridge; env vars `WAVREAD_BRIDGE_HOST` / `WAVREAD_BRIDGE_PORT`.
- 83 MCP tools for returns and sends, routing and audio buses, devices and parameters, racks, sidechain, automation,
  clips and recording, Arrangement editing, and metering.
- Offline test suite in CI; end-to-end tests in Live 12.4.16 on macOS.
