# 昔涟 BetterGI · 私人自用版

- 版本：`0.68.0-cyrene.8`（第八版；往前 `cyrene.7`、`cyrene.6`、`cyrene.5`、`cyrene.4`、`cyrene.3`、`cyrene.2`、初版 `cyrene.1`）
- 基线：BetterGI 0.68.0（GPLv3，作者辉鸭蛋）
- 用途：个人离线使用，不分发

---

## 第六轮改了什么（十一个新东西）

这一版不再只是换皮，补的都是天天要用的功能。

### 1. 安装包里自带脚本仓库

上一版装完还要自己等十几分钟下仓库。现在 `Repos` 目录跟着安装包一起发，装好就能直接订阅脚本，第一次更新只是增量。

### 2. 检查更新改成认自己的发布页

原来那套上游更新检查已经拆掉，现在读 `Elysia9527-1/BetterGI-Cyrene` 的 Releases：

| 位置 | 行为 |
|---|---|
| 配置页 → 关于昔涟版 → 检查更新 | 拉到最新 tag 就报「已经是最新的」，有新版本就列出版本号与更新说明，点一下跳到下载页 |
| 网络不通 | 弹窗提示连不上，并附上发布页地址 |

实现放在 `Service\CyreneUpdateService.cs`，超时 12 秒，失败静默返回 null，不会卡界面。

### 3. 原版味道继续清

- 标题从 `BetterGI` 改成 `昔涟 BetterGI`，占位提示改成「检测到旧的配置目录，要迁移过来吗？」
- 桌面分身窗口标题：`昔涟 桌面分身`
- 欢迎框标题：`昔涟 BetterGI`
- 设置页语言项副标题：`界面语言` / `识别语言`（原来写的是 UI Language / Game Language）

### 4. 首页横幅换成正片

`Resources\Images\banner.jpg` 用新背景重做：人物整体右移，左边留出白墙 + 柔和暗角，正好托住「昔涟 BetterGI」几个字；右侧渐隐到背景色，不切边。

### 5. 昔涟语音（GPT-SoVITS）

| 时机 | 台词 |
|---|---|
| 启动截图器 | 涟漪已经铺开了，伙伴。 |
| 停止截图器 | 先歇一会儿吧。 |
| 一条龙跑完 | 这一轮的往昔，都走完了。 |

- 走本机 `GPT-SoVITS` 的 `/tts` 接口，默认 `http://127.0.0.1:9880`
- 服务没开就静默跳过，不会弹错、不会卡住
- 配置页 → 帮助 → 昔涟语音：开关、服务地址、参考音频（wav）、参考文本，还有「试听」按钮

### 6. 每日定时往昔循环

配置页 → 每日定时往昔循环：打开开关、填 `HH:mm`（24 小时制），到点自动跑一次一条龙，同一天只触发一次。程序要在运行状态。

### 7. 配置搬家（导出 / 导入）

把整个 `User` 目录打成 zip 放桌面，换电脑解压回去就行：

- 导出：`BetterGI-Cyrene-配置-yyyyMMdd-HHmm.zip`
- 导入：选 zip → 旧目录自动改名成 `User-backup-时间戳` 留档

### 8. 皮肤切换

配置页 → 皮肤：`昔涟粉` / `星夜蓝` / `樱花绯`，**换了立刻生效**，不用重启（切完会重建一次 Fluent 主题字典，再把昔涟色板压回去）。

### 9. 一键出包

`E:\bgi-src\_cyrene\build-cyrene.ps1`

```powershell
.\build-cyrene.ps1                        # 编译 + 打包（版本读 csproj）
.\build-cyrene.ps1 -Version 0.68.0-cyrene.9
.\build-cyrene.ps1 -SkipInstaller         # 只 publish
```

### 10. 增量更新包

`E:\bgi-src\_cyrene\make-update-package.ps1`

```powershell
.\make-update-package.ps1 -OldDir E:\BetterGI-Cyrene-v7 -NewDir E:\BetterGI-Cyrene-v2 -Version 0.68.0-cyrene.8
```

只打包新增/变更的文件，附 `delete-list.txt` 与 `更新说明.txt`，通常几十 MB，比整包 616 MB 省事。

### 11. GitHub Actions

仓库里放了 `.github\workflows\build.yml`：源码在仓库里才构建（当前仓库只分发安装包，所以它会自己跳过并打印提示），推 tag 或手动触发都行。

---

## 第五轮改了什么（修好脚本仓库更新）

### 报错长什么样

星轨脚本页更新仓库时弹窗：

```
更新失败，可尝试重置仓库后重新更新。
失败原因：could not decrypt tls message
```

