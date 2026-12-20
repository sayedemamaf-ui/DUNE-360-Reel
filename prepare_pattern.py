"""Extract normalized contours from the original DUNE DXF into assets/pattern.json.
Requires: python -m pip install ezdxf
Run: python prepare_pattern.py "assets/dune pattern.dxf"
CAUTION: source SPLINE boundary loops are NOT automatically groove centerlines.
This script does not model CNC-recessed negative geometry.
"""
import os,sys,json
import ezdxf
if len(sys.argv)!=2:
    raise SystemExit('Usage: python prepare_pattern.py "assets/dune pattern.dxf"')
source=sys.argv[1]
doc=ezdxf.readfile(source)
contours=[]
for e in doc.modelspace():
    if e.dxftype()!="SPLINE":continue
    pts=list(e.flattening(0.02))
    if len(pts)<3:continue
    # This scaling comes from the measured original 45 x 65 drawing footprint.
    # It should be audited against source extents in the exact DXF provided.
    contours.append([[round(p.x*10,4),round((p.y+65)*500/65,4)] for p in pts])
base=os.path.dirname(os.path.abspath(__file__))
path=os.path.join(base,"assets","pattern.json")
os.makedirs(os.path.dirname(path),exist_ok=True)
with open(path,"w",encoding="utf-8") as f:
    json.dump({"source":source,"units":"mm","contours":contours,
       "warning":"SPLINE closed outlines are not machined groove centerlines; boolean and topology analysis still required."},f)
print(path, len(contours),"closed spline curves")
