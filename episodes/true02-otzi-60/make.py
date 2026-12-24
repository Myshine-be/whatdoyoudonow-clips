"""TEST (Mo, 24/12/2026): the whole Ötzi story in ~60 s, one video, no parts. Uses the finished shots of the 4 parts (no new renders).
CUTS = per beat: (part, shot, first second, share of the beat, zoom from, zoom to, focus x, focus y)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); src = json.load(open(os.path.join(H, "../true02-otzi/episode.json")))
B = [
 ("An arrow hits you in the *back*. Fifty-three hundred years later, nobody knows who *shot* it.", [(1, 0, 0, .55, 1, 1, .5, .5), (3, 6, 1, .45, 1, 1.18, .5, .6)]),
 ("You're Ötzi. Forty-five years old. High up in the *Alps*.", [(2, 17, .3, .5, 1, 1.1, .4, .6), (2, 1, .5, .5, 1, 1.2, .5, .25)]),
 ("There's a deep cut in your right *hand*. Maybe from a *fight*.", [(1, 15, .3, 1, 1, 1.3, .55, .55)]),
 ("You have fourteen arrows. Only two are *ready*. And your bow isn't *finished*.", [(2, 7, .6, .55, 1, 1.25, .4, .5), (2, 8, .5, .45, 1, 1.25, .4, .4)]),
 ("You sit down, and you *eat*. You don't know it's your last *meal*.", [(2, 20, .5, .5, 1, 1.25, .6, .3), (2, 22, .8, .5, 1, 1.3, .6, .1)]),
 ("Then, the *arrow*. It cuts an *artery*. You have minutes to *live*.", [(3, 3, 2.3, .28, 1, 1, .5, .5), (3, 4, 0, .3, 1, 1, .5, .5), (3, 5, .5, .42, 1, 1.2, .3, .55)]),
 ("Your copper axe is worth a *lot*. But they leave it *behind*.", [(3, 8, .3, .6, 1, 1.35, .6, .6), (3, 7, .6, .4, 1, 1.2, .5, .45)]),
 ("Snow covers you. Then *ice*. The pyramids. Rome. Columbus. And you're still lying up *there*.", [(3, 11, .2, .3, 1, 1.1, .5, .6), (3, 13, .4, .35, 1, 1.2, .5, .5), (3, 14, .5, .35, 1, 1.12, .6, .5)]),
 ("In nineteen ninety-one, two hikers find you. They think you're a lost *climber*.", [(3, 16, .3, .4, 1, 1.15, .5, .6), (3, 18, .3, .6, 1, 1.25, .5, .7)]),
 ("It takes ten more years, before somebody looks at the X-ray *again*. And sees the *arrowhead*.", [(4, 8, .3, .5, 1, 1.2, .7, .4), (4, 10, .3, .5, 1, 1, .5, .5)]),
 ("So it was *murder*. And they left the axe. So maybe it was never about *stealing*.", [(4, 12, .3, .45, 1, 1.35, .6, .5), (3, 9, .4, .55, 1, 1.2, .6, .6)]),
 ("Who do *you* think did it?", [(4, 20, 0, 1, 1, 1.2, .5, .3)]),
]
beats = [dict(text=t, s3d=src["parts"][c[0][0] - 1]["beats"][c[0][1]]["s3d"]) for t, c in B]
sfx = {"1": {"0": {"sfx": [["arrow", .75], ["boom", .78], ["bodyfall", 1.42]], "nosteps": True}, "1": {"sfx": [["whoosh", 1.79]]}, "2": {"sfx": [["heartbeat", .8], ["heartbeat", 2.0]]}, "3": {"sfx": [["whoosh", 2.34]]}, "4": {"sfx": [["boom", 1.96], ["heartbeat", 2.76]]},
 "5": {"sfx": [["arrow", 1.19], ["boom", 1.22], ["bodyfall", 1.91], ["heartbeat", 2.8], ["heartbeat", 3.9]], "nosteps": True}, "6": {"sfx": [["whoosh", .2]], "nosteps": True}, "7": {"sfx": [["whoosh", 1.85]]}, "8": {"sfx": [["boom", 1.91]]}, "9": {"sfx": [["whoosh", 2.38], ["boom", 2.78]]}, "10": {"sfx": [["boom", .7]]}, "11": {"sfx": [["heartbeat", .5], ["heartbeat", 1.6]]}}}
ep = dict(episode=2, title="Who killed Ötzi?", series=dict(name="TRUE STORY", label="ÖTZI · 3300 BC", file="True_Story_02_Otzi_60"), parts=[dict(tt_hook="SHOT FROM BEHIND.", tt2=dict(hook="", tag="BASED ON A TRUE STORY", beats=[]), end_card="WHAT DO\\NYOU THINK?", beats=beats)])
json.dump(ep, open(os.path.join(H, "episode.json"), "w"), ensure_ascii=False, indent=1); json.dump(sfx, open(os.path.join(H, "sfx.json"), "w"), indent=1); json.dump([c for _, c in B], open(os.path.join(H, "cuts.json"), "w")); print(sum(len(t.split()) for t, _ in B), "words")
