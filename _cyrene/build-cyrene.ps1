# build-cyrene.ps1 — 昔涟版一键出包
# 用法：
#   .\build-cyrene.ps1                        # 编译 + 打包安装程序（版本取 csproj 当前值）
#   .\build-cyrene.ps1 -Version 1.0.1
#   .\build-cyrene.ps1 -SkipInstaller         # 只 publish，不打包 exe

[CmdletBinding()]
param(
    [string]$Version,
    [string]$Configuration = 'Release',
    [switch]$SkipInstaller,
    [switch]$KeepPdb,
[switch]$Publish          # 打完包直接传到 GitHub Releases（用 gh 的 repo 权限，不需要 workflow scope）
)

$ErrorActionPreference = 'Stop'

$repo    = 'E:\bgi-src\BetterGenshinImpact'
$proj    = Join-Path $repo 'BetterGenshinImpact.csproj'
$stage   = 'E:\BetterGI-Cyrene-v2'
$dist    = 'E:\bgi-src\_cyrene\dist'
$iss     = 'E:\bgi-src\_cyrene\cyrene-setup.iss'
$iscc    = 'C:\Program Files (x86)\Inno Setup 6\ISCC.exe'
$dotnet  = 'C:\Program Files\dotnet\dotnet.exe'

if (-not $Version) {
    $m = Select-String -Path $proj -Pattern '<Version>([^<]+)</Version>' | Select-Object -First 1
    if (-not $m) { throw '没在 csproj 里找到 <Version>' }
    $Version = $m.Matches[0].Groups[1].Value
}
Write-Host "== 版本 $Version ==" -ForegroundColor Cyan

if (-not (Test-Path $iscc)) { throw "找不到 Inno Setup：$iscc" }

# 0) 出包前必须关掉程序，否则 BetterGI.exe 被占用、同步会静默跳过
$running = Get-Process -Name BetterGI -ErrorAction SilentlyContinue
if ($running) {
    Write-Host "-- 关掉正在运行的 BetterGI（否则 exe 复制不进去）" -ForegroundColor Yellow
    $running | Stop-Process -Force
    Start-Sleep -Seconds 2
}

# 1) 编译
Write-Host '-- dotnet publish' -ForegroundColor Cyan
& $dotnet publish $proj -c $Configuration -p:PublishProfile=FolderProfile -v m
if ($LASTEXITCODE -ne 0) { throw 'publish 失败' }

# 变量名不能叫 $publish：PowerShell 不区分大小写，会盖掉上面的 [switch]$Publish
$publishDir = Join-Path $repo 'bin\x64\Release\net10.0-windows10.0.22621.0\publish\win-x64'
if (-not (Test-Path $publishDir)) { throw "找不到 publish 输出：$publishDir" }

# 1.5) 同步到出包目录
# 注意：PublishSingleFile 的 publish 目录里只有 exe，Assets/GameTask/runtimes 是运行时资源，
# 必须留在 stage 里，所以这里只能用 /E 增量覆盖，绝不能 /MIR 清空。
Write-Host "-- 同步到 $stage" -ForegroundColor Cyan
$excludeDirs = @("$stage\User", "$stage\log", "$stage\Repos")
& robocopy $publishDir $stage /E /XF 'BetterGI.exe' /XD @excludeDirs /NFL /NDL /NJH /NJS /R:1 /W:1 | Out-Null
if ($LASTEXITCODE -ge 8) { throw "robocopy 同步失败（$LASTEXITCODE）" }

Copy-Item (Join-Path $publishDir 'BetterGI.exe') (Join-Path $stage 'BetterGI.exe') -Force

