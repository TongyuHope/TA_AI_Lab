"""Build the initial material experiment in a fresh UE 5.8 editor session."""
import unreal as ue

MATS = "/Game/TALab/Materials"
MAP = "/Game/TALab/Maps/L_MaterialLab"
assets = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
level = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
tools = ue.AssetToolsHelpers.get_asset_tools()
mel = ue.MaterialEditingLibrary


def require(result, message):
    if not result:
        raise RuntimeError(message)
    return result


def create(name, cls, factory):
    if assets.does_asset_exist(f"{MATS}/{name}"):
        raise RuntimeError(f"Refusing to overwrite {name}. Use a fresh clone.")
    return require(tools.create_asset(name, MATS, cls, factory()), name)


def make_surface():
    mat = create("M_LabSurface", ue.Material, ue.MaterialFactoryNew)
    pins = ue.MaterialProperty
    for label, default, pin, y in [
        ("BaseColor", ue.LinearColor(0.82, 0.32, 0.125, 1), pins.MP_BASE_COLOR, -280),
        ("Metallic", 0., pins.MP_METALLIC, 0),
        ("Roughness", 0.5, pins.MP_ROUGHNESS, 200),
    ]:
        cls = (ue.MaterialExpressionVectorParameter if label == "BaseColor"
               else ue.MaterialExpressionScalarParameter)
        node = mel.create_material_expression(mat, cls, -450, y)
        node.set_editor_property("parameter_name", label)
        node.set_editor_property("default_value", default)
        if label != "BaseColor":
            node.set_editor_property("slider_max", 1.)
        require(mel.connect_material_property(node, "", pin), label)
    mel.recompile_material(mat)
    require(assets.save_loaded_asset(mat, False), "Save parent material")
    return mat


def instance(parent, name, metal, roughness, color=None):
    mi = create(name, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew)
    mel.set_material_instance_parent(mi, parent)
    scalars = {"Metallic": metal, "Roughness": roughness}
    for key, value in scalars.items():
        mel.set_material_instance_scalar_parameter_value(mi, key, value)
    if color is not None:
        mel.set_material_instance_vector_parameter_value(mi, "BaseColor", color)
    mel.update_material_instance(mi)
    for key, wanted in scalars.items():
        value = mel.get_material_instance_scalar_parameter_value(mi, key)
        require(abs(value - wanted) < 0.0001, f"{name} {key} = {value}")
    require(assets.save_loaded_asset(mi, False), name)
    return mi


def place(shape, name, position, scale, material, folder):
    mesh = require(ue.load_asset("/Engine/BasicShapes/" + shape), shape)
    actor = require(actors.spawn_actor_from_object(mesh, ue.Vector(*position)), name)
    actor.set_actor_label(name)
    actor.set_folder_path("Material Lab/" + folder)
    actor.set_actor_scale3d(ue.Vector(*scale))
    actor.static_mesh_component.set_material(0, material)


def build_lab():
    require(not assets.does_asset_exist(MAP), "Level already exists")
    parent = make_surface()
    stage = instance(parent, "MI_Stage", 0., 0.68, ue.LinearColor(0.065, 0.082, 0.11, 1))
    require(level.new_level_from_template(MAP, "/Engine/Maps/Templates/Template_Default"), MAP)
    for row, height in enumerate((14, 116)):
        x = 420 + 135 * row
        place("Cube", f"Stage_{row}", (x, 0, height / 2),
              (1.35, 6.5, height / 100), stage, "Stage")
        for column, percent in enumerate((5, 25, 50, 75, 95)):
            name = f"M{row}_R{percent:02}"
            material = instance(parent, "MI_" + name, float(row), percent / 100.)
            place("Sphere", "Lab_" + name, (x, (column - 2) * 128, height + 50),
                  (1, 1, 1), material, "Metal" if row else "Dielectric")
    actors.set_selected_level_actors([])
    level.set_level_viewport_camera_info(
        ue.Vector(0, 0, 205), ue.Rotator(pitch=-11, yaw=0, roll=0), "None")
    require(level.save_current_level(), "Save material lab")
    ue.log("TA_LAB_CREATED")


if __name__ == "__main__":
    build_lab()
