import sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
src,out=sys.argv[1],sys.argv[2]
FD="/tmp/claude-0/s/103087562276/scratchpad/fonts/"
def anton(s): return ImageFont.truetype(FD+"Anton.ttf",s)
def mont(s,w="Black"):
    f=ImageFont.truetype(FD+"Mont.ttf",s); f.set_variation_by_name(w); return f
W,H=1080,1920
im=Image.open(src).convert("RGB").resize((W,H),Image.LANCZOS)

box=(860,1490,1080,1610); im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(25)),box[:2])
im=ImageEnhance.Color(im).enhance(1.15); im=ImageEnhance.Contrast(im).enhance(1.08)
# alt ve üst hafif karartma
sh=Image.new("L",(1,H))
for y in range(H):
    a=max(0,(y-1050)/870)*170 + max(0,(260-y)/260)*90
    sh.putpixel((0,y),int(min(200,a)))
im=Image.composite(Image.new("RGB",(W,H),(10,6,4)),im,sh.resize((W,H)))
im=im.convert("RGBA")

def vgrad(w,h,c1,c2):
    g=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(g)
    for y in range(h):
        t=y/max(1,h-1); d.line([(0,y),(w,y)],fill=tuple(int(c1[i]+(c2[i]-c1[i])*t) for i in range(3))+(255,))
    return g
def hgrad(w,h,c1,c2):
    return vgrad(h,w,c1,c2).rotate(90,expand=True)

def text_layer(text,font,fill,stroke=0,sc=(0,0,0),shadow=0,glow=None,spacing=0):
    d0=ImageDraw.Draw(Image.new("L",(1,1)))
    bb=d0.multiline_textbbox((0,0),text,font=font,stroke_width=stroke,spacing=spacing,align="center")
    bb=[int(v) for v in bb]; pad=60; w=bb[2]-bb[0]+2*pad; h=bb[3]-bb[1]+2*pad; o=(pad-bb[0],pad-bb[1])
    L=Image.new("RGBA",(w,h),(0,0,0,0))
    if glow:
        m=Image.new("L",(w,h)); ImageDraw.Draw(m).multiline_text(o,text,font=font,fill=255,stroke_width=stroke+6,spacing=spacing,align="center")
        m=m.filter(ImageFilter.GaussianBlur(22)); g=Image.new("RGBA",(w,h),glow+(0,)); g.putalpha(m.point(lambda v:min(255,int(v*1.6)))); L=Image.alpha_composite(L,g)
    if shadow:
        m=Image.new("L",(w,h)); ImageDraw.Draw(m).multiline_text((o[0]+shadow,o[1]+shadow),text,font=font,fill=255,stroke_width=stroke,spacing=spacing,align="center")
        s=Image.new("RGBA",(w,h),(0,0,0,0)); s.putalpha(m.filter(ImageFilter.GaussianBlur(6)).point(lambda v:int(v*0.85))); L=Image.alpha_composite(L,s)
    if stroke:
        m=Image.new("L",(w,h)); ImageDraw.Draw(m).multiline_text(o,text,font=font,fill=255,stroke_width=stroke,spacing=spacing,align="center")
        s=Image.new("RGBA",(w,h),sc+(0,)); s.putalpha(m); L=Image.alpha_composite(L,s)
    m=Image.new("L",(w,h)); ImageDraw.Draw(m).multiline_text(o,text,font=font,fill=255,spacing=spacing,align="center")
    if isinstance(fill,Image.Image):
        bbm=m.getbbox(); f=fill.resize((bbm[2]-bbm[0],bbm[3]-bbm[1])); F=Image.new("RGBA",(w,h)); F.paste(f,bbm[:2])
    else: F=Image.new("RGBA",(w,h),fill+(255,))
    F.putalpha(m); return Image.alpha_composite(L,F)

def paste_c(L,cx,y):
    im.alpha_composite(L,(int(cx-L.width/2),int(y)))

# --- Üst bant (sarı→turuncu, hafif eğik) ---
bw,bh=1000,170
band=Image.new("RGBA",(bw+80,bh+80),(0,0,0,0))
g=hgrad(bw,bh,(255,214,40),(255,130,20))
sm=Image.new("RGBA",(bw,bh),(0,0,0,0)); sm.putalpha(160); band.paste(Image.new("RGBA",(bw,bh),(0,0,0,150)),(48,52))
band=band.filter(ImageFilter.GaussianBlur(8)); band.alpha_composite(g,(40,40))
bd=ImageDraw.Draw(band); fA=anton(138)
w1=bd.textlength("ÇAPRAZ",font=fA); w2=bd.textlength("BAĞIN",font=fA); gap=28
x0=40+(bw-(w1+gap+w2))/2; base=40+bh-38
sl=Image.new("L",band.size); ImageDraw.Draw(sl).text((x0+5,base+5),"ÇAPRAZ",font=fA,anchor="ls",stroke_width=9,fill=255)
shd=Image.new("RGBA",band.size,(0,0,0,0)); shd.putalpha(sl.filter(ImageFilter.GaussianBlur(4)).point(lambda v:int(v*.8))); band.alpha_composite(shd)
bd.text((x0,base),"ÇAPRAZ",font=fA,anchor="ls",fill=(255,255,255),stroke_width=9,stroke_fill=(0,0,0))
bd.text((x0+w1+gap,base),"BAĞIN",font=fA,anchor="ls",fill=(15,10,8))
band=band.rotate(2.2,resample=Image.BICUBIC,expand=True)
im.alpha_composite(band,((W-band.width)//2,25))

# --- Büyük başlık ---
og=vgrad(10,100,(255,226,60),(242,72,18))
big=text_layer("NEDEN\nKOPAR?",anton(250),og,stroke=13,sc=(12,8,6),shadow=12,spacing=-55)
paste_c(big,W/2,1150)

# --- Camgöbeği "3 BÜYÜK RİSK" + ok ---
cy=text_layer("3 BÜYÜK RİSK",anton(104),(170,250,255),stroke=5,sc=(10,30,40),glow=(40,210,255))
im.alpha_composite(cy,(10,880))
# eğri ok -> dizdeki X (≈ 830,950)
d=ImageDraw.Draw(im)
P0,P1,P2=(470,935),(560,770),(745,905)
pts=[((1-t)**2*P0[0]+2*(1-t)*t*P1[0]+t*t*P2[0],(1-t)**2*P0[1]+2*(1-t)*t*P1[1]+t*t*P2[1]) for t in [i/60 for i in range(61)]]
sh=Image.new("RGBA",(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sh); ds.line([(x+4,y+4) for x,y in pts],fill=(0,0,0,200),width=14,joint="curve")
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
d.line(pts,fill=(255,246,225),width=11,joint="curve")
ang=math.atan2(P2[1]-P1[1],P2[0]-P1[0]); L=58
tip=(P2[0]+12*math.cos(ang),P2[1]+12*math.sin(ang))
a1=(tip[0]-L*math.cos(ang-0.5),tip[1]-L*math.sin(ang-0.5)); a2=(tip[0]-L*math.cos(ang+0.5),tip[1]-L*math.sin(ang+0.5))
d.polygon([tip,a1,a2],fill=(255,246,225))

# --- Sayfa adı ---
br=text_layer("BEDENİNE YOLCULUK",mont(52,"ExtraBold"),(255,255,255),stroke=6,shadow=4)
paste_c(br,W/2,1745)
im.convert("RGB").save(out,quality=95)
