"""第 1 课。编辑器 Python 中运行 import value_study as v，再调用 v.capture('a01') 或 v.restore('a01')。"""
import json
from pathlib import Path
import re

import unreal as ue


ROOT = "/Game/TALab/01_VisualDesign"
LEVEL = ROOT + "/L_ValueStudy.L_ValueStudy"
SHAPES = {f"/Engine/BasicShapes/{s}.{s}": s for s in ("Cube", "Sphere", "Cone", "Cylinder")}
TONES = {f"{ROOT}/Materials/MI_{s}.MI_{s}": s for s in ("Ink", "Ash", "Chalk")}
MAX_BYTES = 64 * 1024
BRIDGE_FOLDER = "ValueStudy/Bridge"
BRIDGE_TAG = "TA_ValueStudy_Bridge"
BRIDGE_PART = re.compile(r"Bridge_(Deck|Rope|Tie|Post|Cap)_[0-9]{2}")


def _path(name):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,48}", name) or Path(name).is_reserved():
        raise ValueError("请使用 1 至 48 个英文字母、数字、下划线或短横线作为快照名。")
    project = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    path = project / "Docs" / "01_VisualDesign" / "Studies" / (name + ".md")
    if path.resolve() != path:
        raise ValueError("快照目录和文件不能是链接。")
    return path


def _scene():
    if ue.get_editor_subsystem(ue.LevelEditorSubsystem).is_in_play_in_editor():
        raise RuntimeError("请先停止播放。")
    world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
    if not world or world.get_path_name() != LEVEL:
        raise RuntimeError("请先打开 L_ValueStudy，并停止播放。")
    actors = {}
    for actor in ue.get_editor_subsystem(ue.EditorActorSubsystem).get_all_level_actors():
        if not isinstance(actor, ue.StaticMeshActor) or not str(actor.get_folder_path()).startswith("ValueStudy/"):
            continue
        label = actor.get_actor_label()
        if not re.fullmatch(r"[A-Za-z0-9_]+", label) or label in actors:
            raise ValueError(f"实验对象需要唯一的英文、数字或下划线名称，请检查 {label}。")
        if BRIDGE_PART.fullmatch(label) and (str(actor.get_folder_path()) != BRIDGE_FOLDER
                                            or not actor.actor_has_tag(BRIDGE_TAG)):
            raise ValueError(f"{label} 与课程桥梁名称冲突，请检查目录和标签。")
        if actor.get_attach_parent_actor() or actor.get_attached_actors():
            raise ValueError(f"{label} 存在附着关系，请先恢复为独立对象。")
        actors[label] = actor
    if not actors:
        raise ValueError("未找到 ValueStudy 子目录下的实验对象。")
    return actors


def _row(label, actor):
    mesh = actor.static_mesh_component
    shape = mesh.get_editor_property("static_mesh")
    tone = mesh.get_material(0)
    shape = SHAPES.get(shape.get_path_name()) if shape else None
    tone = TONES.get(tone.get_path_name()) if tone else None
    if not shape or not tone or mesh.get_num_materials() != 1:
        raise ValueError(f"{label} 应使用课程基础形状和单槽 MI_Ink、MI_Ash 或 MI_Chalk。")
    p, r, s = actor.get_actor_location(), actor.get_actor_rotation(), actor.get_actor_scale3d()
    return [label, shape, tone, *[round(n, 6) for n in (p.x, p.y, p.z, r.roll, r.pitch, r.yaw, s.x, s.y, s.z)]]


def _validate(rows, actors):
    if not isinstance(rows, list):
        raise ValueError("应为实验对象列表。")
    seen = set()
    for row in rows:
        if not isinstance(row, list) or len(row) != 12:
            raise ValueError("每个对象需要 12 个字段。")
        label, shape, tone, *values = row
        if not isinstance(label, str) or label in seen or (label not in actors and not BRIDGE_PART.fullmatch(label)):
            raise ValueError(f"对象 {label} 缺失或重复，请检查是否新增、删除或改名。")
        if BRIDGE_PART.fullmatch(label) and shape != "Cube":
            raise ValueError(f"{label} 必须使用基础立方体。")
        if (label in actors and shape != _row(label, actors[label])[1]) or tone not in TONES.values():
            raise ValueError(f"{label} 形状不同或明度档位无效。")
        if not all(type(n) in (int, float) and abs(n) <= 1e6 for n in values):
            raise ValueError(f"{label} 的变换数值无效或超出实验范围。")
        seen.add(label)
    missing = [key for key in actors.keys() - seen if not BRIDGE_PART.fullmatch(key)]
    if missing:
        raise ValueError(f"快照中缺少对象，请检查是否新增或改名。{sorted(missing)}")


