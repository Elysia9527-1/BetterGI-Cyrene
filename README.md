# 昔涟 BetterGI · 往昔的涟漪

以 [BetterGI](https://github.com/babalae/better-genshin-impact)（原神自动化工具，作者 辉鸭蛋）为基础的**个人自用改版**，把界面、文案、更新行为按自己的习惯重做了一遍。

- 当前版本：`0.68.0-cyrene.8`
- 基线：BetterGI `0.68.0`
- 许可：GPLv3（与上游一致，二进制分发需附带源码，见下方「源码」一节）
- 作者：Elysia9527-1

> 这个仓库只放「私人自用」的成品与改动记录，不提供技术支持、不承诺跟进上游。

## 下载

到 [Releases](https://github.com/Elysia9527-1/BetterGI-Cyrene/releases) 下载 `BetterGI-Cyrene-Setup-*.exe` 安装即可。

- 已经装过旧版：下 `BetterGI-Cyrene-Update-*.zip`，解压覆盖到安装目录（User 目录别动），按包里的 delete-list.txt 删掉多余文件

- 默认安装位置：`%LOCALAPPDATA%\Programs\BetterGI-Cyrene`（程序要在自己目录里写 `User`、`log`、`Repos`，所以没往 Program Files 里塞）
- 会创建开始菜单与桌面快捷方式，自带卸载程序
- 安装包里**已经带着脚本仓库**（`Repos` 目录），装完直接订阅，第一次更新只是增量
- 首次启动会自己生成 `User` 目录；换机器时用「配置搬家」导出/导入，或直接拷 `User` 目录

## 这一版（cyrene.8）新加的

| # | 东西 | 在哪 |
|---|---|---|
| 1 | 预置脚本仓库 | 安装包自带 `Repos` |
| 2 | 自己的检查更新 | 配置 → 关于昔涟版 → 检查更新（读本仓库 Releases） |
| 3 | 文案继续去原版味 | 标题、迁移提示、桌面分身、语言项 |
| 4 | 专用首页横幅 | `Resources\Images\banner.jpg` |
| 5 | 昔涟语音（GPT-SoVITS） | 配置 → 帮助 → 昔涟语音：启动/停止/一条龙结束各念一句，服务没开就静默跳过 |
| 6 | 每日定时往昔循环 | 配置 → 每日定时往昔循环（`HH:mm`，一天一次） |
| 7 | 配置搬家 | 配置 → 导出 / 导入（`User` 目录打包成 zip） |
| 8 | 皮肤切换 | 配置 → 皮肤：昔涟粉 / 星夜蓝 / 樱花绯，切换立刻生效 |
| 9 | 一键出包 | `build-cyrene.ps1` |
| 10 | 增量更新包 | `make-update-package.ps1` |
| 11 | GitHub Actions | 工作流放在 `.github/workflows-disabled/build.yml`（本机令牌没有 `workflow` 权限，改用网页改名启用；源码在仓库里才会构建） |

## 视觉

- 主窗口背景是新的昔涟图（笼中白衣粉发那张），1920×1080：裁掉游戏截图左下角 UID、0.4 高斯去噪、对比 1.06 / 饱和 1.08、左边缘 18% 柔和暗角
- 背景之上盖一层「粉紫玻璃」渐变遮罩，左栏留亮度、内容区压淡；再加一道横向 `OpacityMask`，表格页没有卡片托底也不会被人物切碎
- 卡片是深色玻璃（`#730E0912` + 次级 `#520E0912` + 1px 粉描边），白字对比拉满
- 首页横幅 1920×384：人物与笼子整体右移、左侧用白墙拉伸补足并压暗角，标题落在干净的一侧
- 导航、标题栏、开关、进度条、滚动条、下拉框统一到粉紫（Lab 色相 335），三套皮肤共用同一套令牌

## 去原版味

- 导航改名：启程 / 涟漪触发 / 单曲任务 / 往昔循环 / 涟漪调度 / 星轨脚本 / 星图追踪 / 回响录制 / 星工坊 / 涟漪操控 / 键灵宏 / 星琴演奏 / 星窗 / 星讯 / 配置
- 删掉狛荷屋相关入口（三项日常计划 + 账户管理 + 账户记录）、插件页入口、标题栏兑换码入口、上游「检查更新」
- 首页文案：`昔涟 BetterGI` / `往昔的涟漪 · 私人自用版` / `涟漪截图器，启动♪`
- 「关于」窗口重写成昔涟版说明

## 修好的问题

- **`could not decrypt tls message`**：原先 Git 操作无视系统代理、一律直连，在 Clash 环境下 TLS 握手被打断。现在按「设置 → 直连 → 系统代理」逐条通道重试；分支名也不再写死 `release`，改为 `release → main → master` 自适应
- **点「打开仓库」一片黑**：本地前端页面 `Assets\Web\ScriptRepo` 在当前源码里不存在。现在有本地页就用本地页，没有就在软件内打开官方在线仓库 <https://bgi.sh/>
- **`ProxyOptions` 是只读属性**：写进 `FetchOptions` 的对象初始化器会报 CS0200，只能拿到对象后就地赋 `ProxyType` / `Url`

## 截图

| 启程 | 配置中心 |
|---|---|
| ![启程](docs/home.png) | ![配置中心](docs/config.png) |

| 快捷键 | 脚本仓库（bgi.sh） |
|---|---|
| ![快捷键](docs/scripts.png) | ![仓库](docs/repo.png) |

## 源码

这个仓库不放完整源码（1.4 GB，且大头是上游资源）。复现方式：

1. 取上游 BetterGI `0.68.0` 源码
2. 打上本仓库的 [`cyrene-skin.patch`](cyrene-skin.patch)
3. 按下面的命令构建

```powershell
cd BetterGenshinImpact
dotnet publish BetterGenshinImpact.csproj -c Release -p:PublishProfile=FolderProfile
```

`Properties\PublishProfiles\FolderProfile.pubxml` 里是 `SelfContained=true` / `PublishSingleFile=true` / `RuntimeIdentifier=win-x64`。少了 `-p:PublishProfile=FolderProfile` 就不会打单文件，只会掉出一堆 dll 和一个 0.2 MB 的空壳 exe。

## 已知情况

- 单文件 exe 300 MB，安装后目录约 1.3 GB（自带 .NET 运行时）
- 背景图是编译进 dll 的嵌入资源，换图必须重新构建
- 仓库索引一万六千多个对象，第一次「更新仓库」要几分钟，进度条不动是正常的
- 「正版登录」需要自填 `User\Pcx\ms-client-id.txt`，本版没有内置 Azure Client ID
- 插件页入口已隐藏，插件代码仍在但不可达

## 许可

本项目基于 BetterGI，遵循 **GNU General Public License v3.0**，见 [LICENSE](LICENSE)。二次分发请同样开源，并保留原作者署名。
