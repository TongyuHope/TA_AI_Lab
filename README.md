# TA_AI_Lab · 技术美术实验室

UE 5.8 的 C++、Python 与 AI 辅助技术美术练习。这个公开仓库只同步代码和 Markdown 文档。地图、材质、蓝图、贴图、工程配置和编译产物都保存在每台电脑本地。

## 现在从这里开始

[学习路线](Docs/Roadmap.md) · [讲义](Docs/01_VisualDesign/Lesson01.md) · [学习记录](Docs/01_VisualDesign/Journal.md) · [换电脑继续](Docs/Sync.md)

**第 1 课 · [黑白灰与视觉重心](Docs/01_VisualDesign/Lesson01.md)**

打开 `L_ValueStudy`，点击播放，看两秒就移开视线。在[学习记录](Docs/01_VisualDesign/Journal.md)写下视线先后落在哪里。第一次只需 10 分钟。

换了电脑，先看[学习记录的续学位置](Docs/01_VisualDesign/Journal.md)，再按[多设备同步说明](Docs/Sync.md)恢复构图。关卡初始状态可从代码重新生成，笔记和构图快照都能用 Git 传递。

## 在新电脑上开始

准备 Windows、Git、Visual Studio 2022 的 C++ 游戏开发工具链，以及带有空白 C++ 模板的 UE 5.8。打开 PowerShell，将最后一行的路径换成本机 UE 5.8 安装目录。

```powershell
git clone https://github.com/TongyuHope/TA_AI_Lab.git
cd TA_AI_Lab
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Scripts\Setup-Lab.ps1 -EngineRoot "E:\UE_5.8"
```

脚本生成本地工程和 VS 解决方案，编译编辑器模块，用 UE 内置形状分别生成材质实验和灰阶构图关卡。完成后打开 `TA_AI_Lab.uproject`。第一次加载时请等着色器编译完成。已存在的关卡会单独跳过。

**已有旧版工程**时，先关闭本项目的编辑器，在项目根目录执行 `git pull --ff-only`。如果还没有 `L_ValueStudy`，再执行上面最后一条 PowerShell 命令，无需重新克隆。

## 关卡索引

- 本课从 `/Game/TALab/01_VisualDesign/L_ValueStudy` 开始。默认编辑器启动关卡指向这里，自定义的启动关卡会保留。
- 下面两项材质练习在 `/Game/TALab/Maps/L_MaterialLab` 中进行。可按 G 隐藏编辑器图标。

## 材质练习 A · 金属度与粗糙度

先在同一镜头和光照下横向观察高光的大小、边缘和亮度，再纵向对比同一列的两个球。相机移动时，反射又有什么变化？

| 默认视角 | 左一 | 左二 | 中间 | 右二 | 右一 |
| --- | --- | --- | --- | --- | --- |
| 后排高台 · Metallic = 1 | 0.05 | 0.25 | 0.50 | 0.75 | 0.95 |
| 前排低台 · Metallic = 0 | 0.05 | 0.25 | 0.50 | 0.75 | 0.95 |

表中数字代表 Roughness。两排共用母材质 `/Game/TALab/Materials/M_LabSurface`，每个球有独立实例。名称编码记录初始值，例如 `MI_M0_R25` 表示非金属、初始粗糙度 0.25。

1. 在内容浏览器中打开 `TALab/Materials/MI_M0_R25`。记下初始画面。
2. 只把 Roughness 调到 0.85，观察前排左二的高光变化。保持光照和镜头不变。
3. 运行下面的脚本核实参数，再将数值改回 0.25。想长期保留新效果时，可先复制关卡和材质实例，再把副本指定给对应的球。

## 材质练习 B · 用 AI 检查参数

打开输出日志，选择 **Python** 输入模式，运行以下单行代码。

```python
import lab_report; lab_report.report()
```

也可以在“文件”菜单中执行 `Content/Python/lab_report.py`。脚本只读取当前关卡中以 Lab_M 开头的静态网格体及其材质，不修改资产，也不调用外部服务。初始关卡会输出 10 条 JSON 记录。

在修改参数后，复制记录给 AI，试试这段提问。

> 请根据以下 JSON 检查每个球的实测参数与实例名标记的初始值。M0 和 M1 表示金属度，R 后面的两位数除以 100 表示粗糙度。只列出有偏差的球，给出预期值和实测值。预测在固定光源和观察角度下，高光会发生什么变化，并说明哪些判断还需要截图来验证。

把 AI 的推测与实际画面逐项核对。下一步可以让 AI 给脚本添加容差为 0.001 的偏差检查，保留只读行为，再用实验 01 验证。

## 开发入口

- 蓝图、材质、PCG 练习可分别放在 `Content/TALab/Blueprints`、`Materials`、`PCG`。
- 编辑器脚本放在 `Content/Python`。脚本运行于 UE 的 Python 环境。
- C++ 模块位于 `Source/TA_AI_Lab`。用 VS 2022 打开 `TA_AI_Lab.sln`，使用 Development Editor / Win64。
- 在本机用 PowerShell 重新编译时，先关闭此项目的编辑器，在项目根目录执行下面的命令。

```powershell
& 'E:\UE_5.8\Engine\Build\BatchFiles\Build.bat' TA_AI_LabEditor Win64 Development "-Project=$PWD\TA_AI_Lab.uproject" -WaitMutex
```
