# saved read_asset parts -> NN.mp4, matched by sha256 with the artifact's out/ list (sha.json: {sha: nr})
import glob,hashlib,json,os,sys
S=json.load(open('/home/claude/shots/sha.json')); D='/home/claude/shots/full/'
F=sorted(glob.glob('/tmp/claude-tool-results/*/mcp-claude-artifacts-blob-*'))
B=[open(f,'rb').read() for f in F]; h=lambda b: hashlib.sha256(b).hexdigest(); seen=set()
for i,b in enumerate(B):
    for q in (b, b+(B[i+1] if i+1<len(B) else b''), b+(B[i-1] if i else b'')):
        k=h(q)
        if k in S: open(f'{D}{S[k]:02d}.mp4','wb').write(q); seen.add(S[k]); break
print('ok',sorted(seen),'mist',sorted(set(S.values())-seen))
