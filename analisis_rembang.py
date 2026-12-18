# -*- coding: utf-8 -*-
# Membuat Gambar 1-3 artikel (peta tenaga, peta fasilitas, grafik batang) dan hasil_analisis.json
# Cara pakai: taruh file ini dan batas_kecamatan_rembang_shp.zip di satu folder, lalu:
#   pip install geopandas matplotlib numpy
#   python analisis_rembang.py
# -*- coding: utf-8 -*-
import json, math
import numpy as np
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

KEC = ["Sumber","Bulu","Gunem","Sale","Sarang","Sedan","Pamotan","Sulang","Kaliori",
       "Rembang","Pancur","Kragan","Sluke","Lasem"]
DATA = {
 "perawat":[31,14,24,19,41,26,86,23,23,705,21,50,25,30],
 "bidan":  [23,23,22,23,52,30,61,27,27,201,38,44,26,36],
 "farmasi":[13,2,6,9,17,12,20,13,6,138,6,16,7,13],
 "gizi":   [4,3,2,4,7,3,5,2,3,28,2,5,3,2],
 "rsu":    [0,0,0,0,0,0,1,0,0,3,0,0,0,0],
 "pri":    [1,0,1,1,2,1,1,1,1,0,1,2,1,1],
 "prj":    [0,1,0,0,0,0,0,0,0,2,0,0,0,0],
 "klinik": [0,0,1,0,2,0,1,0,0,7,0,0,0,0],
}
IND = [("perawat","Perawat","tenaga",1,True,"Peraw."),
       ("bidan","Bidan","tenaga",1,True,"Bidan"),
       ("farmasi","Tenaga kefarmasian","tenaga",1,True,"Kefarm."),
       ("gizi","Tenaga gizi","tenaga",1,True,"Gizi"),
       ("rsu","Rumah sakit umum","fasilitas",0,True,"RSU"),
       ("pri","Puskesmas rawat inap","fasilitas",2,False,"PRI"),
       ("prj","Puskesmas rawat jalan","fasilitas",2,False,"PRJ"),
       ("klinik","Klinik pratama","fasilitas",1,True,"Klinik")]
LUAS = [92,110,123,140,124,121,117,80,62,133,122,107,122,95]

def fmt(v, d, strip):
    s = "{:.{d}f}".format(v, d=d)
    if strip and "." in s: s = s.rstrip("0").rstrip(".")
    return s.replace(".", ",")
def fid(x, d=1):  # angka id
    return "{:.{d}f}".format(x, d=d).replace(".", ",")
def breaks(a):
    lo, hi = min(a), max(a); w = (hi-lo)/3
    return [lo, lo+w, lo+2*w, hi]
def kls(v, br):
    return 0 if v <= br[1]+1e-9 else (1 if v <= br[2]+1e-9 else 2)

R = {"kec": KEC, "ind": {}, "kelas": {}, "luas": LUAS}
for key, jud, grp, d, strip, _ in IND:
    a = np.array(DATA[key], float)
    br = breaks(a)
    cls = [kls(v, br) for v in a]
    cnt = [cls.count(i) for i in range(3)]
    tot = a.sum(); mean = a.mean(); cv = a.std(ddof=1)/mean*100
    cr3 = np.sort(a)[-3:].sum()/tot*100
    R["ind"][key] = dict(judul=jud, grup=grp, total=tot, mean=mean, lo=a.min(), hi=a.max(),
        br=br, cnt=cnt, cv=cv, cr3=cr3, nol=int((a == 0).sum()), d=d, strip=strip,
        lab=["%s–%s" % (fmt(br[i], d, strip), fmt(br[i+1], d, strip)) for i in range(3)],
        top3=[KEC[i] for i in np.argsort(-a)[:3]], maxkec=KEC[int(np.argmax(a))])
    R["kelas"][key] = cls

jt = [sum(1 for key,*_ in IND if R["kelas"][key][i] == 2) for i in range(14)]
R["jt"] = jt

# ---------------- gambar ----------------
plt.rcParams["font.family"] = ["Liberation Serif", "Times New Roman", "DejaVu Serif"]
g = gpd.read_file("zip://batas_kecamatan_rembang_shp.zip")
g["k"] = g["WADMKC"]
g = g.set_index("k").loc[KEC].reset_index()
from shapely.geometry import MultiPolygon
def bersih(geom, min_area=3e-5):
    if geom.geom_type == "MultiPolygon":
        ps = [p for p in geom.geoms if p.area >= min_area]
        return MultiPolygon(ps) if len(ps) > 1 else ps[0]
    return geom
g["geometry"] = g["geometry"].apply(bersih)
xmin, ymin, xmax, ymax = g.total_bounds
latc = (ymin+ymax)/2
asp = 1/math.cos(math.radians(latc))
BIRU = ["#f7fbff", "#73b3d8", "#08306b"]
COK = ["#a6611a", "#f5f5f5", "#018571"]
EDGE = "#333333"

