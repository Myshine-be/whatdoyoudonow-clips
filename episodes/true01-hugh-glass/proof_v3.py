"""Proof of the new look for True Story #1 (Mo, 24/12/2026): new faces, hands, motion, litter, landscape."""
import json, os
def G(at, face, act, **k): return dict(kind="trapper_z", id="glass", at=at, face=face, act=act, **k)
def M(id, at, face, act, z=None, **k): return dict(kind="frontiersman_z", id=id, at=at, face=face, act=act, **({"z": z} if z else {}), **k)
FULL = dict(shirt="#5f4e3c", legs="#33291f", hair="#3a2a1c", beard="#4a3524", beardStyle="full", hat="fur", fur="#4a3a2c", eyes="#4a3a2a", width=1.05)
GREY = dict(shirt="#6a5f52", legs="#3a332c", hair="#6a625a", beard="#7a7268", beardStyle="full", hat="brim", felt="#3c3630", age=.7)
def S(time, cast, cam, props=(), set="wilderness", **k): return dict(set=set, time=time, look=True, cast=cast, cam=cam, props=list(props), **k)
P = lambda type, at, **k: dict(type=type, at=at, **k)
beats = [
 dict(text="A grizzly bear rises up in front of you. Taller than a *man*.",
  s3d=S("day", [G([0, 0, 0], 180, "aim", holds="rifle", pitch=.16), dict(kind="grizzly", id="bear", at=[.35, 0, -3.6], face=0, act="rear")],
        {"from": [1.5, 1.75, 2.5], "to": [1.15, 1.7, 1.9], "look": [.15, 1.75, -2.6], "on": "bear", "fov": 52}, [P("pine", [-3.4, 0, -8], s=1.2), P("pine", [3.6, 0, -9.5], s=1.4), P("pine", [-1.9, 0, -5.4], s=.6), P("pine", [2.6, 0, -5.2], s=.55)])),
 dict(text="It's August, eighteen twenty-three. You are Hugh Glass. A fur trapper on the American *frontier*.",
  s3d=S("day", [G([0, 0, 0], 18, "carry_rifle", holds="rifle")], {"from": [1.0, 2.1, 2.5], "to": [.62, 2.05, 1.75], "look": [.03, 1.9, 0], "fov": 40}, [P("pine", [-2.6, 0, -5.5], s=1.3), P("pine", [2.4, 0, -8], s=1.1)])),
 dict(text="A grizzly nearly killed you. And for days, the men carry you on a stretcher made of *branches*.",
  s3d=S("day", [G([0, 1.13, -2.38], 0, "carried", to=[0, 1.13, 1.62]), M("r2", [0, 0, -4.45], 0, "bearer_back", FULL, to=[0, 0, -.45]), M("r1", [0, 0, -.75], 0, "bearer_front", to=[0, 0, 3.25]), M("henry", [-1.7, 0, -3.4], 0, "carry_rifle", GREY, holds="rifle", to=[-1.7, 0, .6])],
        {"from": [3.3, 2.15, 1.9], "to": [3.0, 1.95, 5.7], "look": [-.15, 1.3, -1.9], "lookTo": [-.15, 1.3, 2.1], "fov": 54}, [P("litter", [0, 1.06, -2.6], to=[0, 1.06, 1.4]), P("pine", [-7, 0, -4.5], s=1.4), P("pine", [-7.5, 0, 2.5], s=1.2)])),
 dict(text="Then they leave you behind. So you drag yourself through the grass. One arm. Then the *other*.",
  s3d=S("sunset", [G([0, 0, -.8], 0, "crawl", to=[0, 0, .3])], {"from": [1.35, .8, 3.0], "to": [1.3, .75, 3.35], "look": [0, .42, .35], "lookTo": [-.05, .42, .75], "fov": 48}, [P("pine", [-3.5, 0, -7], s=1.3), P("pine", [3, 0, -10], s=1.5), P("rock", [-2.2, 0, -1.8], s=.8)])),
]
ep = {"episode": 1, "title": "Hugh Glass", "days": "1823", "series": {"name": "TRUE STORY", "label": "HUGH GLASS · 1823", "file": "True_Story_01_PROOF", "end": "A NEW TRUE STORY IS COMING", "end2": "SUBSCRIBE SO YOU DON'T MISS IT", "badge": "TRUE STORY"},
      "parts": [{"tt_hook": "A GRIZZLY ATTACK.", "tt2": {"hook": "A GRIZZLY ATTACK.", "tag": "BASED ON A TRUE STORY", "beats": [0, 1, 2, 3]}, "beats": beats}]}
json.dump(ep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "proof_v3.json"), "w"), ensure_ascii=False, indent=1)