（更早一次是「远程仓库中未找到 release 分支」。）

### 为什么会这样

- 程序用 libgit2（LibGit2Sharp）拉 GitHub，但 `Infrastructure\Network\GitProxy.cs` 原来在「跟随系统代理」和「不使用代理」两种模式下**一律强制直连**（`ProxyType.None`），设置里的代理对 Git 操作根本没生效。
- 本机开着 Clash（系统代理 `127.0.0.1:7890`），直连时 GitHub 的 TLS 握手被干扰 → libgit2 报 `could not decrypt tls message`。浏览器和普通 HTTP 走系统代理，所以只有更新仓库这一步坏。
- 分支名还硬编码成 `release`，仓库如果没有这个名字的分支就直接报「未找到 release 分支」。

### 怎么修的

| 文件 | 改动 |
|---|---|
| `Infrastructure\Network\GitProxy.cs` | 新增 `Apply(options, proxy, repoUrl)`：自定义代理模式用自填地址，其余模式把**系统代理**交给 libgit2（只接受 http/https，libgit2 不认 socks）。 |
| 同上 | 新增 `CreateCandidates(...)`：按「设置 → 直连 → 系统代理」排出通道表并去重；新增 `Describe(...)` 供日志显示当前走哪条。 |
| `Core\Script\ScriptRepoUpdater.cs` | 新增 `PreferredBranchNames = ["release", "main", "master"]` 与 `PickBranchReference(...)`：先列远程引用再挑分支，不再写死 `release`。 |
| 同上 | 新增 `ListRemoteReferencesWithFallback(...)`：列引用失败就换下一条通道重试。 |
| 同上 | `CloneRepository` 拆成「解析分支 → 逐个通道试克隆」，失败清空半成品目录再换通道，全失败才抛错。 |
| 同上 | 拉取时的 `fetchOptions.ProxyOptions` 是只读属性，只能就地赋 `ProxyType`/`Url`（写进对象初始化器会编译报 CS0200）。 |


### 另一个坑：点「打开仓库」是一片黑

- 原因：`OpenLocalScriptRepo()` 走的是 WebView2，加载 `Assets\Web\ScriptRepo\index.html`；但这个前端目录在当前源码里**根本不存在**（上游 main 分支已经不带它了），虚拟主机映射到空路径 → 弹出来只有一片黑。
- 改法：`ScriptRepoUpdater.OpenLocalRepoInWebView()` 先看本地 `index.html` 在不在。在就用本地版（虚拟主机 + `repoWebBridge` 桥接）；不在就**在软件里直接打开官方在线仓库 `https://bgi.sh/`**，窗口标题也跟着变成「昔涟 脚本仓库 | bgi.sh」。
- 桥接对象 `repoWebBridge` 只在本地页面注入——外部站点拿不到本地脚本下载能力。
- 验证：点「打开仓库」在软件内弹出 bgi.sh 的脚本仓库，左侧「Javascript 脚本 145」「地图追踪 361」，右侧脚本详情正常展开。

### 验证

- 发布版 `E:\BetterGI-Cyrene-v2` 实测：脚本仓库弹窗点「更新仓库」→ 进度条从 `拉取对象 142/16587` 一路走到完成，仓库目录里拿到 `repo.json` 与 `repo_updated.json`，`git log` 停在 `release: 索引指向本仓库压缩包地址`。
- 全程没有再出现 TLS 报错；日志里也没有「列举远程引用失败」的告警。

> 提示：这仓库一万六千多个对象，第一次拉取要几分钟，进度条不动是正常的，别中途关窗口。

---

## 第四轮改了什么（换背景 · 玻璃化）

### 一、默认背景换成新的昔涟图

| 做的事 | 细节 |
|---|---|
| 底图处理 | 原截图 1920×1080 → 裁掉左下角 `UID:104831377` → 0.4 高斯去噪 → 对比 1.06 / 饱和 1.08 → 左边缘 18% 柔和暗角 |
| 落盘 | `Resources/Images/cyrene-background.jpg`（q92，1920×1080） |
| 首页横幅 | 从画面上部重裁 `banner.jpg`（1920×384），取链条、笼栏与藤蔓，避开人物和标题抢位 |
| 不透明度 | 「主窗口自定义背景不透明度」默认 `0.35` → `0.62`，背景透出来但字不糊 |
| 生成脚本 | `E:\bgi-src\_cyrene\make_bg.py`，换图只要改脚本里的源文件再跑一次 |

### 二、文字与卡片的适配

