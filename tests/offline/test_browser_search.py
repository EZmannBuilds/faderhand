"""search_browser and list_plugins, offline, against a fake of Live's browser tree (BrowserItems with name, uri,
source, is_loadable, is_device, is_folder, children), shaped like what Live 12.4.16 returned on 2026-11-30: the
same file under several views with one FileId, plugin folders by format and vendor, presets inside plugin folders.
The same commands in Live: tests/test_browser_search.py."""
import importlib.util
import os
import types

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
_spec = importlib.util.spec_from_file_location("faderhand_ext_browser", os.path.join(ROOT, "remote_script", "Faderhand", "ext.py"))
ext = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ext)


class Item(object):
    def __init__(self, name, children=(), uri=None, loadable=None, device=False):
        self.name, self.children = name, list(children)
        self.uri = uri or "query:Test#" + name.replace(" ", "%20")
        self.is_loadable = (not children) if loadable is None else loadable
        self.is_folder = bool(children) and not device
        self.is_device = device
        self.source = "Built-in"


def browser():
    pure = lambda view: Item("808 Pure.adg", uri="query:%s:FileId_5201" % view)
    return types.SimpleNamespace(
        instruments=Item("Instruments", [
            Item("Operator", [Item("FM Koto.adv"), Item("OP Bass.adv")], uri="query:Synths#Operator", loadable=True,
                 device=True),
            Item("Drift", [Item("Bass", [pure("Synths#Drift:Bass")])], loadable=False),
            Item("Instrument Rack", [Item("Bass", [pure("Synths#Instrument%20Rack:Bass")])], loadable=False)]),
        sounds=Item("Sounds", [Item("Bass", [pure("Sounds#Bass")], loadable=False)]),
        audio_effects=Item("Audio Effects", [
            Item("Reverb", [Item("Large Hall.adv")], uri="query:AudioFx#Reverb", loadable=True, device=True),
            Item("Hybrid Reverb", [], uri="query:AudioFx#Hybrid%20Reverb", loadable=True, device=True),
            Item("Glue Compressor", [Item("Bass - Punch.adv")], uri="query:AudioFx#Glue", loadable=True,
                 device=True)]),
        midi_effects=Item("MIDI Effects", []),
        drums=Item("Drums", [Item("Kick LD.aif")]),
        plugins=Item("Plug-Ins", [
            Item("AUv2", [Item("Vital Audio", [Item("Vital", uri="query:Plugins#AUv2:Vital%20Audio:Vital")],
                               loadable=False),
                          Item("Xfer Records", [Item("Serum 2", [Item("#default.aupreset")],
                                                     uri="query:Plugins#AUv2:Xfer:Serum%202", loadable=True)],
                               loadable=False)], loadable=False),
            Item("VST", [Item("Vital", uri="query:Plugins#VST:Vital")], loadable=False),
            Item("VST3", [Item("Vital Audio", [Item("Vital", uri="query:Plugins#VST3:Vital%20Audio:Vital")],
                               loadable=False)], loadable=False)], loadable=False),
        max_for_live=Item("Max for Live", []), user_library=Item("User Library", []),
        clips=Item("Clips", []), samples=Item("Samples", [Item("808 Kick.wav")]), packs=Item("Packs", []),
        current_project=Item("Current Project", []))


class CS(object):
    def __init__(self):
        b = browser()
        self.app = types.SimpleNamespace(browser=b)

    def application(self):
        return self.app


@pytest.fixture(autouse=True)
def fresh_index():
    ext._INDEX.clear()
    yield
    ext._INDEX.clear()


def names(r):
    return [(h["name"], h["category"]) for h in r["results"]]


def test_the_device_comes_before_presets_that_mention_it():
    r = ext.cmd_search_browser(CS(), "reverb")
    assert names(r)[0] == ("Reverb", "audio_effects")
    assert ("Hybrid Reverb", "audio_effects") in names(r)
    r = ext.cmd_search_browser(CS(), "Operator")
    assert names(r)[0] == ("Operator", "instruments")
    assert {"FM Koto.adv", "OP Bass.adv"} <= {h["name"] for h in r["results"]}     # found through the folder path


def test_every_word_must_appear_in_any_order():
    assert names(ext.cmd_search_browser(CS(), "compressor glue"))[0] == ("Glue Compressor", "audio_effects")
    assert ext.cmd_search_browser(CS(), "glue reverb")["count"] == 0


def test_one_result_per_file():
    r = ext.cmd_search_browser(CS(), "808 pure")
    assert r["count"] == 1
    hit = r["results"][0]
    assert hit["name"] == "808 Pure.adg" and len(hit["also_at"]) == 2


def test_folders_are_left_out_unless_asked():
    assert "Drift" not in [h["name"] for h in ext.cmd_search_browser(CS(), "drift")["results"]]
    assert "Drift" in [h["name"] for h in ext.cmd_search_browser(CS(), "drift", loadable_only=False)["results"]]


def test_categories():
    assert ext.cmd_search_browser(CS(), "808 kick")["count"] == 0                   # samples aren't searched by default
    r = ext.cmd_search_browser(CS(), "808 kick", category="samples")
    assert names(r) == [("808 Kick.wav", "samples")]
    r = ext.cmd_search_browser(CS(), "vital", category=["plugins"])
    assert sorted(h["format"] for h in r["results"]) == ["AUv2", "VST", "VST3"]
    with pytest.raises(ext.ToolError, match="unknown category"):
        ext.cmd_search_browser(CS(), "x", category="presets")
    with pytest.raises(ext.ToolError, match="empty"):
        ext.cmd_search_browser(CS(), "   ")


def test_limit_and_stats():
    r = ext.cmd_search_browser(CS(), "a", limit=2)
    assert len(r["results"]) == 2 and r["truncated"] and r["count"] > 2
    assert set(r["categories"]) == set(ext._DEFAULT_CATEGORIES)
    assert all(not s["truncated"] for s in r["categories"].values())


def test_the_index_is_kept_until_refresh():
    cs = CS()
    ext.cmd_search_browser(cs, "reverb", category="audio_effects")
    cs.app.browser.audio_effects.children.append(Item("Spectral Reverb", uri="query:AudioFx#Spectral", device=True))
    assert ext.cmd_search_browser(cs, "spectral", category="audio_effects")["count"] == 0
    assert ext.cmd_search_browser(cs, "spectral", category="audio_effects", refresh=True)["count"] == 1


def test_the_node_budget_stops_a_walk():
    e = ext._index_category(CS(), "instruments", budget=3)
    assert e["truncated"] and len(e["rows"]) == 3


def test_list_plugins():
    r = ext.cmd_list_plugins(CS())
    assert [(p["name"], p["format"], p["vendor"]) for p in r["plugins"]] == [
        ("Serum 2", "AUv2", "Xfer Records"), ("Vital", "AUv2", "Vital Audio"), ("Vital", "VST", None),
        ("Vital", "VST3", "Vital Audio")]
    assert r["by_format"] == {"AUv2": 2, "VST": 1, "VST3": 1}                       # the .aupreset is left out
    assert [p["format"] for p in ext.cmd_list_plugins(CS(), format="VST3")["plugins"]] == ["VST3"]
    assert [p["name"] for p in ext.cmd_list_plugins(CS(), search="serum")["plugins"]] == ["Serum 2"]
    with pytest.raises(ext.ToolError, match="format is one of"):
        ext.cmd_list_plugins(CS(), format="AAX")
