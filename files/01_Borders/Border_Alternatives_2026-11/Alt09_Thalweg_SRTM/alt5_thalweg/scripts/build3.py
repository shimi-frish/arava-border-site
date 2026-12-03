import numpy as np, geopandas as gpd, json
from shapely.geometry import LineString, Point
from shapely.ops import substring
import trace as TR
from trace import P
T = TR.T; CRS = 'EPSG:32636'
def tr(x, y): pth = TR.trace(x, y); return np.array([T*(c+.5, r+.5) for r, c in pth])
def sm(xy, k=2):
    l = LineString(xy).simplify(45); a = np.array(l.coords)
    return LineString(np.vstack([a[0]]+[a[max(0, i-k):i+k+1].mean(0) for i in range(1, len(a)-1)]+[a[-1]]))
A5 = gpd.read_file('/mnt/project-files/valley-final/Arava_valley_final_2026-11-17.gpkg', layer='thalweg_line').to_crs(CRS).geometry.iloc[0]
if A5.coords[0][1] > A5.coords[-1][1]: A5 = LineString(list(A5.coords)[::-1])
J = json.load(open('alt5ab_meta.json'))['junction_utm']
# 1) south of the Qa': flow path from the Qa' southwards, until it merges with the old SRTM thalweg
rx = tr(*P(166, 950))
jr = next(i for i in range(60, len(rx)) if Point(rx[i]).distance(A5) < 45 and rx[i, 1] < P(160, 940)[1])
s_join = A5.project(Point(rx[jr]))
south = substring(A5, 0, s_join); red = rx[:jr+1][::-1]           # south -> north
# 2) eastern channels: split point = highest point of the channel corridor between the Qa' and the junction
D = [(168.8, 952.1), (171, 955.5), (172.7, 959.8), (174.7, 962.8), (174.7, 964.9), (173.7, 967.3), (171, 970), (168.5, 971.4)]
L = LineString([P(*p) for p in D])
best = None
for f in np.linspace(.40, .65, 60):
    q = L.interpolate(f, normalized=True); r0, c0 = TR.fd.index(q.x, q.y)
    # find two neighbouring cells: one drains to the Qa' (south), one drains north to the junction
    for dr in range(-3, 4):
        for dc in range(-3, 4):
            x, y = T*(c0+dc+.5, r0+dr+.5); p = tr(x, y)
            goesN = p[:, 1].max() > P(172, 969)[1]
            goesS = p[:, 1].min() < P(166, 951)[1]
            if goesN or goesS:
                best = best or {}
                best.setdefault('N' if goesN else 'S', []).append((np.hypot(dr, dc)+abs(f-.5)*100, x, y, p))
bS = min(best['S'], key=lambda t: t[0]); bN = min(best['N'], key=lambda t: min(np.hypot(bS[1]-t[1], bS[2]-t[2]) for _ in [0]))
print('split gap m', round(np.hypot(bS[1]-bN[1], bS[2]-bN[2])), 'elev', round(float(TR.Z[TR.fd.index(bS[1], bS[2])])))
ds = bS[3]; k = int(np.argmin(np.hypot(*(ds - red[-1]).T))); ds = ds[:k+1]     # down to where it meets the red start in the Qa'
dn = bN[3]
nx0 = tr(*J)
from scipy.spatial import cKDTree
kt = cKDTree(nx0); dd, ii = kt.query(dn)
m = int(np.argmax(dd < 45)) if (dd < 45).any() else None
print('dashed N meets the north channel after %.1f km, at %d m from the junction' % (m*0.03 if m else -1, np.hypot(*(dn[m]-J))))
nx = nx0[ii[m]:]; dn = dn[:m]
# 3) north: flow path to Wadi el-Jeib, back on the old thalweg on the Sedom flats
bi = max(i for i in range(len(nx)) if 3.40e6 <= nx[i, 1] <= 3.425e6 and Point(nx[i]).distance(A5) < 60)
sN = A5.project(Point(nx[bi])); N5 = substring(A5, sN, A5.length)
core = np.vstack([red, ds[::-1][1:], dn, nx[1:bi+1]])                       # south -> north, all channel cells
mid = sm(core)
new = LineString(list(south.coords) + list(mid.coords)[1:] + list(N5.coords)[1:])
print('new alt5 km', round(new.length/1000, 1), 'old', round(A5.length/1000, 1), '| replaced stretch: old km %.1f-%.1f' % (s_join/1000, sN/1000))
gpd.GeoDataFrame({'name': ['חלופה 5: תלווג לפי SRTM']}, geometry=[new], crs=CRS).to_crs(2039).to_file('alt5_new.gpkg', layer='alt5_thalweg_line', driver='GPKG')
json.dump({'old_km_from': s_join/1000, 'old_km_to': sN/1000, 'split': [bS[1], bS[2]]}, open('alt5_new_meta.json', 'w'))
