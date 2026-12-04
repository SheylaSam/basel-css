# CSS Bot (schwebender Kopf) – Blender-Aufbereitung für das Web-Frontend
# - Import des Meshy-Modells
# - Basisfarb-Textur ohne gemalten Mund (der Mund wird im Frontend als
#   Display-Pixel gezeichnet, keine Geometrie-Verformung)
# - Metallic/Roughness: weisse Schale matt (Rauheit >= 0.55) gegen glänzende Stirn
# - Polygonreduktion, Texturen auf 2048, GLB-Export ins basel-css-Frontend
import bpy, os, time, traceback

D = "/Users/josipjukic/Downloads/"
SRC = D + "Meshy_AI_css_bot_floating_head_3d_20261204_image-to-3d-texture.glb"
BASE_IMG = D + "css_bot_float_basecolor_nomouth.jpg"
MR_IMG = D + "css_bot_float_mr_matte.png"
OUT_GLB = "/Users/josipjukic/basel-css/src/web/public/models/CloudAssistant_talking.web.glb"
OUT_BLEND = D + "css_bot_display_mouth.blend"
DECIMATE_RATIO = 0.4
LOG = D + "css_bot_display_mouth.log"
open(LOG, "w").write("")

def log(msg):
    with open(LOG, "a") as f:
        f.write(time.strftime("%H:%M:%S ") + str(msg) + "\n")
    print(msg)

def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    log("Import startet")
    bpy.ops.import_scene.gltf(filepath=SRC)
    obj = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
    obj.name = "CSSBot"
    log("Vertices vor Reduktion: %d" % len(obj.data.vertices))

    # Polygone reduzieren (ohne Operator, robust aus der Konsole)
    mod = obj.modifiers.new("Decimate", 'DECIMATE')
    mod.ratio = DECIMATE_RATIO
    mod.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    new_me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    obj.modifiers.remove(mod)
    old = obj.data
    obj.data = new_me
    bpy.data.meshes.remove(old)
    obj.data.name = "CSSBot"
    for p in obj.data.polygons:
        p.use_smooth = True
    log("Vertices nach Reduktion: %d" % len(obj.data.vertices))

    # Texturen tauschen
    mat = obj.active_material
    nodes = mat.node_tree.nodes
    bsdf = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    def upstream_image(socket):
        stack = [socket]
        while stack:
            s = stack.pop()
            for link in s.links:
                n = link.from_node
                if n.type == 'TEX_IMAGE':
                    return n
                stack.extend(i for i in n.inputs if i.is_linked)
        return None
    base_node = upstream_image(bsdf.inputs["Base Color"])
    mr_node = upstream_image(bsdf.inputs["Roughness"])
    base_node.image = bpy.data.images.load(BASE_IMG)
    base_node.image.colorspace_settings.name = 'sRGB'
    mr_node.image = bpy.data.images.load(MR_IMG)
    mr_node.image.colorspace_settings.name = 'Non-Color'
    for img in (base_node.image, mr_node.image):
        img.pack()
    log("Texturen getauscht: %s / %s" % (base_node.image.name, mr_node.image.name))

    for img in bpy.data.images:
        if img.size[0] > 2048 or img.size[1] > 2048:
            img.scale(2048, 2048)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

    kw = dict(filepath=OUT_GLB, export_format='GLB', use_selection=False,
              export_animations=False, export_morph=False,
              export_image_format='JPEG', export_yup=True, export_apply=False)
    while True:
        try:
            bpy.ops.export_scene.gltf(**kw)
            break
        except TypeError as e:
            bad = [k for k in list(kw) if k in str(e)]
            if not bad:
                raise
            for k in bad:
                kw.pop(k)
    log("FERTIG: %s %.1f MB" % (OUT_GLB, os.path.getsize(OUT_GLB) / 1e6))

try:
    main()
    log("OK")
except Exception:
    log("FEHLER:\n" + traceback.format_exc())
