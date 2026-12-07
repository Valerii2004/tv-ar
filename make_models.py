"""Generate 1:1 TV GLB models (stdlib only). Front faces +Z, units = meters."""
import json, struct, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")

def box(x0, x1, y0, y1, z0, z1):
    # 6 faces, 4 verts each, with normals
    P, N, I = [], [], []
    faces = [((0,0,1),  [(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]),
             ((0,0,-1), [(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)]),
             ((1,0,0),  [(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)]),
             ((-1,0,0), [(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)]),
             ((0,1,0),  [(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)]),
             ((0,-1,0), [(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)])]
    for n, vs in faces:
        b = len(P)
        P += vs; N += [n]*4
        I += [b, b+1, b+2, b, b+2, b+3]
    return P, N, I

def glb(path, parts):
    # parts: list of (P, N, I, rgba, rough)
    bin_ = b""; views = []; accs = []; meshes_prims = []; mats = []
    def add(data, target):
        nonlocal bin_
        while len(bin_) % 4: bin_ += b"\0"
        off = len(bin_); bin_ += data
        views.append({"buffer": 0, "byteOffset": off, "byteLength": len(data), "target": target})
        return len(views) - 1
    for P, N, I, rgba, rough in parts:
        pv = add(b"".join(struct.pack("<3f", *p) for p in P), 34962)
        nv = add(b"".join(struct.pack("<3f", *n) for n in N), 34962)
        iv = add(b"".join(struct.pack("<H", i) for i in I), 34963)
        xs = [p[0] for p in P]; ys = [p[1] for p in P]; zs = [p[2] for p in P]
        accs.append({"bufferView": pv, "componentType": 5126, "count": len(P), "type": "VEC3",
                     "min": [min(xs), min(ys), min(zs)], "max": [max(xs), max(ys), max(zs)]})
        accs.append({"bufferView": nv, "componentType": 5126, "count": len(N), "type": "VEC3"})
        accs.append({"bufferView": iv, "componentType": 5123, "count": len(I), "type": "SCALAR"})
        mats.append({"pbrMetallicRoughness": {"baseColorFactor": rgba, "metallicFactor": 0.0, "roughnessFactor": rough}})
        a = len(accs)
        meshes_prims.append({"attributes": {"POSITION": a-3, "NORMAL": a-2}, "indices": a-1, "material": len(mats)-1})
    while len(bin_) % 4: bin_ += b"\0"
    gltf = {"asset": {"version": "2.0", "generator": "tv-ar make_models.py"},
            "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": "TV"}],
            "meshes": [{"primitives": meshes_prims}], "materials": mats, "accessors": accs,
            "bufferViews": views, "buffers": [{"byteLength": len(bin_)}]}
    js = json.dumps(gltf, separators=(",", ":")).encode()
    while len(js) % 4: js += b" "
    total = 12 + 8 + len(js) + 8 + len(bin_)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, total))
        f.write(struct.pack("<I4s", len(js), b"JSON")); f.write(js)
        f.write(struct.pack("<I4s", len(bin_), b"BIN\0")); f.write(bin_)

def tv(name, W, H, D, bezel, frame_rgba):
    w, h, d = W/2, H/2, D/2
    body = box(-w, w, -h, h, -d, d)
    screen = box(-w+bezel, w-bezel, -h+bezel, h-bezel, d, d+0.002)
    glb(os.path.join(OUT, name + ".glb"),
        [(*body, frame_rgba, 0.6), (*screen, [0.02, 0.02, 0.025, 1], 0.25)])

os.makedirs(OUT, exist_ok=True)
specs = {}
for inch in (43, 50, 55, 65, 75, 85):
    W = inch*0.8716*0.0254 + 0.01; H = inch*0.4903*0.0254 + 0.01
    tv(f"tv{inch}", W, H, 0.03, 0.006, [0.08, 0.08, 0.09, 1]); specs[f"tv{inch}"] = (W, H)
for inch, W, H in ((55, 1.238, 0.710), (65, 1.452, 0.832)):
    tv(f"frame{inch}", W, H, 0.025, 0.035, [0.92, 0.91, 0.88, 1]); specs[f"frame{inch}"] = (W, H)
for k, (W, H) in specs.items(): print(k, round(W*100, 1), "x", round(H*100, 1), "cm")