- 主窗口背景之上盖一层"粉紫玻璃"渐变（`#170C1B`），左栏保留亮度托住导航文字，内容区压到 40% 上下，人物与藤蔓能透出来又不抢字。
- 加了一道横向 `OpacityMask`：左侧不压暗、右侧压淡，表格页没有卡片托底时也不会被人物切碎。
- 卡片从"亮色薄纱"（`#16F5D9E8`）改成"深色玻璃"：主 `#730E0912`、次级 `#520E0912`、1px 粉描边 `#33F5A8C9`，白字对比拉满。
- 首页横幅右上角是亮链条，加了自右上到左下的暗化渐变（`#B3000A12` → 透明），标题照样清楚。
- 导航栏、标题栏、开关、进度条、滚动条、下拉框统一到粉紫（Lab 色相 335）。

### 三、验证

- 实拍三页：**启程**（横幅 + 三张卡片）、**配置中心**（七组设置卡片）、**快捷键**（大表格）。文字全部可读，背景人物与笼栏清晰但不刺眼。
- 横幅里"昔涟 BetterGI / 往昔的涟漪 · 私人自用版"落在暗角一侧，链条不会穿字。

---

## 第三轮改了什么（删更新 · 换仓库地址）

### 一、更新功能整体拆除

| 拆掉的东西 | 说明 |
|---|---|
| `Service/UpdateService.cs`、`IUpdateService.cs`、`Model/UpdateOption.cs` | 整个更新服务类文件删除，启动时不再注册 |
| `View/Windows/CheckUpdateWindow.xaml(.cs)` | 更新检查窗口删除 |
| 设置页「检查更新 / 检查测试版」命令 | `CheckUpdateAsync`、`CheckUpdateAlphaAsync` 两个命令删除 |
| 托盘菜单「检查更新」命令 | `NotifyIconViewModel.CheckUpdateAsync` 删除 |
| 启动时检查兑换码更新 | `MainWindowViewModel.CheckRedeemCodeFeedsUpdateAsync` 删除（它还会顺手拉 cnb 的 codes.json） |
| 命令行启动时自动同步脚本仓库 | `ApplicationHostService` 里的 `ScriptRepoUpdater.StartAutoUpdate()` 删除 |

现在程序里没有任何"检查新版本 / 下载更新包 / 自动更新脚本"的代码路径，`StartAutoUpdate()` 一个调用点都不剩（方法本体留着但没人调）。

### 二、脚本订阅源改成自建

- 默认渠道名 `汐日仓库`，默认地址 `https://github.com/Elysia9527-1/bettergi-scripts-list`
- 原 CNB / 上游 GitHub 两个渠道从 `ScriptRepoUpdater.RepoChannels` 里删掉，只剩自建一条
- 旧配置里写着 `CNB` / `GitHub` / `GitCode` / 空值的，读进来时自动归一到 `汐日仓库`，不会两个源来回切
- 云端任务计划里涉及仓库管理的界面，官方渠道列表也只剩「汐日仓库 / 自定义」
- 网络诊断里的测试目标从 cnb.cool 改成自建仓库
- 本地仓库目录名仍叫 `bettergi-scripts-list`（只换远程地址，不动目录，旧数据不会丢）

### 三、软件仓库地址

- 关于窗：`本版仓库: Elysia9527-1/BetterGI-Cyrene`，原作/作者/协议并成一行，本版改动说明重写
- 欢迎弹窗：首行指向本版仓库；《快速上手教程》那个 bettergi.com 链接删掉，改成看本地《昔涟说明.md》；未授权售卖警示精简成一行

### 四、验证

- 整套解决方案编译通过（`dotnet msbuild BetterGenshinImpact.sln -restore -p:Configuration=Debug`，0 错误）
- 产物里已查不到 `hui-config.oss-cn-hangzhou.aliyuncs.com`、`mirrorchyan.com`、`api.github.com/repos/babalae`、`cnb.cool/bettergi/bettergi-scripts-list`、`better-genshin-impact/releases/latest`、`CheckUpdateWindow`、`BetterGI.update.exe`
- 产物里能查到 `Elysia9527-1/bettergi-scripts-list`、`汐日仓库`、`Elysia9527-1/BetterGI-Cyrene`

---

## 第二轮改了什么（去原版味）

### 一、删掉的功能与入口

