"""在 UE 编辑器中读取实验球当前绑定的材质，输出 JSON 行，不写入资产。"""
import json
import unreal


def sample_materials():
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    library = unreal.MaterialEditingLibrary
    for actor in actors.get_all_level_actors():
        name = actor.get_actor_label()
        if not name.startswith("Lab_M") or not isinstance(actor, unreal.StaticMeshActor):
            continue
        material = actor.static_mesh_component.get_material(0)
        if not isinstance(material, unreal.MaterialInstanceConstant):
            unreal.log_warning(f"{name} 未绑定材质实例，已跳过。")
            continue
        row = {"actor": name, "instance": material.get_name()}
        for param in ("Metallic", "Roughness"):
            value = library.get_material_instance_scalar_parameter_value(material, param)
            row[param] = round(value, 4)
        yield row


def report():
    rows = sorted(sample_materials(), key=lambda row: row["actor"])
    if not rows:
        unreal.log_warning("请打开 /Game/TALab/Maps/L_MaterialLab，检查实验球的名称和材质。")
    for row in rows:
        unreal.log(json.dumps(row, ensure_ascii=False))
    return rows


if __name__ == "__main__":
    report()
