import yaml,sys
from PIL import Image,ImageDraw,ImageFont
b=sys.argv[1]; F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
d=yaml.safe_load(open(b+'/rings.yml'))['pages']
for n in map(int,sys.argv[2:]):
    # contact sheet: each label's crop with the key it was given
    im=Image.open(f'/tmp/bd/{n}.png').convert('RGB'); L=d[n]['labels']; cols=16
    S=Image.new('RGB',(cols*100,((len(L)+cols-1)//cols)*80),'white'); D=ImageDraw.Draw(S)
    for i,(k,x,y) in enumerate(L):
        c=im.crop((x-32,y-19,x+32,y+19)).resize((96,57)); X,Y=(i%cols)*100,(i//cols)*80
        S.paste(c,(X,Y+21)); D.text((X+2,Y-1),k,fill='red',font=F)
        D.line((X+48,Y+21,X+48,Y+26),fill='blue')
    S.save(f'/tmp/bd/ov-{n}.png')
