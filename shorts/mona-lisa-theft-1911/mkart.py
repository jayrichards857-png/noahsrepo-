# Straightens the paintings seen in two public-domain pictures of the Salon Carre (Castiglione 1861, Beroud 1911) into wall textures.
import numpy as np, subprocess
from PIL import Image, ImageFilter, ImageEnhance
def warp(im, q, w, h):
    # q: TL TR BR BL in the picture -> w x h rectangle
    A=[];B=[]
    for (x,y),(u,v) in zip([(0,0),(w,0),(w,h),(0,h)],q):
        A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];B+=[u,v]
    c=np.linalg.solve(np.array(A,float),np.array(B,float)); return im.transform((w,h),Image.PERSPECTIVE,c,Image.BICUBIC)
def paint(i,k=5,b=1.0,c=1.0,s=1.0): # small brush-like smoothing so the texture reads as low-poly paint, not a photo
    i=i.filter(ImageFilter.ModeFilter(k)); i=i.filter(ImageFilter.SMOOTH); return ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(i).enhance(b)).enhance(c)).enhance(s)
C=Image.open('ref/castig.jpg').convert('RGB'); B=Image.open('ref/beroud.jpg').convert('RGB')
Q={'cana':([(848,298),(1143,88),(1172,410),(862,485)],768,520),'pieta':([(456,380),(562,378),(560,533),(454,533)],352,512),'a':([(356,401),(430,401),(430,462),(354,462)],384,310),'b':([(350,487),(432,487),(430,555),(348,555)],384,320),'c':([(586,398),(657,398),(656,444),(586,444)],384,250),'d':([(583,465),(660,465),(656,562),(580,562)],340,430),'e':([(586,588),(658,588),(658,632),(586,632)],384,236),'f':([(713,432),(762,424),(768,533),(713,535)],256,512),'immac':([(955,505),(1000,496),(1010,632),(960,628)],256,512),'g':([(1023,508),(1060,500),(1065,562),(1028,567)],256,360),'h':([(1077,480),(1128,470),(1132,570),(1082,575)],300,420),'i':([(1155,482),(1188,477),(1192,548),(1157,552)],256,400),'j':([(1208,205),(1290,185),(1310,445),(1232,462)],300,640),'k':([(862,522),(898,516),(903,590),(868,592)],256,400),'l':([(1033,605),(1058,602),(1062,642),(1036,645)],256,330),'m':([(1120,600),(1143,597),(1146,642),(1123,645)],256,360)}
for n,(q,w,h) in Q.items(): paint(warp(C,[(x,y+60) for x,y in q],w,h),5,1.12,1.05,1.05).save(f'art/{n}.jpg',quality=88)
paint(warp(B,[(6,52),(248,100),(246,400),(6,408)],512,560),3,1.35,1.0,0.8).save('art/titian.jpg',quality=90)
paint(warp(B,[(604,150),(723,184),(721,370),(603,374)],480,500),3,1.4,1.0,0.8).save('art/corr.jpg',quality=90)
m=Image.open('ref/mona.jpg').convert('RGB'); m=ImageEnhance.Color(ImageEnhance.Brightness(m).enhance(1.12)).enhance(1.05).filter(ImageFilter.ModeFilter(3)); m.save('art/mona.jpg',quality=93); m.resize((256,382)).save('art/mona_s.jpg',quality=90)
W=Image.new('RGB',(1500,820)); x=y=0
import glob
for f in sorted(glob.glob('art/*.jpg')):
    i=Image.open(f); i.thumbnail((200,200)); 
    if x+i.width>1500: x=0;y+=205
    W.paste(i,(x,y)); x+=i.width+6
W.save('r1.jpg',quality=88)
