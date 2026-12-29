from PIL import Image
A=Image.new('RGB',(1920,1440))
for i in range(36):
    im=Image.open(f'tvf/{i:02d}.jpg'); w,h=im.size; ch=int(w*0.75); A.paste(im.crop((0,(h-ch)//2,w,(h+ch)//2)).resize((320,240),Image.LANCZOS),((i%6)*320,(i//6)*240))
A.save('tv.jpg',quality=90); A.resize((960,720)).save('dbg/tv_s.jpg',quality=80)
