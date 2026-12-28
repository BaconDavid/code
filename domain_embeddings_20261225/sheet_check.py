from paper_ids import *
from PIL import Image,ImageDraw
for j in [4,32]:
 src=st/f'read{j}.pdf'
 d=st/f'prev{j}';d.mkdir(exist_ok=True)
 subprocess.run(['pdftoppm','-scale-to','355','-png',str(src),str(d/'preview')],check=True)
 pages=sorted(d.glob('preview-*.png'))[:int(subprocess.check_output(['pdfinfo',str(src)]).decode().split('Pages:')[1].split()[0])]
 sheet=Image.new('RGB',(5*256,((len(pages)+4)//5)*366),'#c6d2dc')
 for k,p in enumerate(pages):
  im=Image.open(p);sheet.paste(im,(256*(k%5),366*(k//5)))
  ImageDraw.Draw(sheet).text((256*(k%5)+4,366*(k//5)+2),str(k+1),fill='#877')
 sheet.save(st/f'sheet{j}.jpg',quality=90)
 print('check',j,len(pages))