def panel(ax, key, judul, warna, lfs=7):
    inf = R["ind"][key]
    cols = [warna[c] for c in R["kelas"][key]]
    g.plot(ax=ax, color=cols, edgecolor=EDGE, linewidth=0.45)
    ax.set_aspect(asp); ax.set_axis_off()
    padx = (xmax-xmin)*0.05; pady = (ymax-ymin)*0.06
    ax.set_xlim(xmin-padx, xmax+padx); ax.set_ylim(ymin-pady-0.04*(ymax-ymin), ymax+pady)
    ax.set_title(judul, fontsize=9.5, pad=4)
    # panah utara
    xa = xmax+padx*0.55; ya0 = ymax-(ymax-ymin)*0.28; ya1 = ymax+pady*0.35
    ax.annotate("", xy=(xa, ya1), xytext=(xa, ya0), arrowprops=dict(arrowstyle="-|>", lw=1.4, color="k", mutation_scale=9))
    ax.text(xa, ya1+(ymax-ymin)*0.025, "U", ha="center", va="bottom", fontsize=8, fontweight="bold")
    # skala 10 km
    L = 10/(111.32*math.cos(math.radians(latc)))
    xs = xmin-padx*0.6; ys = ymin-pady*0.55
    ax.plot([xs, xs+L], [ys, ys], color="k", lw=2.2, solid_capstyle="butt")
    for xx in (xs, xs+L): ax.plot([xx, xx], [ys-0.004, ys+0.004], color="k", lw=1.2)
    ax.text(xs+0.004, ys+0.008, "10 km", fontsize=6.5, ha="left", va="bottom")
    hs = [Patch(facecolor=warna[i], edgecolor=EDGE, linewidth=0.6) for i in range(3)]
    ax.legend(hs, inf["lab"], loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=3, frameon=False,
              fontsize=lfs, handlelength=1.3, handleheight=0.9, columnspacing=0.9, handletextpad=0.4)

def fig_set(items, nrow, ncol, fname, figh, ket=False, lfs=7):
    fig = plt.figure(figsize=(6.3, figh), dpi=300)
    gs = fig.add_gridspec(nrow, ncol, left=0.01, right=0.99, top=0.96, bottom=0.04, hspace=0.35, wspace=0.05)
    for i, (key, jud, warna) in enumerate(items):
        ax = fig.add_subplot(gs[i//ncol, i % ncol]); panel(ax, key, jud, warna, lfs)
    if ket:
        i = len(items); ax = fig.add_subplot(gs[i//ncol, i % ncol]); ax.set_axis_off()
        ax.text(0.5, 0.78, "Keterangan warna", ha="center", va="center", fontsize=9.5, transform=ax.transAxes)
        for j, t in enumerate(["Kelas rendah", "Kelas sedang", "Kelas tinggi"]):
            y = 0.58-j*0.16
            ax.add_patch(plt.Rectangle((0.2, y-0.05), 0.14, 0.1, transform=ax.transAxes, facecolor=COK[j], edgecolor=EDGE, lw=0.6))
            ax.text(0.39, y, t, transform=ax.transAxes, va="center", fontsize=8.5)
    fig.savefig(fname, dpi=300, facecolor="white"); plt.close(fig)

hur = "abcdefgh"
t_items = [(k, "(%s) %s" % (hur[i], j), BIRU) for i, (k, j, gr, *_) in enumerate([x for x in IND if x[2] == "tenaga"])]
f_items = [(k, "(%s) %s" % (hur[i], j), COK) for i, (k, j, gr, *_) in enumerate([x for x in IND if x[2] == "fasilitas"])]
fig_set(t_items, 2, 2, "Gambar_1_peta_tenaga_kesehatan.png", 5.0)
fig_set(f_items, 2, 3, "Gambar_2_peta_fasilitas_kesehatan.png", 4.3, ket=True, lfs=6)

# gambar 3
order = sorted(range(14), key=lambda i: (-jt[i], i))
fig, ax = plt.subplots(figsize=(6.3, 2.9), dpi=300)
xs = np.arange(14); vals = [jt[i] for i in order]
ax.bar(xs, vals, color="#2171b5", edgecolor="#08306b", linewidth=0.5, width=0.8, zorder=3)
for x, v in zip(xs, vals): ax.text(x, v+0.12, str(v), ha="center", va="bottom", fontsize=8)
ax.set_xticks(xs); ax.set_xticklabels([KEC[i] for i in order], rotation=55, ha="right", rotation_mode="anchor", fontsize=8)
ax.set_ylabel("Jumlah indikator kelas tinggi", fontsize=8.5)
ax.set_ylim(0, max(vals)+1); ax.set_yticks(range(0, max(vals)+2))
ax.tick_params(axis="y", labelsize=8)
ax.grid(axis="y", color="#e8e8e8", lw=0.8, zorder=0)
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig("Gambar_3_indikator_kelas_tinggi.png", dpi=300, facecolor="white"); plt.close(fig)

json.dump(R, open("hasil_analisis.json", "w"), ensure_ascii=False, indent=1, default=float)
for key, *_ in IND:
    i = R["ind"][key]
    print("%-8s tot=%5.0f mean=%6.2f %s-%s CV=%5.1f CR3=%5.1f nol=%d cnt=%s lab=%s" % (key, i["total"], i["mean"], i["lo"], i["hi"], i["cv"], i["cr3"], i["nol"], i["cnt"], i["lab"]))
print("JT:", dict(zip(KEC, jt)))
