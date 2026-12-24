"""TRUE STORY #2 — Ötzi. New look (approved by Mo 24/12/2026). Facts: research.md (tags D/H respected: H = "maybe", "scientists think").
Story state: right hand is cut from part 1 beat 16 on; the bow is never strung; the killer is never shown clearly."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
def O(at, face, act, **k): return dict(kind="iceman_z", id="otzi", at=at, face=face, act=act, **k)
def H1(at, face, act, **k): return dict(kind="hiker_z", id="erika", at=at, face=face, act=act, z=dict(hair="#7a5a3a", hairStyle="long", width=.94), **k)
def H2(at, face, act, **k): return dict(kind="hiker_z", id="helmut", at=at, face=face, act=act, z=dict(shirt="#2a5f8a", pack="#7a3a2a", hair="#8a8278", age=.75, width=1.04), **k)
SHADOW = dict(hide=["#5a4a38", "#2e2218"], fur="#1c1410", beardStyle="stubble")
def K(at, face, act="idle", **k): return dict(kind="iceman_z", id="shadow", at=at, face=face, act=act, z=SHADOW, **k)
P = lambda type, at, **k: dict(type=type, at=at, **k)
def C(a, look, to=None, lookTo=None, fov=42, on=None): return {k: v for k, v in dict([("from", a), ("look", look), ("to", to), ("lookTo", lookTo), ("fov", fov), ("on", on)]).items() if v is not None}
def S(set, time, cast, cam, props=(), look=None, **k): return dict(set=set, time=time, look=look or {"dof": .4}, cast=cast, cam=cam, props=list(props), **k)
SUN = [-34, 50, 46]; D = dict(sun=SUN); E = dict(sun=[-60, 26, 60])
A = lambda time, cast, cam, props=(), **k: S("alps", time, cast, cam, props, **{**(E if time == "sunset" else D if time == "day" else {}), **k})
W = lambda time, cast, cam, props=(), **k: S("wilderness", time, cast, cam, props, **{**(E if time == "sunset" else D), **k})
def Gal(cast, cam, props=(), **k): return S("gallery", "night", cast, cam, props, look={"dof": .5, "particles": "none"}, **k)
AXE = P("copper_axe", [-.16, 1.055, -.27], rot=[0, 30, 0], flat=True)
SEAT = P("rock", [0, -.16, -.12], s=.62, solid=False)
BODY = dict(kind="iceman_z", id="otzi", at=[6.2, -.05, -3.4], face=70, act="lie_face", z=dict(hat="none", hairStyle="bald", skin="#5a3a26", beardStyle="none", noQuiver=True))
ICE = P("ice", [6.25, -.08, -3.45], w=3.1, d=1.9, h=.42, rot=[0, -20, 0], solid=False)
AXESNOW = P("copper_axe", [-.16, .08, -.27], rot=[0, 30, 0], flat=True)
PINES = [P("pine", [-3.6, 0, -6], s=1.3), P("pine", [3.5, 0, -8], s=1.5), P("pine", [-4.2, 0, 2], s=1.2)]
def close(face=8, act="idle", time="day", cam=None, **k): return A(time, [O([0, 0, 0], face, act, **k)], cam or C([.55, 2.0, 2.0], [0, 1.78, 0], to=[.45, 2.0, 1.75], fov=34, on="otzi"))
FALL = lambda **k: A("day", [O([0, 0, 0], 20, "fall", mood="pain")], C([3.9, 1.3, 1.3], [0, .8, -.5], to=[3.5, 1.1, 1.0], fov=50, on="otzi"), **k)
FLY = A("day", [O([0, 0, .4], 0, "idle")], C([-2.1, 2.1, -3.9], [0, 1.55, -.6], to=[-1.7, 2.05, -3.4], fov=46, on="otzi"), [P("arrow", [.75, 2.15, -9.5], to=[.15, 1.74, -.05], solid=False, scale=1.6)])

parts = []
def part(hook, beats, tt2): parts.append(dict(tt_hook=hook, tt2=tt2, beats=[dict(text=t, s3d=s, **(x[0] if x else {})) for t, s, *x in beats]))
TAG = "BASED ON A TRUE STORY"

part("SHOT FROM BEHIND.", [
 ("An arrow hits you in the *back*. And you never see who *shot* it.", FLY),
 ("It's about fifty-three hundred years *ago*. You're high up in the Alps. And you have only minutes to *live*.", FALL()),
 ("This is a true story. The world calls you *Ötzi*. And your death is still a *mystery*.", A("sunset", [O([0, 0, -2], 180, "idle")], C([1.6, 2.2, 5.6], [0, 2.4, -6], to=[1.5, 2.9, 4.4], fov=50, on="otzi"))),
 ("So let's go *back*. To the days before the *arrow*.", W("sunset", [O([0, 0, 0], 180, "walk", to=[0, 0, -4.2])], C([1.3, 1.9, 3.6], [0, 1.4, -1.5], to=[1.3, 2.0, .6], lookTo=[0, 1.45, -5.5], fov=44, on="otzi"), PINES)),
 ("You're about forty-five years *old*. And your body has been through a *lot*.", W("day", [O([0, 0, -1], 0, "walk", to=[0, 0, 4.4])], C([.9, 2.0, 2.0], [0, 1.72, -1], to=[.8, 2.0, 7.2], lookTo=[0, 1.72, 4.4], fov=36, on="otzi"), PINES)),
 ("Your joints are worn down. Your arteries are getting *hard*. You don't know it. But you're *sick*.", W("day", [O([0, 0, 0], -10, "look_down", mood="pain")], C([-1.1, 1.95, 2.5], [0, 1.6, 0], to=[-.8, 1.95, 2.2], fov=38, on="otzi"), PINES)),
 ("On your skin, there are sixty-one *tattoos*. Short lines and crosses. Many of them, right where it *hurts*.", W("day", [O([0, 0, 0], 40, "sit")], C([2.0, 1.5, 2.6], [0, .95, 0], to=[1.7, 1.4, 2.3], fov=40, on="otzi"), PINES)),
 ("Maybe they were some kind of *treatment*. Nobody knows for *sure*.", W("day", [O([0, 0, 0], 20, "idle")], C([.75, 1.95, 1.9], [0, 1.75, 0], to=[.6, 1.95, 1.7], fov=34, on="otzi"), PINES)),
 ("You wear a coat of goat and sheep *hide*. Light strips, dark strips. When it rips, you sew it up with *grass*.", W("day", [O([0, 0, 0], -6, "idle")], C([1.5, 1.9, 3.6], [0, 1.35, 0], to=[-1.0, 1.8, 3.3], fov=38, on="otzi"), PINES)),
 ("On your head, a cap made of *bearskin*.", W("day", [O([0, 0, 0], 0, "look", turn=.35)], C([.2, 2.1, 1.7], [0, 1.95, 0], to=[.15, 2.1, 1.45], fov=34, on="otzi"), PINES)),
 ("And you carry something *valuable*. An axe, with a blade of almost pure *copper*.", W("day", [O([0, 0, 0], 12, "idle", holds="copper_axe")], C([-1.0, 1.85, 2.9], [-.1, 1.5, .1], to=[-.8, 1.8, 2.45], fov=38, on="otzi"), PINES)),
 ("The metal came from Tuscany. Far to the *south*.", Gal([], C([.55, 2.1, 1.25], [.03, 1.06, .02], to=[.4, 1.95, 1.05], fov=36, on=[0, 1.06, 0]), [AXE])),
 ("So you're somebody. A man with skills. And maybe, a man with *enemies*.", W("sunset", [O([0, 0, 0], 14, "look", turn=-.5, mood="fear", holds="copper_axe")], C([.8, 2.0, 2.6], [0, 1.65, 0], to=[.65, 2.0, 2.2], fov=36, on="otzi"), PINES)),
 ("Because a day or two before you die, something *happens*.", W("moonlit", [O([0, 0, 0], 30, "sit")], C([3.0, 1.7, 4.4], [.5, .95, .4], to=[2.7, 1.6, 4.0], fov=44, on="otzi"), PINES + [P("campfire", [1.3, 0, 1.5], solid=False)], sun=None)),
 ("Scientists think you were down in the *valley*.", W("day", [O([7.6, 0, 1], 180, "walk", to=[7.6, 0, -4])], C([1.4, 3.0, 8.5], [9, 1.2, -4], to=[1.4, 3.3, 7.7], fov=48, on="otzi"))),
 ("How it happened, nobody *knows*. But the wound is *real*.", W("day", [O([0, 0, 0], -16, "look_down", mood="pain", show="r")], C([-.9, 2.0, 2.4], [0, 1.6, 0], to=[-.7, 1.95, 2.15], fov=38, on="otzi"), PINES)),
 ("A deep cut in your right *hand*. Between the thumb and the finger. Almost to the *bone*.", W("day", [O([0, 0, 0], 30, "crouch", mood="pain")], C([-.4, 1.4, 2.8], [0, .8, 0], to=[-.3, 1.3, 2.4], fov=40, on="otzi"), PINES)),
 ("One detective who studied your case says it looks like a *defense* wound. The kind you get, when somebody *attacks* you.", W("sunset", [O([0, 0, 0], 10, "idle", mood="fear"), K([-4.9, 0, -9.5], 20)], C([.95, 2.0, 2.9], [-.35, 1.6, -1], to=[.8, 2.0, 2.5], fov=40, on="otzi"), PINES[1:2])),
 ("And it's your working hand. The one you need for *everything*.", W("sunset", [O([0, 0, 0], 0, "look_down", mood="sad", show="r")], C([-.5, 1.7, 2.5], [0, 1.62, 0], to=[-.4, 1.7, 2.2], fov=38, on="otzi"), PINES)),
 ("Next to your body, they found *moss*. Maybe you pressed it on the *wound*.", W("sunset", [O([0, 0, 0], -30, "crouch", mood="pain")], C([-1.6, 1.3, 2.6], [0, .75, 0], to=[-1.4, 1.2, 2.3], fov=42, on="otzi"), PINES + [P("rock", [1.5, 0, -.8], s=.8)])),
 ("And then, with that hand, you start to *climb*.", W("sunset", [O([0, 0, 1], 180, "walk", to=[0, 0, -3.2])], C([1.2, 1.2, 4.4], [0, 1.45, 0], to=[1.2, 1.4, 1.6], lookTo=[0, 1.6, -5], fov=46, on="otzi"), PINES)),
 ("Up. Toward the *ice*.", A("sunset", [O([.9, 0, 3], 180, "walk", to=[.7, 0, .4])], C([1.8, 1.5, 7.6], [0, 2.4, -6], to=[1.7, 1.7, 6.4], fov=52, on="otzi"))),
 ("So what are you running *from*?", A("sunset", [O([0, 0, 0], 20, "look", turn=-.45, mood="fear")], C([.6, 2.0, 2.0], [0, 1.8, 0], to=[.45, 2.0, 1.65], fov=34, on="otzi"))),
], dict(hook="SHOT FROM BEHIND.", tag=TAG, beats=[{"from": 0, "text": "Someone shoots you in the *back*. And you never see their *face*."}, {"from": 2, "text": "This really happened. Fifty-three hundred years ago, in the *Alps*. The world calls you *Ötzi*."}, 10, 13, 15, 16, 20, 21, 22]))

part("14 ARROWS. 2 READY.", [
 ("You have fourteen *arrows*. And only two of them are *ready*.", A("day", [O([0, 0, 1.5], 180, "walk", to=[0, 0, -1.2])], C([.95, 2.2, 4.2], [.02, 1.68, 1.4], to=[.85, 2.2, 1.5], lookTo=[.02, 1.68, -1.3], fov=38, on="otzi"))),
 ("It's fifty-three hundred years ago. You're climbing into the Alps with a cut-open *hand*. And maybe, with somebody *behind* you.", A("day", [O([0, 0, 2], 0, "walk", to=[0, 0, 7.5]), K([-3.5, 0, -14], 0)], C([.85, 2.0, 5.2], [-.1, 1.65, 2], to=[.8, 2.0, 10.6], lookTo=[-.1, 1.65, 7.4], fov=38, on="otzi")), dict(yt=False)),
 ("Scientists followed your last journey. They used the *pollen* and the moss, that were still in your *body*.", W("day", [O([0, 0, 0], 180, "walk", to=[0, 0, -6])], C([1.3, 1.7, 3.6], [0, 1.4, -1.5], to=[1.3, 1.8, -2.2], lookTo=[0, 1.45, -7.4], fov=44, on="otzi"), PINES)),
 ("They think you were high up, near the *tree* line. Then down in a *valley*. And then, all the way up *again*.", W("day", [O([7.4, 0, 2], 180, "walk", to=[7.4, 0, -5.5])], C([1.2, 3.4, 9.5], [9.5, 1.6, -5], to=[1.2, 4.2, 8.6], fov=50, on="otzi"))),
 ("All of that in about a day and a *half*.", W("sunset", [O([0, 0, 0], 0, "walk", to=[0, 0, 3.4])], C([.85, 1.0, 3.5], [0, 1.5, 0], to=[.8, 1.0, 6.6], lookTo=[0, 1.5, 3.4], fov=42, on="otzi"), PINES)),
 ("It's probably early *summer*. But up here, there's still *snow*.", A("day", [O([1.4, 0, 4], 180, "walk", to=[1.0, 0, 0])], C([2.8, 2.8, 9.4], [0, 2.4, -6], to=[2.6, 3.4, 8.2], fov=52, on="otzi"))),
 ("On your back, there's a quiver made of deer *hide*.", A("day", [O([0, 0, 0], 196, "idle")], C([.9, 2.1, 2.0], [0, 1.7, 0], to=[.7, 2.1, 1.7], fov=36, on="otzi"))),
 ("Inside, twelve arrows with no point, and no *feathers*. Just *sticks*.", Gal([], C([.75, 1.8, 1.2], [0, 1.06, 0], to=[.55, 1.7, .95], fov=38, on=[0, 1.06, 0]), [P("arrow", [-.02 + (i % 2) * .05, 1.05, -.24 + i * .062], rot=[0, 90 + (i % 3 - 1) * 3, 0]) for i in range(2)] + [P("pole", [0, 1.05, -.1 + i * .05], rot=[0, 0, 90], l=.85, r0=.0055, r1=.005, color="#c9a878") for i in range(8)])),
 ("And your *bow*? It's taller than *you* are. And it isn't finished *either*.", A("day", [O([0, 0, 0], 8, "idle", holds="bow")], C([-1.9, 1.9, 4.2], [-.1, 1.35, 0], to=[-1.5, 1.9, 3.8], fov=42, on="otzi"))),
 ("There's a bowstring in your quiver. But this bow has never been *strung*.", A("day", [O([0, 0, 0], -10, "look_down", holds="bow")], C([-1.0, 2.05, 2.3], [-.1, 1.65, 0], to=[-.8, 2.05, 2.0], fov=36, on="otzi"))),
 ("So if somebody comes for you now, you can't shoot *back*.", A("day", [O([0, 0, 0], 12, "look", turn=.5, mood="fear"), K([6.1, 0, -15], -14)], C([-.7, 2.0, 2.9], [.35, 1.65, -1], to=[-.55, 2.0, 2.5], fov=40, on="otzi"))),
 ("You have a small dagger made of *flint*. And your copper *axe*.", A("day", [O([0, 0, 0], 14, "idle", holds="copper_axe")], C([.9, 1.85, 2.9], [-.05, 1.5, .1], to=[.75, 1.8, 2.45], fov=38, on="otzi"))),
 ("Your flint tools are almost used *up*. Sharpened again and again, until there was hardly anything *left*.", A("day", [O([0, 0, 0], 28, "crouch")], C([1.7, 1.4, 2.8], [0, .75, 0], to=[1.5, 1.3, 2.5], fov=42, on="otzi"), [P("rock", [-1.4, 0, -1], s=.9)])),
 ("You carry a little box made of birch *bark*. Inside, there's charcoal, wrapped in maple *leaves*.", Gal([], C([.42, 1.5, 1.05], [0, 1.13, 0], to=[-.3, 1.45, .95], fov=32, on=[0, 1.13, 0]), [P("birch_box", [0, 1.03, 0])])),
 ("Maybe that's how you carry your *fire*.", W("moonlit", [O([0, 0, 0], 40, "sit")], C([3.1, 1.6, 4.0], [.6, .95, .4], to=[2.8, 1.5, 3.6], fov=42, on="otzi"), PINES + [P("campfire", [1.35, 0, 1.4], solid=False)], sun=None)),
 ("The trees get smaller. And then, they *stop*.", W("sunset", [O([0, 0, 2], 180, "walk", to=[0, 0, -1.4])], C([1.5, 2.6, 6.2], [0, 1.9, -3], to=[1.5, 3.0, 3.4], lookTo=[0, 1.9, -6.4], fov=48, on="otzi"), [P("pine", [-2.1, 0, -3.5], s=.8), P("pine", [2.2, 0, -6], s=.72), P("pine", [-3.2, 0, -8], s=.95)])),
 ("There's only rock now. And ice. And *wind*.", A("day", [O([0, 0, 1.6], 0, "walk", to=[0, 0, 4.6], mood="pain")], C([1.0, 1.1, 5.2], [0, 1.6, 1.6], to=[1.0, 1.1, 8.0], lookTo=[0, 1.6, 4.6], fov=44, on="otzi"), look={"dof": .4, "particles": "snow"})),
 ("At about ten thousand five hundred feet, you reach the *pass*.", A("day", [O([0, 0, 1], 180, "walk", to=[0, 0, -3.4])], C([1.9, 3.4, 9.4], [0, 2.6, -8], to=[1.7, 4.6, 8.4], fov=54, on="otzi"))),
 ("And here comes the part nobody *expected*.", close(face=6, act="look", turn=.2)),
 ("You sit *down*. And you *eat*.", A("day", [O([0, 0, 0], 24, "sit", seat=False)], C([2.2, 1.6, 3.4], [0, .95, 0], to=[1.9, 1.5, 3.0], fov=42, on="otzi"), [SEAT, P("birch_box", [.75, .02, .35]), P("copper_axe", [-.85, .05, .5], rot=[0, 40, 0], flat=True)])),
 ("Mountain goat. Red deer. And an ancient kind of *wheat*. It's a big, heavy *meal*.", A("day", [O([0, 0, 0], 10, "sit", seat=False)], C([-1.1, 1.5, 2.4], [0, 1.15, 0], to=[-.9, 1.45, 2.1], fov=38, on="otzi"), [SEAT])),
 ("Would you do that, if you knew that somebody was *following* you?", A("day", [O([0, 0, 0], 190, "sit", seat=False)], C([1.2, 2.3, 4.2], [0, 1.2, -2], to=[1.1, 2.2, 3.7], fov=46, on="otzi"), [SEAT])),
 ("Because out there, between the *rocks*, you're not *alone*.", A("day", [O([0, 0, 0], 0, "sit", seat=False), K([-1.7, 0, -11], 8)], C([.9, 1.75, 3.0], [-.35, 1.25, -2], to=[.75, 1.7, 2.5], fov=40, on="otzi"), [SEAT, P("rock", [-2.9, 0, -10.6], s=1.7)])),
], dict(hook="14 ARROWS. 2 READY.", tag=TAG, beats=[{"from": 0, "text": "Somebody is coming for *you*. You have fourteen arrows. And only two are *ready*."}, {"from": 1, "text": "Fifty-three hundred years ago, in the Alps. This is the true story of *Ötzi*."}, 8, 10, 17, 19, 20, 21, 22]))

part("YOUR LAST MEAL.", [
 ("You just ate your last *meal*. You just don't *know* it yet.", A("day", [O([0, 0, 0], 12, "sit", seat=False)], C([.9, 1.6, 2.4], [0, 1.2, 0], to=[.7, 1.55, 2.0], fov=38, on="otzi"), [SEAT])),
 ("Fifty-three hundred years ago. A pass in the high Alps. You are *Ötzi*. And somebody is right *behind* you.", A("day", [O([0, 0, 0], 0, "idle"), K([1.2, 0, -13], -4)], C([-.8, 2.05, 3.2], [.35, 1.6, -2], to=[-.65, 2.0, 2.7], fov=40, on="otzi"), [P("rock", [.1, 0, -12.6], s=1.5)]), dict(yt=False)),
 ("Maybe you never even hear the *bow*.", A("day", [O([0, 0, 0], 186, "idle")], C([.7, 2.05, 2.5], [0, 1.65, 0], to=[.55, 2.05, 2.0], fov=36, on="otzi"))),
 ("The arrow hits your left *shoulder*. From *behind*.", FLY),
 ("You *fall*.", FALL()),
 ("The flint point has cut an *artery*. You have minutes. Not *hours*.", A("day", [O([0, 0, 0], 60, "lie", mood="pain")], C([-1.5, 1.35, 1.0], [-.98, .3, -.56], to=[-1.35, 1.15, .75], fov=44, on="otzi"))),
 ("There's also an injury to your *head*. Maybe from the fall. Maybe somebody *hit* you. Scientists still aren't *sure*.", A("day", [O([0, 0, 0], 70, "lie_face", mood="dead")], C([2.6, 2.0, 2.2], [.45, .2, .1], to=[2.3, 1.85, 1.9], fov=46, on="otzi"))),
 ("And then, whoever did this does something *strange*.", A("day", [K([0, 0, -8], 180, "walk", to=[0, 0, -12])], C([1.0, 1.2, 1.8], [0, 1.3, -8], to=[1.0, 1.25, 1.3], fov=40, on="shadow"), look={"dof": .7})),
 ("Your axe is lying right *there*. It's worth a *lot*. And they *leave* it.", A("day", [], C([.55, 1.1, 1.25], [.03, .06, .02], to=[.4, .95, 1.05], fov=40, on=[.1, .06, .1]), [AXESNOW], snow=True)),
 ("So maybe this wasn't about *stealing*. Maybe it was about *you*.", A("day", [O([0, 0, 0], 60, "lie_face", mood="dead")], C([.4, 5.2, 2.2], [0, 0, 0], to=[.3, 6.6, 2.6], fov=44, on="otzi"), [P("copper_axe", [1.5, .07, -.6], rot=[0, 35, 0], flat=True)], snow=True)),
 ("Nobody *knows*. Not then. Not *today*.", A("sunset", [], C([1.6, 1.6, 6.4], [0, 2.4, -6], to=[1.6, 2.2, 5.6], fov=52, on=[0, 1, -8]), [P("rock", [-1.6, 0, 1], s=.9)])),
 ("Then the snow begins to *fall*.", A("moonlit", [O([0, 0, 0], 60, "lie_face", mood="dead")], C([2.4, 1.5, 3.6], [0, .4, -.6], to=[2.2, 1.9, 3.9], fov=48, on="otzi"), snow=True)),
 ("It covers your tracks. Your axe. And *you*.", A("moonlit", [], C([.5, 1.1, 1.25], [.03, .08, 0], to=[.6, 1.7, 1.7], fov=44, on=[.1, .08, .1]), [AXESNOW], snow=True)),
 ("The snow turns into *ice*. And the ice doesn't let you *go*.", A("moonlit", [BODY], C([5.3, 2.5, -.9], [6.65, .1, -3.25], to=[5.6, 2.1, -1.3], fov=46, on=[6.6, .2, -3.3]), [ICE], snow=True)),
 ("The pyramids. Rome. Columbus. All of it happens, while you're still lying up *there*.", A("sunset", [], C([2.2, 3.4, 8.8], [0, 3.2, -10], to=[2.0, 5.2, 9.8], fov=54, on=[0, 2, -10]), snow=True)),
 ("For more than five thousand years, nobody *finds* you.", A("day", [], C([2.2, 1.9, 5.5], [4.6, 2.6, -14], to=[1.6, 3.2, 7.5], fov=52, on=[4, 0, -6]), snow=True)),
 ("And then, it's September, nineteen ninety-*one*.", A("day", [H1([-.55, 0, 7.6], 180, "walk", to=[-.55, 0, 3.6]), H2([.7, 0, 8.6], 180, "walk", to=[.7, 0, 4.6])], C([1.5, 2.6, 13.6], [.1, 1.9, 4], to=[1.5, 2.7, 10.4], lookTo=[.1, 1.9, .6], fov=48, on="erika"))),
 ("Two hikers from Germany are crossing the pass. Erika and Helmut *Simon*.", A("day", [H1([-.55, 0, 0], 0, "walk", to=[-.55, 0, 5.4]), H2([.6, 0, -.7], 0, "walk", to=[.6, 0, 4.7])], C([.6, 1.95, 4.3], [0, 1.55, 0], to=[.6, 1.95, 9.6], lookTo=[0, 1.55, 5.3], fov=42, on="erika"))),
 ("And they see something *brown*. Sticking out of the *ice*.", A("day", [BODY, H1([4.6, 0, -1.9], 125, "look_down"), H2([5.7, 0, -1.2], 160, "point")], C([8.6, 2.5, -7.0], [5.6, .8, -2.6], to=[8.3, 2.3, -6.5], fov=50, on="erika"), [ICE])),
 ("They think it's a *climber*. Somebody who had an *accident*.", A("day", [H1([4.6, 0, -1.9], 150, "look_down", mood="sad"), H2([5.6, 0, -1.4], 170, "idle", mood="fear")], C([5.6, 1.7, -4.9], [5.05, 1.62, -1.7], to=[5.5, 1.7, -4.5], fov=42, on="erika"))),
 ("They're wrong. By about five thousand *years*.", A("day", [BODY], C([5.4, 2.4, -1.0], [6.75, .1, -3.2], to=[5.8, 1.7, -1.6], fov=42, on=[6.7, .2, -3.2]), [ICE])),
], dict(hook="YOUR LAST MEAL.", tag=TAG, beats=[{"from": 3, "text": "An arrow hits you in the *back*. And for five thousand years, nobody *finds* you."}, {"from": 2, "text": "This is a true story. Fifty-three hundred years ago, in the *Alps*. You are *Ötzi*."}, 4, 8, 9, 16, 18, 19, 20]))

XR = lambda mark, cam: Gal([], cam, [P("xray", [0, 1.75, -2.6], mark=mark)], nocase=True)
part("IT WAS MURDER.", [
 ("For ten years, nobody knows that you were *murdered*.", Gal([], C([.5, 1.8, 1.0], [0, 1.75, -2.6], to=[.35, 1.78, .3], fov=40, on=[0, 1.75, -2.6]), [P("xray", [0, 1.75, -2.6])], nocase=True)),
 ("You died in the Alps, fifty-three hundred years *ago*. In nineteen ninety-one, two hikers found you in the *ice*. And this is a true *story*.", A("day", [BODY, H1([4.6, 0, -1.9], 125, "look_down"), H2([5.7, 0, -1.2], 160, "idle")], C([8.9, 2.9, -7.2], [5.6, .8, -2.6], to=[8.4, 2.6, -6.6], fov=50, on="erika"), [ICE]), dict(yt=False)),
 ("At first, everybody thinks you're a lost mountain *climber*.", A("day", [H2([0, 0, 0], 6, "look_down", mood="sad"), H1([-1.0, 0, -.7], 24, "idle", mood="fear")], C([.7, 1.9, 3.3], [-.4, 1.62, 0], to=[.5, 1.9, 2.9], fov=42, on="helmut"))),
 ("And then, somebody looks at your *axe*.", Gal([], C([-.3, 2.15, 1.3], [.13, 1.06, .04], to=[-.05, 2.0, 1.15], fov=38, on=[0, 1.06, 0]), [AXE])),
 ("That's *copper*. Nobody has carried an axe like this for thousands of *years*.", Gal([], C([.6, 1.6, .95], [.26, 1.06, .25], to=[.5, 1.5, .8], fov=38, on=[.24, 1.06, .25]), [AXE])),
 ("A journalist gives you a name. After the Ötztal *Alps*. *Ötzi*.", A("sunset", [], C([1.6, 2.2, 7.4], [0, 3, -8], to=[1.6, 3.4, 6.6], fov=54, on=[0, 2, -10]))),
 ("Scientists study *everything*. Your clothes. Your bones. Even your last *meal*.", Gal([O([1.9, 0, -1.9], -24, "idle")], C([.2, 1.95, 2.9], [1.5, 1.4, -1.9], to=[.5, 1.95, 2.3], fov=42, on="otzi"), [P("fill", [.6, 2.8, .6], color="#fff0d8", power=20, range=8)], nocase=True)),
 ("But how did you *die*? Was it the cold? A *fall*?", A("moonlit", [O([0, 0, 0], 60, "lie_face", mood="dead")], C([2.4, 2.0, 3.4], [0, .3, -.3], to=[2.1, 1.7, 3.0], fov=46, on="otzi"), snow=True)),
 ("In two thousand *one*, they take another look at an *X-ray*.", XR(False, C([-.7, 1.9, 1.6], [0, 1.75, -2.6], to=[-.4, 1.85, .7], fov=42, on=[0, 1.75, -2.6]))),
 ("And there's something in your left *shoulder*.", XR(False, C([.25, 1.85, -.2], [.12, 1.88, -2.6], to=[.18, 1.88, -.9], fov=38, on=[.12, 1.88, -2.6]))),
 ("Small. Sharp. An *arrowhead*.", XR(True, C([.14, 1.9, -1.0], [.125, 1.9, -2.6], to=[.13, 1.9, -1.45], fov=36, on=[.12, 1.9, -2.6]))),
 ("It was inside you the whole *time*.", Gal([], C([.35, 1.32, .55], [0, 1.06, 0], to=[.22, 1.25, .4], fov=34, on=[.0, 1.06, 0]), [P("arrow", [-.42, 1.055, 0], rot=[0, 90, 0])])),
 ("So this was never an *accident*. It was a *murder*.", A("day", [K([-1.2, 0, -9], 6)], C([.7, 1.5, 1.2], [-.9, 1.5, -9], to=[.5, 1.55, .3], fov=34, on="shadow"), [P("rock", [-2.4, 0, -8.6], s=1.6)], look={"dof": .55})),
 ("And in two thousand twenty-three, you surprise everybody one more *time*. They read your *DNA*.", Gal([O([0, 0, -1.6], 4, "idle")], C([.6, 2.0, 1.4], [0, 1.75, -1.6], to=[.45, 2.0, .7], fov=36, on="otzi"), [P("fill", [-1.4, 2.6, .8], color="#cfe2ff", power=20, range=8)], nocase=True)),
 ("Dark skin. Dark eyes. And probably losing your *hair*.", Gal([O([0, 0, -1.6], -6, "idle", z=dict(hat="none", hairStyle="bald"))], C([-.45, 2.0, .35], [0, 1.82, -1.6], to=[-.35, 2.0, .05], fov=34, on="otzi"), [P("fill", [1.2, 2.6, .8], color="#fff0d8", power=20, range=8)], nocase=True)),
 ("For years, people had pictured you *wrong*.", Gal([O([0, 0, -1.6], 0, "look", turn=.25, z=dict(hat="none", hairStyle="bald"))], C([1.4, 1.9, 2.0], [0, 1.4, -1.6], to=[1.1, 1.9, 1.6], fov=40, on="otzi"), [P("fill", [1.2, 2.6, 1.0], color="#fff0d8", power=20, range=8)], nocase=True)),
 ("Today, you're in a museum in Bolzano, *Italy*. In a freezing cold *chamber*.", Gal([], C([1.5, 2.3, 3.4], [0, 1.2, 0], to=[1.1, 2.1, 2.7], fov=42, on=[0, 1.2, 0]), [AXE])),
 ("With your cap. Your coat. And the axe that somebody left *behind*.", Gal([O([1.7, 0, -1.3], -20, "idle")], C([-.9, 1.9, 3.3], [.65, 1.35, -.6], to=[-.6, 1.85, 2.8], fov=44, on="otzi"), [AXE, P("fill", [.8, 2.9, 1.2], color="#fff0d8", power=20, range=8)])),
 ("We know what you *ate*. We know what you *wore*. We even know how you *died*.", close(face=-8, cam=C([-.6, 2.0, 2.1], [0, 1.78, 0], to=[-.45, 2.0, 1.75], fov=34, on="otzi"))),
 ("But after fifty-three hundred years, we still don't know *who* did it. Or *why*.", A("sunset", [K([0, 0, -7], 180, "walk", to=[0, 0, -10.5])], C([.9, 1.5, 3.2], [0, 1.6, -8], to=[.9, 1.7, 2.4], fov=44, on="shadow"), look={"dof": .5})),
 ("So what do *you* think happened up there?", A("sunset", [O([0, 0, 0], 8, "idle")], C([.5, 2.0, 2.2], [0, 1.75, 0], to=[.4, 2.0, 1.8], fov=36, on="otzi"))),
 ("This was a true *story*. Follow for the next *one*.", A("sunset", [O([0, 0, 2], 180, "walk", to=[0, 0, -3])], C([1.5, 2.2, 5.8], [0, 1.8, 0], to=[1.5, 2.6, 4.8], lookTo=[0, 2.0, -6], fov=48, on="otzi"))),
], dict(hook="IT WAS MURDER.", tag=TAG, beats=[{"from": 10, "text": "There's an arrowhead inside your *body*. And for ten years, nobody *noticed*."}, {"from": 1, "text": "You're a real man, who died fifty-three hundred years *ago*. They found you in the *ice*."}, 8, 9, 12, 19, 20, 21]))
for q in parts[:3]: q["end_card"] = "FOLLOW FOR\\NTHE NEXT EPISODE"
parts[3]["end_card"] = "FOLLOW FOR\\NTHE NEXT TRUE STORY"

ig = lambda hook, body, send, q, nxt, n: f"{hook}\n\n{body}\n\nSend this to {send} 👀\n\n{q} 👇\n\n{nxt}\n\n🎬 True Story #2 · Part {n}\n\nBased on a true story. Some scenes are dramatised.\n\n#truestory #history #otzi #animatedstory #whatwouldyoudo"
fb = lambda t, n: f"{t}\n\nFollow for {n} 👉\n\nBased on a true story. Some scenes are dramatised.\n\n#truestory #history #mystery"
nx = lambda k: f"Part {k} is coming next. Follow so you don't miss it."
ep = dict(episode=2, title="Ötzi the Iceman", days="3300 BC",
 series=dict(name="TRUE STORY", label="ÖTZI · 3300 BC", file="True_Story_02_Otzi", end="A NEW TRUE STORY IS COMING", end2="SUBSCRIBE SO YOU DON'T MISS IT", badge="TRUE STORY", title_at=3.9),
 youtube=dict(title="Shot in the Back 5,300 Years Ago. Nobody Knows Who Did It | True Story: Ötzi the Iceman",
  description="About 5,300 years ago, a man climbs into the Alps with a deep cut in his hand, an unfinished bow and a copper axe. Then an arrow hits him from behind. In 1991, two hikers find him in the ice. It takes another ten years before anybody sees the arrowhead.\n\nWhat do you think happened up there? Tell me in the comments 👇\n\nTRUE STORIES on WhatDoYouDoNow: every episode a different real story from the past, told in the second person. You are the one it happens to.\n\nA new true story is coming. Subscribe so you don't miss it.\n\nBased on a true story. Some scenes are dramatised. Facts: South Tyrol Museum of Archaeology and published research; who killed Ötzi, and why, is unknown.\n\n#truestory #history #animatedstory",
  tags=["otzi", "otzi the iceman", "iceman true story", "copper age", "ancient mystery", "alps", "unsolved mystery", "animated history", "true story", "whatdoyoudonow"], thumb=dict(part=1, beat=22, t=.6, text="WHO KILLED HIM?")),
 summary="TRUE STORY #2. Ötzi, c. 3300 BC: cut hand, climb to the Tisenjoch pass, last meal, shot from behind, copper axe left behind; found 1991 by Erika and Helmut Simon; arrowhead found on an X-ray in 2001; DNA 2023. Killer and motive unknown.",
 posts=dict(
  instagram=[ig("Someone shoots you from behind 🏹", "5,300 years ago, high in the Alps. You never see who did it. This is the true story of Ötzi.", "a friend who loves a good mystery", "Who would you run from?", nx(2), 1),
   ig("Fourteen arrows. Only two are ready 🏔️", "A cut-open hand. An unfinished bow. And you climb toward the ice.", "the friend who's never prepared", "Would you sit down and eat up there?", nx(3), 2),
   ig("Your last meal, 5,300 years ago ❄️", "An arrow from behind. A copper axe left in the snow. Then five thousand years of ice.", "someone who loves true stories", "Why would they leave the axe?", nx(4), 3),
   ig("For ten years, nobody noticed the arrowhead 🦴", "They thought Ötzi was a lost climber. Then someone looked at an X-ray again.", "a friend who solves every crime show", "Who do you think did it?", "A new true story is coming. Follow so you don't miss it.", 4)],
  facebook=[fb("5,300 years ago, someone shoots you in the back 🏹 Who would you run from?", "part 2"), fb("Fourteen arrows. Only two are ready 🏔️ Would you keep climbing?", "part 3"), fb("They shot him and left the copper axe behind ❄️ Why?", "part 4"), fb("It took ten years before anybody saw the arrowhead 🦴 Who do you think did it?", "the next true story")],
  tiktok=[dict(text="Ötzi the Iceman true story: shot from behind 🏹 Who did it? 👇 #truestory #history #otzi #mystery #storytime", title="True Story #2 – Ötzi · Part 1"), dict(text="Ötzi true story: 14 arrows, only 2 ready 🏔️ Would you keep climbing? 👇 #truestory #history #otzi #mystery #storytime", title="True Story #2 – Ötzi · Part 2"), dict(text="Ötzi's last meal, 5,300 years ago ❄️ Why did they leave the axe? 👇 #truestory #history #otzi #mystery #storytime", title="True Story #2 – Ötzi · Part 3"), dict(text="Ötzi the Iceman: the X-ray that changed everything 🦴 Who did it? 👇 #truestory #history #otzi #mystery #storytime", title="True Story #2 – Ötzi · Part 4")],
  facebook_title=[f"True Story #2 – Ötzi · Part {n}" for n in (1, 2, 3, 4)]),
 parts=parts)
json.dump(ep, open(os.path.join(HERE, "episode.json"), "w"), ensure_ascii=False, indent=1)
for i, p in enumerate(parts): print(i + 1, len(p["beats"]), "beats", sum(len(b["text"].split()) for b in p["beats"]), "words")
