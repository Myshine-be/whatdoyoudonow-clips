import json,subprocess
D='/home/claude/shots/';C=json.load(open('/home/claude/whatdoyoudonow-clips/episodes/true02-otzi-60/cuts.json'));J=json.load(open(D+'c60/job.json'))['items']
def nf(f): return int(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=nb_read_frames','-of','csv=p=0',f]).decode().strip().strip(','))
for i,(cs,it) in enumerate(zip(C,J)):
    n=max(1,round(it['dur']*30));I=[];F=[];left=n
    for k,(p,s,a,sh,z0,z1,cx,cy) in enumerate(cs):
        m=left if k==len(cs)-1 else round(n*sh);left-=m;f=f'{D}o{p}full/{s:02d}.mp4';N=nf(f);a=int(a*30)
        if a+m>N: a=max(0,N-m)
        sp=min(1,(N-a)/m);I+=['-i',f]   # too short: slow it down a little
        if sp<.8: print('beat',i,'cut',k,'speed',round(sp,2))
        F.append(f"[{k}:v]trim=start_frame={a},setpts=(PTS-STARTPTS)/{sp},fps=30,trim=end_frame={m},setpts=N/30/TB,scale=2160:3840:flags=lanczos,zoompan=z='{z0}+({z1}-{z0})*on/{m}':x='(iw-iw/zoom)*{cx}':y='(ih-ih/zoom)*{cy}':d=1:s=1080x1920:fps=30,tpad=stop_mode=clone:stop=30,trim=end_frame={m},setsar=1,format=yuv420p[s{k}]")
    F.append(''.join(f'[s{k}]' for k in range(len(cs)))+f'concat=n={len(cs)}[v]');o=f'{D}c60/{i:02d}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y',*I,'-filter_complex',';'.join(F),'-map','[v]','-r','30','-c:v','libx264','-crf','14','-preset','veryfast',o],check=True);r=nf(o)
    if r!=n: print('beat',i,r,n)
