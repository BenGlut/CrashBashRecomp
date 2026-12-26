"""readme_hero.py <out.webp>: the moving picture of the README. Two takes of film.py of the same battle (of=): hero/main_n (the console's resolution,
original textures) on the left of the line, hero/main (4x, HD textures) on the right. Needs PIL. The largest quality that stays under 4.85 MB."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','hero'); W,HH,N,A=880,496,150,875; OUT=sys.argv[1]; ACC='#e4589f'
F=ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc',17,index=1)
def cut(im,f): k=im.width/2048; return im.convert('RGB').resize((W,HH),f,box=(0,40*k,im.width,805*k))
def tag(im,t,x,right):
    d=ImageDraw.Draw(im,'RGBA'); m=d.textlength(t,font=F); X=x-m-24 if right else x; d.rectangle((X,HH-46,X+m+24,HH-14),fill=(11,10,15,230)); d.text((X+12,HH-30),t,font=F,fill='#fff',anchor='lm')
fr=[]
for i in range(N):
    n=A+2*i; b=cut(Image.open(f'{H}/main/f{n:04d}.png'),Image.LANCZOS)
    a=Image.open(f'{H}/main_n/f{n:04d}.png').convert('RGB'); a=a.resize((a.width*4,a.height*4),0); a=cut(a,Image.BOX)
    tag(a,'Console resolution',14,False); tag(b,'4x, DualPass HD',W-14,True)
    x=round(W*(.5+.42*math.cos(2*math.pi*i/N))); b.paste(a.crop((0,0,x,HH)),(0,0)); d=ImageDraw.Draw(b)
    d.rectangle((x-2,0,x+1,HH),fill='#fff'); y=HH//2; d.rectangle((x-15,y-15,x+14,y+14),fill=ACC)
    d.polygon([(x-4,y-7),(x-11,y),(x-4,y+7)],fill='#0b0a0f'); d.polygon([(x+4,y-7),(x+11,y),(x+4,y+7)],fill='#0b0a0f'); fr.append(b)
import io,struct
def chunk(k,d): return k+struct.pack('<I',len(d))+d+b'\0'*(len(d)&1)
u24=lambda n: struct.pack('<I',n)[:3]
def whole(q):                                    # every picture on its own: nothing is kept from the one before
    body=chunk(b'VP8X',bytes([2,0,0,0])+u24(W-1)+u24(HH-1))+chunk(b'ANIM',b'\0\0\0\xff'+struct.pack('<H',0))
    for f in fr:
        m=io.BytesIO(); f.save(m,'WEBP',quality=q,method=6); d=m.getvalue(); i=12; img=b''
        while i<len(d):
            k,n=d[i:i+4],struct.unpack('<I',d[i+4:i+8])[0]; n+=n&1
            if k in (b'VP8 ',b'VP8L',b'ALPH'): img+=d[i:i+8+n]
            i+=8+n
        body+=chunk(b'ANMF',u24(0)+u24(0)+u24(W-1)+u24(HH-1)+u24(40)+b'\x02'+img)
    return b'RIFF'+struct.pack('<I',len(body)+4)+b'WEBP'+body
lo,hi=10,80
while lo<hi:
    q=(lo+hi+1)//2; d=whole(q); print('quality',q,len(d),flush=True)
    if len(d)<=4850000: lo=q; open(OUT,'wb').write(d)
    else: hi=q-1
o=Image.new('RGB',(W*2,HH*2)); im=Image.open(OUT); print(im.n_frames,im.size,im.info.get('duration'))
for k,i in enumerate((0,40,75,130)): im.seek(i); o.paste(im.convert('RGB'),((k%2)*W,(k//2)*HH))
o.save(OUT.replace('.webp','-look.png'))
