# Run from a clean clone with the editor closed. Only generates local, ignored files.
[CmdletBinding()]
param([Parameter(Mandatory)][string]$EngineRoot)
$ErrorActionPreference = 'Stop'
$engine = Join-Path (Resolve-Path -LiteralPath $EngineRoot).Path 'Engine'
$version = Get-Content "$engine\Build\Build.version" -Raw | ConvertFrom-Json
if ($version.MajorVersion -ne 5 -or $version.MinorVersion -ne 8) {
    throw 'Use the UE 5.8 installation directory.'
}
$root = Split-Path $PSScriptRoot -Parent
$project = "$root\TA_AI_Lab.uproject"
$build = "$engine\Build\BatchFiles\Build.bat"
$editor = "$engine\Binaries\Win64\UnrealEditor-Cmd.exe"
$template = "$EngineRoot\Templates\TP_Blank"
$config = "$root\Config\DefaultEngine.ini"
$map = "$root\Content\TALab\Maps\L_MaterialLab.umap"
$basic = '/Engine/Maps/Templates/Template_Default'
$lab = '/Game/TALab/Maps/L_MaterialLab'
$study = '/Game/TALab/01_VisualDesign/L_ValueStudy'
$studyFile = "$root\Content\TALab\01_VisualDesign\L_ValueStudy.umap"
$utf8 = New-Object System.Text.UTF8Encoding($false)
foreach ($file in @($editor, $build, "$template\TP_Blank.uproject", "$root\Scripts\create_lab.py", "$root\Scripts\create_value_study.py")) {
    if (!(Test-Path -LiteralPath $file)) { throw "Missing file: $file" }
}
if (Test-Path -LiteralPath $project) {
    if ((Get-Content $project -Raw | ConvertFrom-Json).EngineAssociation -ne '5.8') {
        throw 'Expected a TA_AI_Lab project using UE 5.8.'
    }
} else {
    $descriptor = (Get-Content "$template\TP_Blank.uproject" -Raw).Replace('TP_Blank','TA_AI_Lab') | ConvertFrom-Json
    $descriptor.EngineAssociation = '5.8'
    $descriptor.Plugins += @(
        @{Name='PythonScriptPlugin'; Enabled=$true; TargetAllowList=@('Editor')}
        @{Name='EditorScriptingUtilities'; Enabled=$true; TargetAllowList=@('Editor')}
        @{Name='PCG'; Enabled=$true}
    )
    [IO.File]::WriteAllText($project, ($descriptor | ConvertTo-Json -Depth 8), $utf8)
}
foreach ($dir in 'Config','Content\TALab\Maps','Content\TALab\Materials','Content\TALab\Blueprints','Content\TALab\PCG') {
    [void][IO.Directory]::CreateDirectory("$root\$dir")
}
if (!(Test-Path -LiteralPath $config)) {
    $defaults = @"
[/Script/EngineSettings.GameMapsSettings]
GameDefaultMap=$basic
EditorStartupMap=$basic

[/Script/Engine.RendererSettings]
r.AllowStaticLighting=False
r.DynamicGlobalIlluminationMethod=1
r.ReflectionMethod=1
r.GenerateMeshDistanceFields=True
r.Shadow.Virtual.Enable=1

[/Script/WindowsTargetPlatform.WindowsTargetSettings]
DefaultGraphicsRHI=DefaultGraphicsRHI_DX12
+D3D12TargetedShaderFormats=PCD3D_SM6
"@
    [IO.File]::WriteAllText($config, $defaults, $utf8)
}
if (!(Test-Path -LiteralPath "$root\Config\DefaultInput.ini")) {
    Copy-Item -LiteralPath "$template\Config\DefaultInput.ini" -Destination "$root\Config"
}
& $build -ProjectFiles "-Project=$project" -Game -Engine -2022 -WaitMutex
if ($LASTEXITCODE -ne 0) { throw 'Project file generation failed.' }
& $build TA_AI_LabEditor Win64 Development "-Project=$project" -WaitMutex -NoHotReloadFromIDE
if ($LASTEXITCODE -ne 0) { throw 'Editor build failed.' }

if (!(Test-Path -LiteralPath $map)) {
    $log = "$root\Saved\SetupLab.log"
    [void][IO.Directory]::CreateDirectory("$root\Saved")
    & $editor $project "-ExecutePythonScript=$root\Scripts\create_lab.py" "-abslog=$log" -nullrhi -unattended -NoSplash -NoP4 -nosound
    if ($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath $map) -or !(Select-String -LiteralPath $log -SimpleMatch 'LogPython: TA_LAB_CREATED' -Quiet)) {
        throw "Check $log for details. If the level is incomplete, retry in a fresh clone."
    }
    $ini = [IO.File]::ReadAllText($config)
    foreach ($key in 'GameDefaultMap','EditorStartupMap') {
        $ini = $ini.Replace("$key=$basic", "$key=$lab")
    }
    [IO.File]::WriteAllText($config, $ini, $utf8)
}
if (!(Test-Path -LiteralPath $studyFile)) {
    $log = "$root\Saved\SetupValueStudy.log"
    [void][IO.Directory]::CreateDirectory("$root\Saved")
    & $editor $project "-ExecutePythonScript=$root\Scripts\create_value_study.py" "-abslog=$log" -nullrhi -unattended -NoSplash -NoP4 -nosound
    if ($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath $studyFile) -or !(Select-String -LiteralPath $log -SimpleMatch 'LogPython: VS_CREATED' -Quiet)) {
        throw "Check $log. If the study is incomplete, retry in a clean clone."
    }
    # Only switch the starter map when adding the lesson. Preserve custom startup maps.
    $ini = [IO.File]::ReadAllText($config)
    $ini = $ini.Replace("EditorStartupMap=$lab", "EditorStartupMap=$study")
    [IO.File]::WriteAllText($config, $ini, $utf8)
}
Write-Host "Ready: $project"
