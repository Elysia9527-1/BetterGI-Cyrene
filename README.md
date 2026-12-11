# 昔涟 BetterGI · 往昔的涟漪

以 [BetterGI](https://github.com/babalae/better-genshin-impact)（原神自动化工具，作者 辉鸭蛋）为基础的**个人自用改版**，把界面、文案、更新行为按自己的习惯重做了一遍。

- 当前版本：`0.68.0-cyrene.7`
- 基线：BetterGI `0.68.0`
- 许可：GPLv3（与上游一致，二进制分发需附带源码，见下方「源码」一节）
- 作者：Elysia9527-1

> 这个仓库只放「私人自用」的成品与改动记录，不提供技术支持、不承诺跟进上游。

## 下载

到 [Releases](https://github.com/Elysia9527-1/BetterGI-Cyrene/releases) 下载 `BetterGI-Cyrene-Setup-*.exe` 安装即可。

- 默认安装位置：`%LOCALAPPDATA%\Programs\BetterGI-Cyrene`（程序要在自己目录里写 `User`、`log`、`Repos`，所以没往 Program Files 里塞）
- 会创建开始菜单与桌面快捷方式，自带卸载程序
- 首次启动会自己生成 `User` 目录；换机器时把旧 `User` 拷过来就能带走全部配置

## 这一版做了什么

### 视觉

- 主窗口背景换成新的昔涟图（笼中白衣粉发那张），处理成 1920×1080：裁掉游戏截图左下角 UID、0.4 高斯去噪、对比 1.06 / 饱和 1.08、左边缘 18% 柔和暗角
- 背景之上盖一层「粉紫玻璃」渐变遮罩，左栏留亮度、内容区压淡；再加一道横向 `OpacityMask`，表格页没有卡片托底也不会被人物切碎
- 卡片改成深色玻璃（`#730E0912` + 次级 `#520E0912` + 1px 粉描边），白字对比拉满
- 首页横幅重新裁切（1920×384），取画面上部的链条与藤蔓，标题落在暗角一侧
- 导航、标题栏、开关、进度条、滚动条、下拉框统一到粉紫（Lab 色相 335）

### 去原版味

- 导航改名：启程 / 涟漪触发 / 单曲任务 / 往昔循环 / 涟漪调度 / 星轨脚本 / 星图追踪 / 回响录制 / 星工坊 / 涟漪操控 / 键灵宏 / 星琴演奏 / 星窗 / 星讯 / 配置
- 删掉狛荷屋相关入口（三项日常计划 + 账户管理 + 账户记录）、插件页入口、标题栏兑换码入口、「检查更新」等
- 首页文案换成本版的：`昔涟 BetterGI` / `往昔的涟漪 · 私人自用版` / `涟漪截图器，启动♪`
- 「关于」窗口重写成昔涟版说明

### 功能

- 删除整套更新服务（`UpdateService`、`CheckUpdateWindow`、检查更新命令、启动时检查更新），程序里没有任何「检查新版本 / 下载更新包」的代码路径
- 脚本订阅源改为自建 `汐日仓库`
- 启动时不再自动同步脚本仓库

### 修好的问题

- **`could not decrypt tls message`**：原先 Git 操作无视系统代理、一律直连，在 Clash 环境下 TLS 握手被打断。现在按「设置 → 直连 → 系统代理」逐条通道重试；分支名也不再写死 `release`，改为 `release → main → master` 自适应
- **点「打开仓库」一片黑**：本地前端页面 `Assets\Web\ScriptRepo` 在当前源码里不存在。现在有本地页就用本地页，没有就在软件内打开官方在线仓库 <https://bgi.sh/>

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
dotnet publish BetterGenshinImpact.csproj -p:PublishProfile=FolderProfile `
  -p:Version=0.68.0-cyrene.7 -o <输出目录>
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
