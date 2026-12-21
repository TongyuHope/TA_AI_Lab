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

## 切换设备前

下面以更新材质检查脚本和学习笔记为例，按本次修改调整文件列表。

```powershell
git status --short
git add -- Content/Python/lab_report.py Docs
git diff --cached --stat
git diff --cached
git commit -m "记录材质参数实验"
git push
```

GitHub 只接收已推送的提交。要在另一台电脑重现新的材质、关卡或蓝图实验，可以把创建步骤写进 Markdown，或将可重复执行的生成逻辑放在 `Scripts/` 下。手工制作的资产需要另行备份。

## 检查本地恢复结果

- 首次生成完成后，打开 `TA_AI_Lab.uproject`，确认默认关卡为 `L_MaterialLab`。
- 按 README 的说明运行 `lab_report.report()`，检查两个金属度和五档粗糙度，共十条记录。
- 执行 `git status --short`，新建的关卡、材质和编译文件应全部忽略。
- 若初始化中断，查看 `Saved/SetupLab.log` 中的 Python 错误。可在新的空目录克隆重试，保留旧目录里的学习成果。
