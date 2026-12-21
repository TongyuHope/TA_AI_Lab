"""Generate Lesson 01 from engine primitives in a dedicated UE 5.8 editor session."""
import unreal as ue

ROOT = "/Game/TALab/01_VisualDesign"
MAP = ROOT + "/L_ValueStudy"
MATS = ROOT + "/Materials"
TONES = {"Ink": 0.015, "Ash": 0.20, "Chalk": 1.25}
assets = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
mel = ue.MaterialEditingLibrary
tools = ue.AssetToolsHelpers.get_asset_tools()


def require(item, name):
    if not item:
        raise RuntimeError("Cannot create or verify " + name)
    return item


def make_palette():
    name = "M_Value"
    path = MATS + "/" + name
    if assets.does_asset_exist(path):
        parent = require(assets.load_asset(path), name)
        require(isinstance(parent, ue.Material) and parent.get_editor_property("shading_model")
                == ue.MaterialShadingModel.MSM_UNLIT, name)
    else:
        parent = require(tools.create_asset(name, MATS, ue.Material, ue.MaterialFactoryNew()), name)
        parent.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_UNLIT)
        node = mel.create_material_expression(parent, ue.MaterialExpressionScalarParameter, -380, 80)
        node.set_editor_property("parameter_name", "Value")
        node.set_editor_property("default_value", TONES["Ash"])
        node.set_editor_property("slider_max", 2.0)
        require(mel.connect_material_property(node, "", ue.MaterialProperty.MP_EMISSIVE_COLOR), name)
        mel.recompile_material(parent)
        require(assets.save_loaded_asset(parent, False), name)

    palette = {}
    for tone, value in TONES.items():
        name = "MI_" + tone
        path = MATS + "/" + name
        if assets.does_asset_exist(path):
            mi = require(assets.load_asset(path), name)
        else:
            mi = require(tools.create_asset(name, MATS, ue.MaterialInstanceConstant,
                                             ue.MaterialInstanceConstantFactoryNew()), name)
            mel.set_material_instance_parent(mi, parent)
            mel.set_material_instance_scalar_parameter_value(mi, "Value", value)
            mel.update_material_instance(mi)
            require(assets.save_loaded_asset(mi, False), name)
        require(mi.get_editor_property("parent") == parent and
                abs(mel.get_material_instance_scalar_parameter_value(mi, "Value") - value) < 1e-5,
                name + " (existing material left intact)")
        palette[tone] = mi
    return palette


def setup_camera():
    origin = ue.Vector(0, 0, 600)
    camera = actors.spawn_actor_from_class(ue.CameraActor, origin)
    camera.set_actor_label("Camera_Study")
    camera.set_editor_property("auto_activate_for_player", ue.AutoReceiveInput.PLAYER0)
    lens = camera.get_component_by_class(ue.CameraComponent)
    lens.set_editor_property("field_of_view", 90.)
    lens.set_editor_property("aspect_ratio", 16. / 9.)
    lens.set_editor_property("constrain_aspect_ratio", True)
    start = actors.spawn_actor_from_class(ue.PlayerStart, ue.Vector(-400, 0, 600))
    start.set_actor_label("Study_Start")
    volume = actors.spawn_actor_from_class(ue.PostProcessVolume, ue.Vector(-900, 0, 600))
    volume.set_actor_label("Study_Exposure")
    volume.set_editor_property("unbound", True)
    settings = volume.get_editor_property("settings")
    for k, v in [
        ("auto_exposure_method", ue.AutoExposureMethod.AEM_MANUAL),
        ("auto_exposure_apply_physical_camera_exposure", False),
        ("auto_exposure_bias", 0.), ("bloom_intensity", 0.),
        ("vignette_intensity", 0.), ("motion_blur_amount", 0.),
    ]:
        settings.set_editor_property("override_" + k, True)
        settings.set_editor_property(k, v)
    volume.set_editor_property("settings", settings)
    levels.set_level_viewport_camera_info(origin, ue.Rotator(), "None")


