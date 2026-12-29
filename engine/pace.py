"""PACE (Mo, 29/12/2026: "our stories are too slow, people are impatient"). Faster voice and no dead air: every silence in the narration is cut to a fixed length,
and the word times move along, so captions, picture cuts, effects and music stay on the word.
episode.json: "pace": "fast" (default for new episodes) | "old". A beat may keep one pause on purpose: "hold": 0.6 (seconds after the beat)."""
import json, os, re, subprocess
RATE = "+13%"; GAP = .05; COMMA = .10; STOP_ = .13; TAIL = .17; LEAD = .03; HOT = .34   # seconds of silence: between words, after a comma, after a sentence, after a beat, before it, before a word marked as the shock (|)
OLD = ("ep", "TSC", "True_Story_01", "True_Story_02", "True_Story_03", "True_Story_04", "True_Story_05", "True_Story_06", "True_Story_07")   # already built and timed on the old voice

def is_fast(ep):
    f = (ep.get("series") or {}).get("file") or ""; return ep.get("pace", "old" if not f or f.startswith(OLD) else "fast") == "fast"

def tighten(mp3, words, text, out):
    """words: [{w, s, e}] with punctuation. Writes out (wav), returns (words with new times, duration)."""
    seg, t, new = [], LEAD, []
    n = len(words)
    for i, w in enumerate(words):   # keep a little air round every word so no consonant is lost
        s = max(0, w["s"] - (.03 if i == 0 or w["s"] - words[i - 1]["e"] > .08 else 0)); e = w["e"] + (.05 if i == n - 1 or words[i + 1]["s"] - w["e"] > .10 else 0)
        if seg and s - seg[-1][1] < .10: seg[-1][1] = e; seg[-1][3].append(i)
        else: seg.append([s, e, 0.0, [i]])
    for k, g in enumerate(seg):
        g[2] = t
        for i in g[3]: w = words[i]; new.append({**w, "s": t + w["s"] - g[0], "e": t + w["e"] - g[0]})
        t += g[1] - g[0]
        if k + 1 < len(seg):
            last = words[g[3][-1]]["w"]; p = STOP_ if re.search(r"[.!?…]$", last) else COMMA if re.search(r"[,;:]$", last) else GAP
            t += max(0, min(p, seg[k + 1][0] - g[1]) - .03)
    dur = t + TAIL; fl = []
    for k, (s, e, at, _) in enumerate(seg): fl.append(f"[0:a]atrim={s:.4f}:{e:.4f},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.006,afade=t=out:st={max(0, e - s - .012):.4f}:d=0.012,adelay={int(at * 1000)}:all=1[s{k}]")
    fl.append("".join(f"[s{k}]" for k in range(len(seg))) + f"amix=inputs={len(seg)}:normalize=0:duration=longest,apad,atrim=0:{dur:.3f}[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-filter_complex", ";".join(fl), "-map", "[o]", "-ac", "1", out], check=True); return new, dur

def report(words_n, dur, shots): return f"tempo: {words_n / dur * 60:.0f} words/min, {dur:.1f} s, a new picture every {dur / max(1, shots):.1f} s"
