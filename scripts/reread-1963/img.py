import subprocess,os
from PIL import Image
P='/home/claude/work/c6/'
def page(n):
    f=f'{P}pg/{n:03d}.png'
    if not os.path.exists(f):
        subprocess.run(['pdfimages','-png','-f',str(n),'-l',str(n),P+'book.pdf',f'{P}pg/x{n:03d}'],check=True)
        import glob
        c=max(glob.glob(f'{P}pg/x{n:03d}-*.png'),key=lambda g:os.path.getsize(g)); os.rename(c,f)
        for g in glob.glob(f'{P}pg/x{n:03d}-*.png'): os.remove(g)
    return Image.open(f).convert('L')
