import struct, hashlib, PIL
from PIL import ImageFont
f=ImageFont.load_default(size=16).font_bytes
print('PIL',PIL.__version__,'SHA-256',hashlib.sha256(f).hexdigest())
n=struct.unpack_from('>H',f,4)[0]
for i in range(n):
 tag,_,o,l=struct.unpack_from('>4sIII',f,12+16*i)
 if tag!=b'name':continue
 _,k,s=struct.unpack_from('>3H',f,o)
 for j in range(k):
  a,b,c,tag,ln,off=struct.unpack_from('>6H',f,o+6+12*j)
  if tag in (0,1,8,13,14):print(tag,f[o+s+off:o+s+off+ln].decode('utf-16-be' if a==3 else 'latin-1'))