| 删掉的东西 | 原因 |
|---|---|
| 导航：任务计划 / 新一条龙 / 执行记录 / 账户 / 狛荷屋(test) | 整套 Pulonia 云端任务计划体系，要登录 + 云同步 |
| 托盘菜单「检查更新」 | 私人版自己换文件，不要上游更新 |
| 启动时自动检查更新（`CheckUpdateAsync`） | 同上 |
| 兑换码更新通知卡片 + 标题栏兑换码按钮 + 启动时抓兑换码 | 联网抓公告，不需要 |
| 「使用网络图片 / 刷新网络图片」（首页横幅右键） | 只用本地图 |
| 设置页「启动时自动更新已订阅的脚本」「命令行启动时也自动更新」 | 私人版不订阅远端脚本仓库 |
| 导航「插件」页入口 | 插件市场联网；本地插件仍按目录加载 |
| 关于页里的 B站 / 文档站 / 作者个人链接 | 只留 GPLv3 要求的署名与仓库地址 |

### 二、改名的文案（导航 → 页面内标题同步）

| 原版 | 昔涟版 |
|---|---|
| 启动 | 启程 |
| 实时触发 | 涟漪触发 |
| 独立任务 | 单曲任务 |
| 一条龙 | 往昔循环 |
| 调度器 | 涟漪调度 |
| JS 脚本 | 星轨脚本 |
| 地图追踪 | 星图追踪 |
| 录制回放 | 回响录制 |
| 辅助工具 | 星工坊 |
| 辅助操控 | 涟漪操控 |
| 按键宏 | 键灵宏 |
| 自动演奏 | 星琴演奏 |
| 悬浮小窗 | 星窗 |
| 通知 | 星讯 |
| 设置 | 配置（页面标题「配置中心」） |

首页：`BetterGI` → `昔涟 BetterGI`，副标题「往昔的涟漪 · 私人自用版」，按钮「涟漪截图器，启动♪」。
关于窗：改成「关于昔涟版」，写明基于 BetterGI、GPLv3、本版改动。

### 三、配置默认值

- `RedeemCodeCnFeedsNotificationEnabled`：`true` → `false`
- `ScriptConfig.SelectedChannelName`：空 → `汐日仓库`
- 主窗口自定义背景：`false` → `true`，不透明度 `0.35` → `0.62`（第一版起就开着，第四版换成新图）

### 四、保留没动的

游戏内的所有识别、自动任务、触发器、调度、地图追踪、键鼠录制、辅助操控、按键宏、自动演奏、快捷键、通知，以及本地多账户切换、桌面分身、云原神 WebView 实例、下载中心、手动「更新订阅脚本」按钮——都还能用。

---

## 怎么换上新版

1. 现在跑着的那个实例（`E:\BetterGI-Cyrene\BetterGI.exe`）先退出：托盘右键 → 退出。
2. 新版在 `E:\BetterGI-Cyrene-v2\`，把旧目录里的 `User\` 文件夹整个复制到新目录（配置、脚本、录制、日志都在 `User` 里）。
3. 直接跑 `E:\BetterGI-Cyrene-v2\BetterGI.exe`。
4. 确认没问题后再删旧目录。

> 千万别两个目录同时开——会抢同一个游戏窗口。

## 想改回去

- 源码在 `E:\bgi-src`，整套改动都在 `E:\bgi-src\_cyrene\cyrene-skin.patch` 里，`git checkout -- .` 就回原版。
- 原图备份：`BetterGenshinImpact\Resources\Images\_original\`。
- 重新编译：`dotnet msbuild BetterGenshinImpact.sln -restore -p:Configuration=Debug`。

```powershell
cd E:\bgi-src\BetterGenshinImpact
# 发布配置在 Properties\PublishProfiles\FolderProfile.pubxml：
# SelfContained=true / PublishSingleFile=true / RuntimeIdentifier=win-x64
dotnet publish BetterGenshinImpact.csproj -p:PublishProfile=FolderProfile `
  -p:Version=0.68.0-cyrene.4 -o E:\BetterGI-Cyrene-v2
```

> 别忘了 `-p:PublishProfile=FolderProfile`。少了它就不打单文件，会掉出一堆 dll 和 0.2 MB 的空壳 exe。
> 发布完记得清 `*.pdb`、`*.xml`，以及把 `User\config.json` 里的 `mainBackgroundOpacity` 确认是 `0.62`。

## 已知情况

- 单文件 exe 300 MB，整目录约 1.3 GB（自带 .NET 运行时；`Assets` 与 `GameTask` 两个资源目录占大头）。
- 背景图是编译进 dll 的嵌入资源，换图必须重新发布，只替换目录里的 jpg 不生效。
- 首启动会重新检测游戏窗口；截图模式默认 BitBlt，掉帧就换 WindowsGraphicsCapture。
- 插件页入口已隐藏，但插件页代码还在（不可达），里面的「检查更新」按钮不会再触发任何请求。
- `User\I18n\*.json` 里仍留着「检查更新」「版本更新」的词条——只是词表，界面上没有对应控件了。
