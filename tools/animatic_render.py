import json,subprocess,textwrap
from PIL import Image,ImageDraw,ImageFont
S=json.load(open('shots.json')); S[3]['d']=6; S[5]['d']=4
json.dump(S,open('shots.json','w'),ensure_ascii=False,indent=1)
IMG='/Users/marcspaeth/Claude/20261127 HelloFresh_HarryPotter/ImmoAtlas/storyboard/img/'
W,H=1280,720; ORANGE=(255,122,51); INK=(21,19,18)
F=lambda s,b=True: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf' if b else '/System/Library/Fonts/Supplemental/Arial.ttf',s)
def wrap(d,txt,font,maxw):
    words=txt.split(); lines=[]; cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if d.textlength(t,font=font)<=maxw: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur); return lines
t=0
for i,s in enumerate(S,1):
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    tc=f"{int(t//60)}:{int(t%60):02d}"
    if s['img']:
        Image.open(IMG+s['img']+'.jpg').convert('RGB').resize((W*2,H*2),Image.LANCZOS).save(f'base{i:02d}.png')
        f=F(30); lines=wrap(d,s['ost'],f,760); lh=38
        bh=len(lines)*lh+22; x0,y0=48,H-60-bh
        bw=max(d.textlength(l,font=f) for l in lines)+36
        d.rectangle([x0,y0,x0+bw,y0+bh],fill=INK+(235,)); d.rectangle([x0,y0,x0+6,y0+bh],fill=ORANGE)
        for k,l in enumerate(lines): d.text((x0+22,y0+11+k*lh),l,font=f,fill=(255,255,255))
    else:
        base=Image.new('RGB',(W*2,H*2),INK); base.save(f'base{i:02d}.png')
        f=F(84); a,b='Immo','Atlas München'
        wa=d.textlength(a,font=f); wt=wa+d.textlength(b,font=f); x=(W-wt)/2; y=H/2-70
        d.text((x,y),a,font=f,fill=(255,255,255)); d.text((x+wa,y),'Atlas',font=f,fill=ORANGE)
        d.text((x+wa+d.textlength('Atlas',font=f),y),' München',font=f,fill=(255,255,255))
        sm=F(22,False); src='Daten: Wohnungsmarktbarometer München (ImmoScout24-Inserate) · Angebotsmieten Bayern, StMJ · Karte © OpenStreetMap-Mitwirkende'
        for k,l in enumerate(wrap(d,src,sm,1000)): d.text(((W-d.textlength(l,font=sm))/2,H/2+50+k*30),l,font=sm,fill=(201,193,184))
    # slate tag
    tag=f"{i}  ·  {tc}"; tf=F(22); tw=d.textlength(tag,font=tf)
    d.rectangle([W-tw-44,20,W-20,58],fill=(0,0,0,150)); d.text((W-tw-32,26),tag,font=tf,fill=ORANGE)
    ov.save(f'ov{i:02d}.png'); s['t']=t; t+=s['d']
json.dump(S,open('shots.json','w'),ensure_ascii=False,indent=1)
print('total',t)