def compose(palette):
    # Image-plane units in a 1600 x 900 frame. With a 90 degree horizontal FOV,
    # x = 800 * s puts a form of width w * s back at width w on the image.
    meshes = {k: require(ue.load_asset("/Engine/BasicShapes/" + k), k)
              for k in ("Cube", "Cone", "Sphere", "Cylinder")}
    names = set()

    def form(group, name, x, y, w, h, s, tone="Ink", angle=0, shape="Cube"):
        require(name not in names, name)
        names.add(name)
        scale = ue.Vector(2., w, h) * (s / 100.)
        rot = ue.Rotator(roll=angle, pitch=0., yaw=0.)
        if shape == "Cylinder":  # Sun disc faces the camera
            rot = ue.Rotator(roll=0., pitch=90., yaw=0.)
            scale = ue.Vector(h, w, 2.) * (s / 100.)
        pos = ue.Vector(800 * s, (x - 800) * s, 600 + (450 - y) * s)
        a = require(actors.spawn_actor_from_object(meshes[shape], pos, rot), name)
        a.set_actor_label(name)
        a.set_folder_path("ValueStudy/" + group)
        a.set_actor_scale3d(scale)
        a.static_mesh_component.set_material(0, palette[tone])
        a.static_mesh_component.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
        a.static_mesh_component.set_editor_property("cast_shadow", False)

    def pine(name, x, foot, height, s, tone="Ink"):
        def tree(suffix, y, w, h, shape):
            form("Pines", name + suffix, x, foot - height*y, w*height, h*height, s,
                 tone, shape=shape)
        tree("_Trunk", .31, .026, .62, "Cube")
        for j, (y, w, h) in enumerate([(.39, .35, .45), (.56, .29, .42),
                                       (.70, .215, .36), (.84, .146, .32)]):
            tree("_Crown" + str(j), y, w, h, "Cone")

    form("Distance", "Sky", 800, 450, 2600, 1900, 5, "Ash")
    form("Distance", "Sun", 513, 531, 238, 238, 4.6, "Chalk", shape="Cylinder")
    # Cliff silhouettes are made of overlapping blocks. The narrow cuts let the sky through.
    form("Cliffs", "Wall_Right", 1355, 460, 865, 622, 3.85)
    form("Cliffs", "Buttress", 939, 523, 148, 513, 3.8, angle=8)
    form("Cliffs", "Foot", 951, 682, 304, 182, 3.76, angle=-18)
    form("Cliffs", "Upper_Rim", 1510, 172, 473, 304, 3.71, angle=-22)
    form("Cliffs", "Rim", 1294, 151, 226, 78, 3.69, angle=-5)
    form("Cliffs", "Wall_Left", 24, 381, 406, 880, 3.7, angle=11)
    form("Cliffs", "Left_Spur", 216, 391, 110, 255, 3.65, angle=-10)
    form("Cliffs", "Fissure", 1289, 610, 142, 395, 3.54, "Ash", 6)
    form("Cliffs", "Flank", 1537, 494, 484, 770, 3.52, "Ash", 13)
    form("Cliffs", "Notch", 923, 245, 35, 205, 3.47, "Ash", -6)
    for i, (x, foot, height) in enumerate([(941, 167, 60), (977, 159, 109), (999, 152, 53),
                                            (1197, 147, 68), (1221, 141, 103), (1268, 132, 39)]):
        pine("Ridge_" + str(i), x, foot, height, 3.41)

    form("Water", "Fall_Main", 1087, 436, 113, 575, 3.25, "Chalk")
    form("Water", "Fall_Side", 1165, 436, 16, 575, 3.23, "Ash")
    form("Water", "Fall_Thread", 1011, 436, 6, 575, 3.21, "Ash")
    form("Water", "Pool", 800, 860, 2400, 290, 3, "Ash")
    for i, (x, y, width, height, tone) in enumerate([
        (1052, 718, 336, 7, "Chalk"), (1116, 732, 197, 3, "Chalk"),
        (1042, 747, 85, 4, "Chalk"), (1086, 758, 113, 2, "Chalk"),
        (874, 738, 143, 3, "Ink"), (1237, 771, 263, 4, "Ink"),
        (881, 823, 141, 3, "Ink"), (987, 806, 323, 4, "Ink"),
        (787, 835, 210, 5, "Ink"), (570, 772, 186, 3, "Chalk"),
        (1108, 792, 53, 2, "Chalk"), (985, 873, 66, 3, "Chalk")
    ]):
        form("Water", "Ripple_%02d" % i, x, y, width, height, 2.92, tone)

    form("Foreground", "Bank_Right", 1580, 782, 656, 250, 2.7, angle=-13)
    form("Foreground", "Bank_Rim", 1502, 826, 582, 92, 2.64, angle=14)
    form("Foreground", "Bank_Step", 1286, 782, 188, 31, 2.6)
    pine("Far", 1306, 734, 232, 2.5)
    pine("Tall", 1480, 702, 530, 2.41)
    pine("Near", 1566, 705, 306, 2.25)
    form("Foreground", "Platform", 235, 661, 746, 68, 1.9)
    form("Foreground", "Overhang", 254, 719, 664, 91, 1.86, angle=-8)
    form("Foreground", "Base", 116, 862, 683, 339, 1.8, angle=10)
    form("Foreground", "Slope", 89, 559, 521, 170, 1.78, angle=24)
    form("Foreground", "Stone", 345, 623, 86, 34, 1.71, angle=-7)
    pine("Left", 315, 626, 295, 1.62)
    pine("Left_Young", 368, 634, 110, 1.57)
    form("Foreground", "Boulder", 529, 881, 405, 112, 1.45, angle=16)

    # A small figure in a conical hat, seen in silhouette on the ledge.
    def traveler(name, x, y, w, h, angle=0, shape="Cube"):
        form("Traveler", "Traveler_" + name, x, y, w, h, 1.25, "Ink", angle, shape)
    traveler("Leg_L", 492, 608, 7, 41, 10)
    traveler("Leg_R", 508, 608, 7, 41, -6)
    traveler("Cloak", 499, 578, 39, 58, 3, "Cone")
    traveler("Torso", 500, 577, 20, 35, 4)
    traveler("Head", 502, 549, 16, 19, 0, "Sphere")
    traveler("Hat", 502, 537, 44, 16, 1, "Cone")
    traveler("Arm", 516, 572, 24, 6, 22)
    traveler("Staff", 525, 588, 3, 80, 6)
    traveler("Scarf", 483, 561, 28, 5, -12)
    traveler("Ribbon", 459, 562, 24, 4, 9)
    return len(names)


def main():
    if assets.does_asset_exist(MAP):
        ue.log("VS_EXISTS " + MAP)
        return
    palette = make_palette()
    require(levels.new_level(MAP), MAP)
    setup_camera()
    count = compose(palette)
    actors.set_selected_level_actors([])
    require(levels.save_current_level(), "save " + MAP)
    ue.log(f"VS_CREATED {MAP} with {count} meshes")


if __name__ == "__main__":
    main()
