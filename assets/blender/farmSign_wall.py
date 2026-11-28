# Farm Icon Color - wall farm sign (Blender 4.x / 5.x)
#
# Large sign mounted on a building wall. Same style as the ground sign
# (wooden planks, black plate, logo, farm-coloured name band, LED light bar).
# Origin = wall surface, bottom centre of the sign; the wall is the plane y = 0,
# the sign comes out towards -Y. Run:
#   blender --background --python farmSign_wall.py -- <outputDir> [render] [logo.png]
# Reuses the helpers of farmSign_ground.py (same folder). Everything is generated
# by code: no external asset, no AI image.

import math
import os
import sys

import bpy
from mathutils import Euler, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import farmSign_ground as base  # noqa: E402

OUT_DIR, DO_RENDER, LOGO_PNG = base.OUT_DIR, base.DO_RENDER, base.LOGO_PNG

# ------------------------------------------------------------------ dims (m) ---
BOARD_W, BOARD_H = 3.00, 1.80
STANDOFF = 0.06              # gap between the wall and the back of the board
PLANKS, PLANK_GAP, PLANK_T = 8, 0.006, 0.035
BOARD_BACK = -STANDOFF
BOARD_FRONT = BOARD_BACK - PLANK_T
PLATE_W, PLATE_BOTTOM, PLATE_TOP, PLATE_T = 2.70, 0.13, 1.67, 0.006
LOGO_SIZE, LOGO_CENTER_Z = 1.05, 1.06
BAND_W, BAND_BOTTOM, BAND_TOP = 2.40, 0.22, 0.46
BAR_LEN = 2.40
PREVIEW_HEIGHT = 2.6         # mounting height used for the preview only


def build():
    b = base
    m = {
        "steel": b.material("galvanizedSteel", (0.55, 0.57, 0.58, 1), metallic=1.0, roughness=0.38),
        "darkSteel": b.material("darkSteel", (0.05, 0.05, 0.055, 1), metallic=0.8, roughness=0.45),
        "wood": b.wood_material(),
        "plate": b.material("signPlate", (0.025, 0.027, 0.03, 1), metallic=0.3, roughness=0.35),
        "farm": b.material("farmColour", b.FARM_COLOUR, roughness=0.4),
        "white": b.material("nameText", (0.95, 0.95, 0.95, 1), roughness=0.4),
        "glass": b.material("bulb", (1.0, 0.92, 0.75, 1), roughness=0.1,
                            emission=(1.0, 0.85, 0.6, 1), strength=30.0),
        "collision": b.material("collision", (1, 0, 0, 1)),
    }
    logo_mat = b.logo_material(LOGO_PNG)

    root = b.empty("farmSignWall")
    visuals = b.empty("visuals", root)

    # Wall fixings: 2 vertical steel battens on 4 stand-off brackets.
    for bx in (-1.05, 1.05):
        b.box("batten", (0.06, 0.03, BOARD_H - 0.2), (bx, -0.045, BOARD_H / 2), visuals, m["darkSteel"], bevel=0.004)
        for bz in (0.25, BOARD_H - 0.25):
            b.box("bracket", (0.10, 0.03, 0.10), (bx, -0.015, bz), visuals, m["darkSteel"], bevel=0.004)
            for sx in (-0.03, 0.03):
                b.cylinder("wallBolt", 0.008, 0.012, (bx + sx, -0.031, bz + 0.03), visuals, m["steel"], verts=6,
                           rotation=(math.radians(90), 0, 0))

    # Planks.
    plank_h = (BOARD_H - (PLANKS - 1) * PLANK_GAP) / PLANKS
    for i in range(PLANKS):
        z = plank_h / 2 + i * (plank_h + PLANK_GAP)
        b.box("plank", (BOARD_W, PLANK_T, plank_h), (0, BOARD_BACK - PLANK_T / 2, z), visuals, m["wood"], bevel=0.004)

    # Top cap and bottom trim, both touching the wall.
    cap_depth = STANDOFF + PLANK_T + 0.06
    b.box("topCap", (BOARD_W + 0.14, cap_depth, 0.06), (0, -cap_depth / 2, BOARD_H + 0.03), visuals, m["wood"], bevel=0.008)
    trim_depth = STANDOFF + PLANK_T + 0.025
    b.box("bottomTrim", (BOARD_W + 0.06, trim_depth, 0.04), (0, -trim_depth / 2, -0.02), visuals, m["wood"], bevel=0.005)

    # Plate, screws, name band, logo.
    plate = b.box("signPlate", (PLATE_W, PLATE_T, PLATE_TOP - PLATE_BOTTOM),
                  (0, BOARD_FRONT - PLATE_T / 2, (PLATE_TOP + PLATE_BOTTOM) / 2), visuals, m["plate"])
    mod = plate.modifiers.new("round", "BEVEL")
    mod.width, mod.segments, mod.limit_method = 0.04, 6, "ANGLE"
    b.apply_modifiers(plate)
    front = BOARD_FRONT - PLATE_T
    for sx in (-PLATE_W / 2 + 0.05, 0, PLATE_W / 2 - 0.05):
        for sz in (PLATE_BOTTOM + 0.05, PLATE_TOP - 0.05):
            b.cylinder("screw", 0.01, 0.004, (sx, front - 0.002, sz), visuals, m["steel"], verts=8,
                       rotation=(math.radians(90), 0, 0))
    band_z = (BAND_TOP + BAND_BOTTOM) / 2
    b.plane("nameBand", BAND_W, BAND_TOP - BAND_BOTTOM, (0, front - 0.001, band_z), visuals, m["farm"], rounded=0.03)
    b.plane("nameText", 2.25, 0.16, (0, front - 0.0015, band_z), visuals, m["white"]).hide_render = True
    b.plane("logo", LOGO_SIZE, LOGO_SIZE, (0, front - 0.001, LOGO_CENTER_Z), visuals, logo_mat)

    text = bpy.data.curves.new("namePreview", "FONT")
    text.body = "MA FERME"
    text.align_x, text.align_y = "CENTER", "CENTER"
    text.size = 0.15
    bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    if os.path.exists(bold):
        text.font = bpy.data.fonts.load(bold)
    text_obj = b.link(bpy.data.objects.new("namePreview", text), visuals)
    text_obj.location = (0, front - 0.0018, band_z)
    text_obj.rotation_euler = (math.radians(90), 0, 0)
    text.materials.append(m["white"])

    # LED light bar on two short arms fixed to the wall above the sign.
    lights = b.empty("lights", root)
    arm_z = BOARD_H + 0.16
    for ax in (-0.75, 0.75):
        b.box("lampWallPlate", (0.08, 0.012, 0.12), (ax, -0.006, arm_z), visuals, m["darkSteel"], bevel=0.003)
        arm = b.box("lampArm", (0.025, 0.40, 0.025), (ax, -0.20, arm_z + 0.02), visuals, m["darkSteel"], bevel=0.003)
        arm.rotation_euler = (math.radians(-6), 0, 0)
    bar_pos = Vector((0, -0.42, arm_z + 0.045))
    target = Vector((0, BOARD_FRONT, (PLATE_TOP + PLATE_BOTTOM) / 2 - 0.1))
    direction = (target - bar_pos).normalized()
    rot = Euler((math.atan2(direction.y, -direction.z), 0, 0))
    bar = b.empty("lightBar", visuals)
    bar.location = bar_pos
    bar.rotation_euler = rot
    b.box("lightBarBody", (BAR_LEN, 0.06, 0.034), (0, 0, 0), bar, m["darkSteel"], bevel=0.008, segments=3)
    for side in (-1, 1):
        b.box("lightBarEnd", (0.012, 0.065, 0.038), (side * (BAR_LEN / 2 + 0.006), 0, 0), bar, m["darkSteel"], bevel=0.003)
    b.plane("ledStrip", BAR_LEN - 0.06, 0.024, (0, 0, -0.0175), bar, m["glass"]).rotation_euler = (math.radians(-90), 0, 0)

    for index, lx in enumerate((-0.8, 0.0, 0.8), start=1):
        light_data = bpy.data.lights.new("lightSpot%d" % index, "SPOT")
        light_data.energy = 0.0
        light_data.spot_size = math.radians(110)
        light = b.link(bpy.data.objects.new("lightSpot%d" % index, light_data), lights)
        light.location = bar_pos + Vector((lx, 0, 0)) + direction * 0.03
        light.rotation_euler = rot
    area_data = bpy.data.lights.new("preview_ledArea", "AREA")
    area_data.shape = "RECTANGLE"
    area_data.size, area_data.size_y = BAR_LEN - 0.06, 0.024
    area_data.energy = 320.0
    area_data.color = (1.0, 0.93, 0.82)
    area = b.link(bpy.data.objects.new("preview_ledArea", area_data), lights)
    area.location = bar_pos + direction * 0.02
    area.rotation_euler = rot

    # Collision: thin box against the wall.
    col = b.box("collision", (BOARD_W + 0.2, 0.5, BOARD_H + 0.35), (0, -0.25, (BOARD_H + 0.35) / 2 - 0.03),
                root, m["collision"])
    col.hide_render = True
    col.display_type = "WIRE"
    return root