def capture(name):
    """只创建新文件。可在 JSON 代码块外继续写观察笔记。"""
    path = _path(name)
    actors = _scene()
    rows = [_row(label, actor) for label, actor in sorted(actors.items())]
    _validate(rows, actors)
    data = ",\n".join(json.dumps(row, allow_nan=False) for row in rows)
    text = (f"# 灰阶构图 · {name}\n\n- 第一眼看到了……\n- 我调整了……\n- 下次想验证……\n\n"
            "每行依次记录对象名、形状、明度、位置 XYZ（厘米）、旋转 Roll/Pitch/Yaw（度）和缩放 XYZ。\n\n"
            "```json\n[\n" + data + "\n]\n```\n")
    payload = text.encode("utf-8")
    if len(payload) > MAX_BYTES:
        raise ValueError("快照超过 64 KiB，未写入。")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as file:
        file.write(payload)
    ue.log(f"已记录 {len(rows)} 个对象到 Docs/01_VisualDesign/Studies/{path.name}")


def _read(name, actors):
    path = _path(name)
    with path.open("rb") as file:
        data = file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("快照超过 64 KiB，请将较长的笔记移到 Journal.md。")
    blocks = re.findall(r"^```json\n(.*?)\n```[ \t]*$", data.decode("utf-8-sig").replace("\r\n", "\n"), re.M | re.S)
    if len(blocks) != 1:
        raise ValueError("需要且只允许一个 json 代码块。")
    rows = json.loads(blocks[0])
    _validate(rows, actors)
    return rows


def _sync_bridge(actors, rows):
    """仅增减本课生成的桥段，旧快照不需要预先放置桥梁。"""
    target = {row[0] for row in rows if BRIDGE_PART.fullmatch(row[0])}
    current = {key for key in actors if BRIDGE_PART.fullmatch(key)}
    if target == current:
        return
    editor = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    cube = ue.load_asset("/Engine/BasicShapes/Cube")
    for label in sorted(target - current):
        actor = editor.spawn_actor_from_object(cube, ue.Vector(), ue.Rotator())
        if not actor:
            raise RuntimeError(f"无法创建 {label}。")
        actor.set_actor_label(label)
        actor.set_folder_path(BRIDGE_FOLDER)
        actor.set_editor_property("tags", [ue.Name(BRIDGE_TAG)])
        actor.static_mesh_component.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
        actor.static_mesh_component.set_editor_property("cast_shadow", False)
        actors[label] = actor
    for label in current - target:
        if not editor.destroy_actor(actors[label]):
            raise RuntimeError(f"无法移除桥段 {label}。")


def restore(name, *, bridge=True):
    """还原构图。用 bridge=False 对照无桥效果。可整体撤销，不自动保存关卡。"""
    actors = _scene()
    rows = _read(name, actors)
    if not bridge:
        rows = [row for row in rows if not BRIDGE_PART.fullmatch(row[0])]
    tones = {tone: ue.load_asset(asset) for asset, tone in TONES.items()}
    if not all(tones.values()):
        raise ValueError("缺少课程明度材质，请检查本地实验环境。")
    with ue.ScopedEditorTransaction("Restore value study " + name):
        _sync_bridge(actors, rows)
        for label, _, tone, x, y, z, roll, pitch, yaw, sx, sy, sz in rows:
            actor = actors[label]
            mesh = actor.static_mesh_component
            actor.modify()
            mesh.modify()
            rot = ue.Rotator(roll=roll, pitch=pitch, yaw=yaw)
            actor.set_actor_location_and_rotation(ue.Vector(x, y, z), rot, False, True)
            actor.set_actor_scale3d(ue.Vector(sx, sy, sz))
            mesh.set_material(0, tones[tone])
    ue.log(f"已恢复 {name}，共 {len(rows)} 个对象。关卡尚未保存，可按 Ctrl+Z 撤销。")


def traveler(factor):
    """按初始身高调整旅人，保持当前站位和朝向。重复执行不会累乘。"""
    if type(factor) not in (int, float) or not 0.25 <= factor <= 2:
        raise ValueError("请输入 0.25 至 2 之间的比例。")
    actors = _scene()
    # The two leg centers are 19 image units above the ledge in the original pose.
    left, right = actors["Traveler_Leg_L"], actors["Traveler_Leg_R"]
    current = left.get_actor_scale3d().z / (41 * 1.25 / 100)
    if current <= 0:
        raise ValueError("旅人腿部比例异常，请先还原构图。")
    pivot = (left.get_actor_location() + right.get_actor_location()) * 0.5
    pivot -= ue.Vector(0, 0, 19 * 1.25 * current)
    ratio = factor / current
    with ue.ScopedEditorTransaction("Resize traveler"):
        for label, actor in actors.items():
            if not label.startswith("Traveler_"):
                continue
            actor.modify()
            actor.static_mesh_component.modify()
            pos = pivot + (actor.get_actor_location() - pivot) * ratio
            actor.set_actor_location(pos, False, True)
            actor.set_actor_scale3d(actor.get_actor_scale3d() * ratio)
    ue.log(f"旅人已调整至初始身高的 {factor:.0%}。可按 Ctrl+Z 撤销。")
