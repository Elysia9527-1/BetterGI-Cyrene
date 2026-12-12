# make-update-package.ps1 — 增量更新包
# 用法：
#   .\make-update-package.ps1 -OldDir E:\bgi-v7-tmp -NewDir E:\BetterGI-Cyrene-v2 -Version 0.68.0-cyrene.8
# 输出：dist\BetterGI-Cyrene-Update-<Version>.zip（只含新增/变更的文件 + 删除清单 + 说明）
#
# 判定"变更"用 大小 + MD5：安装程序解包后时间戳会变，只比时间是错的。

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$OldDir,
    [Parameter(Mandatory = $true)][string]$NewDir,
    [Parameter(Mandatory = $true)][string]$Version,
    [string]$OutDir = 'E:\bgi-src\_cyrene\dist'
)

$ErrorActionPreference = 'Stop'

foreach ($d in @($OldDir, $NewDir)) {
    if (-not (Test-Path $d)) { throw "目录不存在：$d" }
}
if (-not (Test-Path $OutDir)) { New-Item -ItemType Directory -Path $OutDir | Out-Null }

function Get-FileMap([string]$root) {
    $map = @{}
    Get-ChildItem $root -Recurse -File | ForEach-Object {
        $rel = $_.FullName.Substring($root.Length).TrimStart('\')
        $map[$rel] = [pscustomobject]@{ Size = $_.Length; Path = $_.FullName }
    }
    return $map
}

Write-Host '-- 扫描两个版本' -ForegroundColor Cyan
$old = Get-FileMap $OldDir
$new = Get-FileMap $NewDir

$added = @()
$changed = @()
foreach ($k in $new.Keys) {
    if (-not $old.ContainsKey($k)) { $added += $k; continue }
    if ($old[$k].Size -ne $new[$k].Size) { $changed += $k; continue }
    $a = (Get-FileHash $old[$k].Path -Algorithm MD5).Hash
    $b = (Get-FileHash $new[$k].Path -Algorithm MD5).Hash
    if ($a -ne $b) { $changed += $k }
}
# 安装器自己的文件、运行期目录、用户配置都不许进删除清单
$keepRegex = '^(unins\d+\.(exe|dat|msg|bmp|ico)|User\\|log\\|Repos\\|Data\\)'
$removed = @($old.Keys | Where-Object { -not $new.ContainsKey($_) -and $_ -notmatch $keepRegex })

Write-Host ("-- 新增 {0}，变更 {1}，删除 {2}" -f $added.Count, $changed.Count, $removed.Count) -ForegroundColor Green

$work = Join-Path $env:TEMP ("cyrene-update-" + [guid]::NewGuid().ToString('N').Substring(0, 8))
New-Item -ItemType Directory -Path $work | Out-Null

foreach ($rel in ($added + $changed)) {
    $src = Join-Path $NewDir $rel
    $dst = Join-Path $work $rel
    $dir = Split-Path $dst -Parent
    if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
    Copy-Item $src $dst -Force
}

$removed | Set-Content (Join-Path $work 'delete-list.txt') -Encoding UTF8

@"
BetterGI 昔涟版 增量更新包 $Version
生成时间：$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')

用法：把本压缩包解压到 BetterGI 安装目录（覆盖同名文件），
      如果 delete-list.txt 里有内容，按行删除对应文件，然后重启软件。
      User 目录不要覆盖，那是你自己的配置。

新增 $($added.Count) 个文件、变更 $($changed.Count) 个文件、删除 $($removed.Count) 个文件。
"@ | Set-Content (Join-Path $work '更新说明.txt') -Encoding UTF8

$zip = Join-Path $OutDir "BetterGI-Cyrene-Update-$Version.zip"
if (Test-Path $zip) { Remove-Item $zip -Force }
Compress-Archive -Path (Join-Path $work '*') -DestinationPath $zip -CompressionLevel Optimal
Remove-Item $work -Recurse -Force

$mb = [math]::Round((Get-Item $zip).Length / 1MB, 1)
Write-Host ("== 完成：{0}（{1} MB）" -f $zip, $mb) -ForegroundColor Green
