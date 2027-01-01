"""Bakes OFL display/body fonts to 1-bit bitmap strikes. Rye (c) Sorkin Type Co, Jersey 10/15 (c) The Soft Type Project Authors - SIL OFL 1.1."""
import os,glob,sys
from PIL import Image,ImageDraw,ImageFont
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); _c={}
FILES=dict(rye='rye.ttf',body='jersey10.ttf',mid='jersey15.ttf')
def font(n,s):
    if (n,s) not in _c: _c[(n,s)]=ImageFont.truetype(os.path.join(HERE,'fonts',FILES[n]),s)
    return _c[(n,s)]
def text_img(t,n,s,col=(255,255,255)):
    f=font(n,s); b=f.getbbox(t); im=Image.new('L',(b[2]-b[0]+2,b[3]-b[1]+2)); ImageDraw.Draw(im).text((-b[0]+1,-b[1]+1),t,font=f,fill=255)
    a=np.asarray(im)>118; o=np.zeros((*a.shape,4),np.uint8); o[a]=(*[int(v) for v in col],255); return Image.fromarray(o,'RGBA')
CH=''.join(chr(c) for c in range(32,127))+'’‘“”—–…•·×éñ£©→←↑↓'
def strike(n,s):
    f=font(n,s); asc,desc=f.getmetrics(); G=[]
    for ch in CH:
        adv=f.getlength(ch); b=f.getbbox(ch); w=max(1,b[2]-min(0,b[0])+1); im=Image.new('L',(w+2,asc+desc+2)); ImageDraw.Draw(im).text((1,1),ch,font=f,fill=255); a=np.asarray(im)>(118 if n=='rye' else 127); G.append((ch,a,adv))
    return asc+desc,G