# 单文件 exe 里只有托管程序集，native 库（onnxruntime / OpenCv / git2 / Skia…）和
# Assets、GameTask 这类运行时资源都得在旁边放好，否则一启动就崩（0xe0434352）。
$builtOut = Join-Path $repo "bin\$Configuration\net10.0-windows10.0.22621.0\win-x64"
if (-not (Test-Path $builtOut)) { throw "找不到编译输出：$builtOut" }
Write-Host "-- 补齐 native 库与运行资源" -ForegroundColor Cyan
& robocopy $builtOut $stage /E /XF 'BetterGI.exe' '*.pdb' '*.xml' /XD @excludeDirs /NFL /NDL /NJH /NJS /R:1 /W:1 | Out-Null
if ($LASTEXITCODE -ge 8) { throw "robocopy 补齐失败（$LASTEXITCODE）" }

# 说明文档一起打进去（欢迎页会指到这里）
foreach ($doc in '昔涟说明.md', 'README.md') {
    $src = Join-Path 'E:\bgi-src\_cyrene\repo' $doc
    if (Test-Path $src) { Copy-Item $src (Join-Path $stage $doc) -Force }
}
$exe = Join-Path $stage 'BetterGI.exe'
if (-not (Test-Path $exe)) { throw "publish 输出里没有 BetterGI.exe：$stage" }

# 2) 清掉调试文件
if (-not $KeepPdb) {
    Get-ChildItem $stage -Recurse -Include '*.pdb', '*.xml' -File |
        Where-Object { $_.FullName -notlike '*\User\*' } |
        Remove-Item -Force -ErrorAction SilentlyContinue
}

$files = Get-ChildItem $stage -Recurse -File
$size = [math]::Round(($files | Measure-Object Length -Sum).Sum / 1MB, 1)
Write-Host ("-- 输出 {0} 个文件，{1} MB" -f $files.Count, $size) -ForegroundColor Green

if ($SkipInstaller) {
    Write-Host '-- 跳过安装包' -ForegroundColor Yellow
    return
}

# 3) 打安装包
if (-not (Test-Path $dist)) { New-Item -ItemType Directory -Path $dist | Out-Null }
Write-Host '-- ISCC 编译安装包（1.3 GB 压缩，约 10 分钟）' -ForegroundColor Cyan
& $iscc "/DMyAppVersion=$Version" $iss
if ($LASTEXITCODE -ne 0) { throw 'ISCC 编译失败' }

$setup = Join-Path $dist "BetterGI-Cyrene-Setup-$Version.exe"
if (-not (Test-Path $setup)) { throw "没生成安装包：$setup" }
$mb = [math]::Round((Get-Item $setup).Length / 1MB, 1)
Write-Host ("== 完成：{0}（{1} MB）" -f $setup, $mb) -ForegroundColor Green

# 4) 可选：发布到 GitHub Releases
# 这条路只用 gh 的 repo 权限，和 Actions 需要的 workflow scope 无关，
# 所以在启用不了 CI 的环境里也能一条命令走完「构建 → 出包 → 发布」。
if (-not $Publish) { return }

$repo = 'Elysia9527-1/BetterGI-Cyrene'
$tag = "v$Version"
$env:HTTP_PROXY = ''; $env:HTTPS_PROXY = ''; $env:ALL_PROXY = ''

Write-Host "-- 发布到 $repo $tag" -ForegroundColor Cyan
& gh release view $tag --repo $repo 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) {
    & gh release create $tag --repo $repo --title "昔涟版 $Version" --notes "昔涟版 $Version" 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "创建 release 失败：$tag" }
}

& gh release upload $tag $setup --repo $repo --clobber 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) { throw '上传安装包失败' }

$updateZip = Join-Path $dist "BetterGI-Cyrene-Update-$Version.zip"
if (Test-Path $updateZip) {
    & gh release upload $tag $updateZip --repo $repo --clobber 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) { throw '上传增量包失败' }
    Write-Host ("-- 增量包一起传了：{0}" -f (Split-Path $updateZip -Leaf)) -ForegroundColor DarkGray
}

Write-Host "-- 已发布：https://github.com/$repo/releases/tag/$tag" -ForegroundColor Green
