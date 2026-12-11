import json,struct,hashlib
from pathlib import Path
import trimesh as t,numpy as np
root=Path(__file__).resolve().parents[1]/'assets/models'
def load(n):
 p=root/(n+'.glb'); b=p.read_bytes(); length=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+length]); binary=b[28+length:];return j,binary,t.load(p,force='scene',process=False)
def mat(x,k):
 j,b,_=x; m=next(m for m in j['meshes'] if m['name']==k); a=j['materials'][m['primitives'][0]['material']];a=json.loads(json.dumps(a))
 for v in [a.get('pbrMetallicRoughness',{}),a]:
  for n in list(v):
   if n.endswith('Texture'):
    tx=j['textures'][v[n]['index']];im=j['images'][tx['source']];bv=j['bufferViews'][im['bufferView']];i=bv.get('byteOffset',0);v[n]['index']=hashlib.sha256(b[i:i+bv['byteLength']]).hexdigest()
 return a
s,h,c=[load(n) for n in ('mogusaku','mogusaku_mug','mug')]
for n,x in zip(('単体','所持版','マグ'),(s,h,c)):
 j,b,sc=x
 for k,m in sc.geometry.items():
  assert np.isfinite(m.vertices).all() and np.isfinite(m.vertex_normals).all(),k
  assert np.all(m.area_faces>1e-14),k
  assert np.allclose(np.linalg.norm(m.vertex_normals,axis=1),1,atol=1e-5),k
 print(n, '全頂点・法線有限、退化面0、単位法線合格',sum(len(m.faces) for m in sc.geometry.values()))
for k,a in s[2].geometry.items():
 b=h[2].geometry[k];assert mat(s,k)==mat(h,k),k
 if not k.startswith(('Sleeve','Cuff','Hand')):
  assert np.array_equal(a.vertices,b.vertices) and np.array_equal(a.faces,b.faces),k
  assert np.allclose(a.vertex_normals,b.vertex_normals,atol=1e-6),k
print('キャラクター全69部品の材質・埋込画像一致、腕6部品以外63部品の形状・法線一致')
for k,a in c[2].geometry.items():
 b=h[2].geometry[k];assert mat(c,k)==mat(h,k),k
 assert np.allclose(a.vertices*.86+[-.004,.052,.135],b.vertices,atol=1e-8),k
 assert np.array_equal(a.faces,b.faces),k
 assert np.allclose(a.vertex_normals,b.vertex_normals,atol=1e-5),k
print('マグ2部品の材質・埋込画像・形状・法線一致（均一倍率・移動を除く）')