def add_preview_wall(root):
    """Corrugated barn wall + ground, preview only."""
    root.location = (0, 0, PREVIEW_HEIGHT)
    mesh = bpy.data.meshes.new("preview_wall")
    verts, faces, step, waves = [], [], 0.04, 200
    for i in range(waves + 1):
        x = -4 + i * step
        y = 0.012 * math.sin(i * math.pi / 2)
        verts += [(x, y + 0.0, 0), (x, y, 6)]
        if i:
            faces.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
    mesh.from_pydata(verts, [], faces)
    for p in mesh.polygons:
        p.use_smooth = True
    wall = base.link(bpy.data.objects.new("preview_wallObj", mesh))
    wall.location.y = 0.012
    mesh.materials.append(base.material("preview_wallMat", (0.45, 0.08, 0.06, 1), metallic=0.6, roughness=0.5))


if __name__ == "__main__":
    base.reset_scene()
    root = build()
    print("FARMSIGN_WALL triangles:", base.triangle_count())
    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(OUT_DIR + "/farmSign_wall.blend"))
    if DO_RENDER:
        add_preview_wall(root)
        ground, cam = base.add_preview_ground_and_camera()
        z = PREVIEW_HEIGHT + BOARD_H / 2
        base.setup_render(night=False)
        base.render(OUT_DIR + "/wall_day_front.png", cam, (1.8, -7.5, z - 0.6), (0, 0, z))
        base.render(OUT_DIR + "/wall_day_side.png", cam, (-4.5, -4.0, z + 0.4), (0, 0, z - 0.2))
        base.setup_render(night=True)
        base.render(OUT_DIR + "/wall_night.png", cam, (1.8, -7.5, z - 0.6), (0, 0, z))
