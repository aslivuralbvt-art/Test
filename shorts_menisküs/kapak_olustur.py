import math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
FD="/tmp/claude-0/s/103087562276/scratchpad/skill/assets/fonts/"
def anton(s): return ImageFont.truetype(FD+"Anton-Regular.ttf",s)
def mont(s,w="Black"):
    f=ImageFont.truetype(FD+"Montserrat-Variable.ttf",s); f.set_variation_by_name(w); return f
W,H=1080,1920
src=Image.open(sys.argv[1]).convert("RGB").resize((W,H),Image.LANCZOS)
im=src.copy()
box=(480,1630,1080,1800); im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(25)),box[:2])
im=ImageEnhance.Color(im).enhance(1.12); im=ImageEnhance.Contrast(im).enhance(1.06)
sh=Image.new("L",(1,H))
for y in range(H): sh.putpixel((0,y),int(min(215,max(0,(y-1150)/700)*215+max(0,(230-y)/230)*80)))
im=Image.composite(Image.new("RGB",(W,H),(12,4,4)),im,sh.resize((W,H))).convert("RGBA")

def shadow_text(layer_img,xy,text,font,fill,stroke=0,sc=(0,0,0),sh=0,anchor="la"):
    if sh:
        m=Image.new("L",layer_img.size); ImageDraw.Draw(m).text((xy[0]+sh,xy[1]+sh),text,font=font,fill=255,stroke_width=stroke,anchor=anchor)
        s=Image.new("RGBA",layer_img.size,(0,0,0,0)); s.putalpha(m.filter(ImageFilter.GaussianBlur(6)).point(lambda v:int(v*.85))); layer_img.alpha_composite(s)
    ImageDraw.Draw(layer_img).text(xy,text,font=font,fill=fill,stroke_width=stroke,stroke_fill=sc,anchor=anchor)

# --- Büyüteç: yırtık bölgesi 1.9x ---
cx,cy,r=800,1000,250; sx,sy=840,990; z=1.6; rs=int(r/z)
lens=src.crop((sx-rs,sy-rs,sx+rs,sy+rs)).resize((2*r,2*r),Image.LANCZOS)
lens=ImageEnhance.Contrast(lens).enhance(1.12); lens=ImageEnhance.Color(lens).enhance(1.2)
mask=Image.new("L",(2*r,2*r)); ImageDraw.Draw(mask).ellipse((0,0,2*r-1,2*r-1),fill=255)
g=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(g).ellipse((cx-r-14,cy-r-14,cx+r+14,cy+r+14),fill=(255,120,60,200))
im.alpha_composite(g.filter(ImageFilter.GaussianBlur(26)))
s=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(s).ellipse((cx-r+12,cy-r+18,cx+r+12,cy+r+18),fill=(0,0,0,170)); im.alpha_composite(s.filter(ImageFilter.GaussianBlur(12)))
L=lens.convert("RGBA"); L.putalpha(mask); im.alpha_composite(L,(cx-r,cy-r))
d=ImageDraw.Draw(im)
d.ellipse((cx-r-9,cy-r-9,cx+r+9,cy+r+9),outline=(15,8,6),width=8)
d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=(255,248,236),width=12)
# büyüteç sapı
a=math.radians(140); p1=(cx+(r+8)*math.cos(a),cy+(r+8)*math.sin(a)); p2=(cx+(r+150)*math.cos(a),cy+(r+150)*math.sin(a))
d.line([p1,p2],fill=(15,8,6),width=44); d.line([p1,p2],fill=(255,248,236),width=30)

# --- Kırmızı "YIRTIK!" etiketi ---
tag=Image.new("RGBA",(300,130),(0,0,0,0)); td=ImageDraw.Draw(tag)
td.rounded_rectangle((6,6,294,124),radius=22,fill=(225,30,30),outline=(15,8,6),width=6)
shadow_text(tag,(150,66),"YIRTIK!",anton(82),(255,255,255),stroke=3,sc=(80,0,0),anchor="mm")
tag=tag.rotate(-8,resample=Image.BICUBIC,expand=True)
ts=Image.new("RGBA",(W,H),(0,0,0,0)); ts.alpha_composite(tag,(cx-r-60,cy-r-60))
im.alpha_composite(ts)

