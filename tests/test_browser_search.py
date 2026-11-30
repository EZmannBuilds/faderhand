"""search_browser and list_plugins in Live (offline twin: tests/offline/test_browser_search.py):
  1. core devices come first for their own names (Reverb, Operator, EQ Eight, Glue Compressor);
  2. one result per file (808 Pure, found in Sounds and two Instruments views, comes back once with also_at);
  3. samples are searched only when asked; an unknown category is refused;
  4. every category indexes within its node budget, and quickly;
  5. list_plugins reads this machine's plugins with formats, and leaves preset files out;
  6. a search result's uri loads with load_browser_item (an effect on an audio track, a rack on a MIDI track).
Plugins aren't loaded here: deleting a track holding the Vital VST3 hung Live 12.4.16 on 2026-11-30.
usage: python3 tests/test_browser_search.py   (scratch set; results tests/results/browser-search.json)
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from lt import call, Log, LiveError, load
from lt import authorize
authorize()   # tests run only in saved disposable Sets

RES = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(RES, exist_ok=True)
log = Log(os.path.join(RES, "browser-search.json"))
call("reload_extensions")
PREFIX = "Tool Browser Test "


def clear():
    """Delete only the tracks this test made, by name; re-list after each delete (refs are indexes)."""
    while True:
        left = [t for t in call("list_tracks", devices=False) if t["name"].startswith(PREFIX)]
        if not left:
            return
        call("delete_track", track=left[-1]["ref"])


def top(q, **k):
    r = call("search_browser", query=q, limit=5, refresh=True, **k)
    return r, [(h["name"], h["category"]) for h in r["results"]]


clear()
for q, want in (("reverb", ("Reverb", "audio_effects")), ("operator", ("Operator", "instruments")),
                ("eq eight", ("EQ Eight", "audio_effects")), ("glue compressor", ("Glue Compressor", "audio_effects"))):
    r, got = top(q)
    log("%r finds the device first" % q, got[:1] == [want], top=got[:3], count=r["count"])

r, got = top("808 pure")
log("one result per file, with also_at", r["count"] == 1 and len(r["results"][0].get("also_at", [])) >= 1,
    result=r["results"][:1])

r, _ = top("808 kick")
s, sgot = top("808 kick", category="samples")
log("samples are searched only when asked", all(c != "samples" for _, c in [(h["name"], h["category"])
                                                                          for h in r["results"]]) and s["count"] > 0,
    default_count=r["count"], samples_count=s["count"], samples_top=sgot[:2])
try:
    call("search_browser", query="x", category="presets")
    log("an unknown category is refused", False)
except LiveError as e:
    log("an unknown category is refused", "unknown category" in str(e), error=str(e)[:100])

t0 = time.time()
r = call("search_browser", query="zzzqqq", category=["instruments", "audio_effects", "midi_effects", "drums",
                                                      "sounds", "plugins", "max_for_live", "user_library", "clips",
                                                      "samples", "packs"], refresh=True, timeout=120)
stats = r["categories"]
log("every category indexes fully, in under 2 s each", all(not v["truncated"] and v["index_seconds"] < 2
                                                            for v in stats.values()),
    items=sum(v["items"] for v in stats.values()), slowest=max(v["index_seconds"] for v in stats.values()),
    round_trip_s=round(time.time() - t0, 1))

p = call("list_plugins", refresh=True)
log("list_plugins reads this machine's plugins, presets left out", p["count"] > 0 and set(p["by_format"]) <=
    {"AUv2", "VST", "VST3"} and not any(x["name"].lower().endswith((".aupreset", ".vstpreset", ".fxp"))
                                         for x in p["plugins"]), count=p["count"], by_format=p["by_format"])

A = call("create_track", kind="audio", name=PREFIX + "audio")["ref"]
M = call("create_track", kind="midi", name=PREFIX + "midi")["ref"]
for track, q, want in ((A, "glue compressor", "Glue Compressor"), (M, "808 pure", "808 Pure")):
    uri = call("search_browser", query=q, limit=1)["results"][0]["uri"]
    try:
        v = load(track, uri)
        devs = [d["name"] for d in call("get_track_devices", track=track)["devices"]]
        log("a search result's uri loads: %s" % want, devs == [want], uri=uri, devices=devs)
    except LiveError as e:
        log("a search result's uri loads: %s" % want, False, uri=uri, error=str(e)[:160])
clear()

print("results:", os.path.join(RES, "browser-search.json"))
sys.exit(0 if all(x["ok"] for x in log.rows) else 1)
