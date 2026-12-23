# 多设备学习与提交

首次使用请按 [README](../README.md) 克隆仓库并生成本地工程。已有本地工程的原电脑可以直接在项目根目录使用 Git。

## 同步范围

| 位置 | 允许提交 |
| --- | --- |
| `Source/` | C++ 源文件、头文件与 C# 构建代码 |
| `Content/Python/` | UE 编辑器的 Python 脚本 |
| `Scripts/` | Python 和 PowerShell 工具 |
| `Shaders/` | USF、USH、HLSL 源码 |
| `Docs/` 和根目录 `README.md` | Markdown 学习笔记和说明 |

根目录的 `.gitignore` 和 `.gitattributes` 也会同步。项目采用白名单，其他路径默认忽略。请勿使用 `git add -f` 强行提交本地资产。仓库公开可读，提交前检查代码和笔记中是否含有密钥、私人资料或未获授权的内容。

## 开始学习前

关闭编辑器，在项目根目录打开 PowerShell。

```powershell
git status --short
git pull --ff-only
```

如果两台电脑都有独立提交，快进更新会停止。保留本地改动，用 `git log --oneline --graph --all -12` 查看两边的提交，处理冲突后再推送。C++ 变化后可重新运行 README 的安装脚本编译，已有的实验关卡会保留。

## 第 1 课 · 把构图带到另一台电脑

只记文字时，直接填写[学习记录](01_VisualDesign/Journal.md)，跳到下方的提交步骤。有想保留的构图时，可以加一份文字快照。下例以 `a01` 为名。

1. 在原电脑的 `L_ValueStudy` 中停止播放。打开输出日志，切换到 **Python** 输入模式，运行下面这一行。

   ```python
   import value_study as v; v.capture("a01")
   ```

2. 打开新建的 `Docs/01_VisualDesign/Studies/a01.md`，在 JSON 代码块上方写观察。把学习记录里的「续学位置」改为 `a01`，写清下一步。每次取新名字，例如 `a02`，已有文件不会被覆盖。
3. 按下方步骤提交并推送。换电脑后拉取仓库。如果是首次配置或还没有本课关卡，先按 [README](../README.md) 运行初始化脚本。
4. 打开 `L_ValueStudy`、停止播放。在 **Python** 中运行下行，随后播放查看结果。还原前先为想保留的本地构图另存快照。

   ```python
   import value_study as v; v.restore("a01")
   ```

回到原稿时把名字换成 `baseline`。还原操作可用 Ctrl+Z 整体撤销，**不会自动保存关卡**。想在本机保留改动时再按 Ctrl+S。

快照记录本课 `ValueStudy/` 下基础几何体的位置、旋转、缩放和三档材质的选择。固定镜头、曝光、材质内部参数以及新增资产不在范围内。两边的基础对象名和形状要一致。请不要手动改名、增删对象或改变层级。快照上限为 64 KiB，长笔记写在学习记录中。

[D 稿](01_VisualDesign/Studies/bridge_left.md)的吊桥由脚本按快照创建。执行 `v.restore("bridge_left", bridge=False)` 可以单独拿掉桥，再执行 `v.restore("bridge_left")` 恢复。切回 A、B、C 时，脚本会移除 `ValueStudy/Bridge` 里带课程标签的桥段。另存快照前，记得确认当前画面是否有桥。

## 切换设备前

下面的命令在 **PowerShell** 项目根目录运行。仅记录文字时省略第二条 `git add`。每次先核对即将公开的文字和文件清单。

```powershell
git status --short
git add -- Docs/01_VisualDesign/Journal.md
git add -- Docs/01_VisualDesign/Studies/a01.md
git diff --cached --stat
git diff --cached
git commit -m "记录第 1 课的视觉重心实验"
git push
```

GitHub 只接收已推送的提交。要在另一台电脑重现新的材质、关卡或蓝图实验，可以把创建步骤写进 Markdown，或将可重复执行的生成逻辑放在 `Scripts/` 下。手工制作的资产需要另行备份。

## 检查本地恢复结果

- 首次生成完成后，打开 `TA_AI_Lab.uproject`，确认能在 `L_ValueStudy` 中播放固定视角的灰阶画面。
- 另行切换到 `L_MaterialLab`，按 README 的说明运行材质脚本，检查两个金属度和五档粗糙度，共十条记录。
- 执行 `git status --short`，新建的关卡、材质和编译文件应全部忽略。
- 若初始化中断，分别查看材质关卡的 `Saved/SetupLab.log` 和灰阶关卡的 `Saved/SetupValueStudy.log`。可在新的空目录克隆重试，保留旧目录里的学习成果。
