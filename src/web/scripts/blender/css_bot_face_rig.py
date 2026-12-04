# CSS Bot – Gesichtsanimation (Augen + Mund) in Blender
# Importiert das Meshy-Modell, reduziert Polygone, legt Shape Keys
# (mouthOpen, mouthClose, eyeBlink) und Animationen (Talk, Blink) an,
# speichert eine .blend und exportiert eine GLB ins basel-css-Frontend.
import bpy, numpy as np, random, os, traceback, time
LOG = "/Users/josipjukic/Downloads/css_bot_face_rig.log"
open(LOG, "w").write("")
def log(msg):
    with open(LOG, "a") as f: f.write(time.strftime("%H:%M:%S ") + str(msg) + "\n")
    print(msg)

SRC = "/Users/josipjukic/Downloads/Meshy_AI_css_bot_head_hq_3d_20261204_image-to-3d-texture.glb"
# Roh-Export nach models-source (nicht public): danach `npm run optimize:model`
OUT_GLB = "/Users/josipjukic/basel-css/src/web/models-source/CloudAssistant_talking.glb"
OUT_BLEND = "/Users/josipjukic/Downloads/css_bot_face_rig.blend"
DECIMATE_RATIO = 0.4
FPS = 30

# ---------- Szene leeren + importieren ----------
def main():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
    bpy.context.scene.render.fps = FPS
    log("Import startet"); bpy.ops.import_scene.gltf(filepath=SRC); log("Import fertig")
    obj = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
    obj.name = "CloudAssistant"; obj.data.name = "CloudAssistant"
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)

    # ---------- Polygone reduzieren (Web-Grösse) ----------
    for m in list(obj.modifiers): obj.modifiers.remove(m)
    if obj.data.shape_keys: obj.shape_key_clear()
    log("Vertices vor Reduktion: %d" % len(obj.data.vertices))
    mod = obj.modifiers.new("Decimate", 'DECIMATE')
    mod.ratio = DECIMATE_RATIO
    mod.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    new_me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    obj.modifiers.remove(mod)
    old = obj.data; obj.data = new_me; bpy.data.meshes.remove(old)
    log("Vertices nach Reduktion: %d" % len(obj.data.vertices))
    for p in obj.data.polygons: p.use_smooth = True

    # ---------- Gesichtsformen berechnen (glTF-Koordinaten: +Z = vorne, +Y = oben) ----------
    me = obj.data
    n = len(me.vertices)
    co = np.empty(n * 3, np.float64); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    mw = np.array(obj.matrix_world)
    W = co @ mw[:3, :3].T + mw[:3, 3]
    G = np.stack([W[:, 0], W[:, 2], -W[:, 1]], 1)   # Blender -> glTF

    def ss(e0, e1, x):
        t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
    def wreg(P, cx, cy, rx, ry, fx, fy):
        wx = 1 - ss(rx, rx + fx, np.abs(P[:, 0] - cx)); wy = 1 - ss(ry, ry + fy, np.abs(P[:, 1] - cy))
        return wx * wy * ss(0.45, 0.52, P[:, 2])
    def scale_y(P, w, cy, s, sx=1.0, cx=0.0):
        d = np.zeros_like(P)
        d[:, 1] = w * (s - 1) * (P[:, 1] - cy); d[:, 0] = w * (sx - 1) * (P[:, 0] - cx)
        return d

    D = {}
    eb = np.zeros_like(G)
    for ex in (-0.325, 0.33):
        eb += scale_y(G, wreg(G, ex, 0.18, 0.19, 0.105, 0.06, 0.07), 0.185, 0.1)
    D["eyeBlink"] = eb
    wm = wreg(G, -0.005, -0.04, 0.165, 0.055, 0.08, 0.06)
    wm2 = wreg(G, -0.005, -0.06, 0.165, 0.075, 0.08, 0.12) * (1 - ss(0.0, 0.05, G[:, 1]))
    D["mouthOpen"] = scale_y(G, wm2, 0.0, 2.1, 1.06, -0.005)
    D["mouthClose"] = scale_y(G, wm, -0.035, 0.35, 0.85, -0.005)

    inv = np.linalg.inv(mw[:3, :3])
    obj.shape_key_add(name="Basis", from_mix=False)
    for name in ["mouthOpen", "mouthClose", "eyeBlink"]:
        g = D[name]
        dw = np.stack([g[:, 0], -g[:, 2], g[:, 1]], 1)      # glTF -> Blender
        dl = dw @ inv.T
        kb = obj.shape_key_add(name=name, from_mix=False)
        kb.slider_min, kb.slider_max = 0.0, 1.0
        kb.data.foreach_set("co", (co + dl).astype(np.float32).ravel())
        log(" %s %d" % (name, 0)) if False else None
    print(name, int((np.abs(dl).sum(1) > 1e-7).sum()), "Vertices bewegt")

    # ---------- Animationen ----------
    sk = me.shape_keys
    sk.animation_data_create()
    def make_action(name, keys):
        act = bpy.data.actions.new(name)
        sk.animation_data.action = act
        for frame, vals in keys:
            for kname, v in vals.items():
                kb = sk.key_blocks[kname]; kb.value = v
                kb.keyframe_insert("value", frame=frame)
        for fc in getattr(act, "fcurves", []):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        sk.animation_data.action = None
        tr = sk.animation_data.nla_tracks.new(); tr.name = name
        tr.strips.new(name, int(keys[0][0]), act)
        return act

    rng = random.Random(7)
    talk = [(0, {"mouthOpen": 0, "mouthClose": 0})]
    t = 0.15
    while t < 3.6:
        if rng.random() < 0.12:
            t += 0.35; talk.append((round(t * FPS), {"mouthOpen": 0, "mouthClose": 0})); continue
        talk.append((round(t * FPS), {"mouthOpen": rng.uniform(0.45, 1.0), "mouthClose": 0}))
        t += rng.uniform(0.11, 0.2)
        talk.append((round(t * FPS), {"mouthOpen": 0, "mouthClose": rng.uniform(0.2, 0.7)}))
        t += rng.uniform(0.08, 0.14)
    talk.append((4 * FPS, {"mouthOpen": 0, "mouthClose": 0}))
    dedup = {}
    for f, v in talk: dedup[f] = v
    make_action("Talk", sorted(dedup.items()))
    make_action("Blink", [(0, {"eyeBlink": 0}), (3, {"eyeBlink": 1}), (5, {"eyeBlink": 1}), (9, {"eyeBlink": 0})])
    for kb in sk.key_blocks[1:]: kb.value = 0
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 0, 4 * FPS

    # ---------- Texturen verkleinern ----------
    for img in bpy.data.images:
        if img.size[0] > 2048 or img.size[1] > 2048:
            img.scale(2048, 2048)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

    # ---------- Export ----------
    os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
    kw = dict(filepath=OUT_GLB, export_format='GLB', use_selection=False,
              export_morph=True, export_morph_normal=False, export_animations=True,
              export_animation_mode='NLA_TRACKS', export_try_sparse_sk=True,
              export_image_format='JPEG', export_force_sampling=False,
              export_yup=True, export_apply=False)
    while True:
        try:
            bpy.ops.export_scene.gltf(**kw); break
        except TypeError as e:
            bad = [k for k in list(kw) if k in str(e)]
            if not bad: raise
            print("Option nicht unterstützt, entfernt:", bad)
            for k in bad: kw.pop(k)
    log("FERTIG: %s %.1f MB" % (OUT_GLB, os.path.getsize(OUT_GLB)/1e6)); print("FERTIG:", OUT_GLB, round(os.path.getsize(OUT_GLB) / 1e6, 1), "MB")

try:
    main(); log("OK")
except Exception:
    log("FEHLER:\n" + traceback.format_exc())
