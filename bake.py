from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_FACE,TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.TopLoc import TopLoc_Location
from OCP.BRep import BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepLib import BRepLib_ToolTriangulatedShape
from pathlib import Path
import pickle,sys
W=Path(__file__).resolve().parents[2]/'work'
W.mkdir(exist_ok=True)
for kind in ['puck','pad']:
 f=Path.home()/'Downloads'/('SC_'+('puck_' if kind=='puck' else '')+'solid_stp_20260429.stp')
 r=STEPControl_Reader();r.ReadFile(str(f));r.TransferRoots();s=r.OneShape()
 BRepMesh_IncrementalMesh(s,.022,False,.095,True)
 exp=TopExp_Explorer(s,TopAbs_FACE);faces=[]
 while exp.More():
  a=TopoDS.Face(exp.Current());exp.Next()
  l=TopLoc_Location();tri=BRep_Tool.Triangulation_s(a,l)
  if not tri:continue
  BRepLib_ToolTriangulatedShape.ComputeNormals_s(a,tri)
  rev=a.Orientation()==TopAbs_REVERSED
  pts=[tri.Node(i).Transformed(l.Transformation()).Coord() for i in range(1,tri.NbNodes()+1)]
  ns=[tuple((-1 if rev else 1)*x for x in tri.Normal(i).Transformed(l.Transformation()).Coord()) for i in range(1,tri.NbNodes()+1)]
  ts=[tuple(j-1 for j in tri.Triangle(i).Get()[::-1 if rev else 1]) for i in range(1,tri.NbTriangles()+1)]
  faces.append((pts,ns,ts))
 with open(W/(kind+'.pickle'),'wb') as h:pickle.dump(faces,h)
 print(kind,len(faces),sum(len(t) for v,n,t in faces))
 print([(min(c),max(c)) for c in zip(*(p for v,n,t in faces for p in v))])
 with open(W/(kind+'.txt'),'w') as h:
  for i,(v,n,t) in enumerate(faces):
   print(i,len(t),*(round(k,2) for c in zip(*v) for k in (min(c),max(c))),file=h)


