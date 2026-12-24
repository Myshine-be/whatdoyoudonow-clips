# Continuity check — every shot, before rendering (Mo, 24/12/2026)
Mo: "Let op hoe ze wandelen, op het complete verhaal, op alles eigenlijk. Het complete picture moet echt perfect zijn."
`python3 engine/qc3d.py <episode.json> <out>` blocks two things by itself: people who walk the wrong way (face vs. `to`) and
people who walk through objects. Then LOOK at the sheets, shot by shot, and answer:
1. Direction: does everyone face where he goes? Feet planted, nobody floating or sunk into the ground?
2. Text = picture: is every thing the voice names really in the shot, and is it the real object (a stretcher is a litter with
   two men holding it, not a log)?
3. Hands: is everything that is carried really held? Rifle stock in the shoulder, muzzle away from the holder?
4. Story state: wounds, stolen rifle, crutch, clothes, beard, time of day and place follow from the shot before.
   (Glass has NO rifle and NO knife after he is left behind.)
5. Same person = same face, clothes and hat in every shot. Different people look different.
6. Period: nothing that did not exist in that year.
7. Frame: the subject is in focus and not cut off, also at the END of the shot (check 15 % and 85 %).
Fix first, then render. A shot that fails one point does not go online.
