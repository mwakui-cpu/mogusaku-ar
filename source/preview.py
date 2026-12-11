# Orthographic CPU renderer, interpolates texture coordinates and vertex normals; no AR/device test.
import trimesh as t, numpy as np, cv2
from numba import njit
from pathlib import Path
root=Path(__file__).resolve().parents[1]
@njit
def raster(im,depth,xy,z,faces,uv,normal,tex,rgb,light):
 h,w=depth.shape
 for tri in faces:
  i,j,k=tri; ax,ay=xy[i];bx,by=xy[j];cx,cy=xy[k]
  den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
  if abs(den)<1e-8:continue
  for y in range(max(0,int(np.floor(min(ay,by,cy)))),min(h,int(np.ceil(max(ay,by,cy)))+1)):
   for x in range(max(0,int(np.floor(min(ax,bx,cx)))),min(w,int(np.ceil(max(ax,bx,cx)))+1)):
    a=((by-cy)*(x+.5-cx)+(cx-bx)*(y+.5-cy))/den;b=((cy-ay)*(x+.5-cx)+(ax-cx)*(y+.5-cy))/den;c=1-a-b
    if a<0 or b<0 or c<0:continue
    d=a*z[i]+b*z[j]+c*z[k]
    if d<=depth[y,x]:continue
    depth[y,x]=d;u=a*uv[i,0]+b*uv[j,0]+c*uv[k,0];v=a*uv[i,1]+b*uv[j,1]+c*uv[k,1]
    tx=min(tex.shape[1]-1,max(0,int(u*(tex.shape[1]-1))));ty=min(tex.shape[0]-1,max(0,int((1-v)*(tex.shape[0]-1))))
    n=a*normal[i]+b*normal[j]+c*normal[k];n/=max(1e-9,np.sqrt((n*n).sum()));shade=.57+.43*max(0.,np.dot(n,light))
    for ch in range(3):im[y,x,2-ch]=min(255,max(0,tex[ty,tx,ch]*rgb[ch]/255*shade))
 return

def render(name,angle):
 s=t.load(root/'assets/models'/f'{name}.glb',force='scene');ang=np.radians(angle);eye=np.array([np.sin(ang),.12,np.cos(ang)]);eye/=np.linalg.norm(eye);right=np.cross([0,1,0],eye);right/=np.linalg.norm(right);up=np.cross(eye,right);center=np.array([0,.132,0]) if name != "mug" else np.array([0,.047,0]);scale=760/.265 if name != "mug" else 760/.11;light=np.array([-.35,.65,.8]);light/=np.linalg.norm(light);im=np.full((960,960,3),245,np.uint8);depth=np.full((960,960),-np.inf)
 for node in s.graph.nodes_geometry:
  tr,g=s.graph[node];m=s.geometry[g].copy();m.apply_transform(tr);p=m.vertices-center;xy=np.c_[p@right,-p@up]*scale+[480,480];mat=m.visual.material;rgb=np.array(mat.baseColorFactor if mat.baseColorFactor is not None else [255]*4,dtype=float)[:3];rgb=rgb*255 if rgb.max()<=1 else rgb; tex=mat.baseColorTexture;tex=np.asarray(tex.convert('RGB')) if tex else np.full((1,1,3),255,np.uint8)
  raster(im,depth,np.ascontiguousarray(xy),np.ascontiguousarray(p@eye),m.faces,np.ascontiguousarray(m.visual.uv),np.ascontiguousarray(m.vertex_normals),tex,rgb,light)
 return cv2.resize(im,(480,480),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
 out=np.hstack([render('mogusaku_mug',a) for a in (0,45,180)]+[render('mug',20)]);cv2.imwrite(str(root/'preview.png'),out);cv2.imwrite(str(root/'comparison.png'),np.vstack([np.hstack([render(n,a) for n in ('mogusaku','mogusaku_mug','mug')]) for a in (0,45,90,180)]))