# --- Üst: beyaz çıkartma etiket ---
st=Image.new("RGBA",(980,170),(0,0,0,0)); sd=ImageDraw.Draw(st)
sd.rounded_rectangle((8,8,972,162),radius=14,fill=(255,252,245),outline=(15,8,6),width=7)
fa=anton(92); t1="DİZİNDEKİ"; t2="GİZLİ AMORTİSÖR"; w1=sd.textlength(t1+" ",font=fa); w2=sd.textlength(t2,font=fa)
x=(980-w1-w2)/2; sd.text((x,124),t1,font=fa,fill=(15,10,8),anchor="ls")
og=Image.new("RGBA",(980,170)); 
for yy in range(170): ImageDraw.Draw(og).line([(0,yy),(980,yy)],fill=(int(255-20*yy/170),int(150-90*yy/170),20,255))
m=Image.new("L",(980,170)); ImageDraw.Draw(m).text((x+w1,124),t2,font=fa,fill=255,anchor="ls")
mo=Image.new("L",(980,170)); ImageDraw.Draw(mo).text((x+w1,124),t2,font=fa,fill=255,anchor="ls",stroke_width=5)
k=Image.new("RGBA",(980,170),(15,8,6,0)); k.putalpha(mo); st.alpha_composite(k); og.putalpha(m); st.alpha_composite(og)
st=st.rotate(-2.5,resample=Image.BICUBIC,expand=True)
ss=Image.new("RGBA",(W,H),(0,0,0,0)); ss.alpha_composite(st,((W-st.width)//2+8,48+10))
sb=Image.new("RGBA",(W,H),(0,0,0,0)); sb.putalpha(ss.getchannel("A").filter(ImageFilter.GaussianBlur(8)).point(lambda v:int(v*.6)))
im.alpha_composite(sb); im.alpha_composite(st,((W-st.width)//2,48))

# --- Alt: büyük MENİSKÜS + kırmızı-turuncu eğik kutu ---
big=Image.new("RGBA",(W,H),(0,0,0,0))
shadow_text(big,(W/2,1520),"MENİSKÜS",anton(235),(255,255,255),stroke=13,sc=(12,6,4),sh=12,anchor="ms")
im.alpha_composite(big)
bx=Image.new("RGBA",(900,190),(0,0,0,0)); bd=ImageDraw.Draw(bx)
for xx in range(900): bd.line([(xx,0),(xx,190)],fill=(int(255-40*xx/900),int(196-150*xx/900),int(30-10*xx/900),255))
bm=Image.new("L",(900,190)); ImageDraw.Draw(bm).rectangle((0,0,899,189),fill=255); bx.putalpha(bm)
ImageDraw.Draw(bx).rectangle((0,0,899,189),outline=(12,6,4),width=8)
shadow_text(bx,(450,100),"NEDEN YIRTILIR?",anton(130),(15,8,6),anchor="mm")
bx=bx.rotate(3,resample=Image.BICUBIC,expand=True)
bs=Image.new("RGBA",(W,H),(0,0,0,0)); bs.alpha_composite(bx,((W-bx.width)//2+10,1545+12))
im.alpha_composite(Image.merge("RGBA",(*Image.new("RGB",(W,H),(0,0,0)).split(),bs.getchannel("A").filter(ImageFilter.GaussianBlur(8)).point(lambda v:int(v*.7)))))
im.alpha_composite(bx,((W-bx.width)//2,1545))

br=Image.new("RGBA",(W,H),(0,0,0,0))
shadow_text(br,(W/2,1850),"BEDENİNE YOLCULUK",mont(52,"ExtraBold"),(255,255,255),stroke=6,sh=4,anchor="ms")
im.alpha_composite(br)
im.convert("RGB").save(sys.argv[2],quality=95)
