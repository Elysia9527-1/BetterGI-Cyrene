# 昔涟 BetterGI · 往昔的涟漪

把 [BetterGI](https://github.com/babalae/better-genshin-impact) 改造成**私人自用**的版本：粉紫色的界面、换了名字的菜单、预置好的脚本仓库，还有一条会说话的昔涟。

> 本仓库是改版后的**完整源码**，不是只放安装包的壳子。安装包在 [Releases](../../releases) 里。

---

## 这是什么

上游 BetterGI 是一个原神自动化工具（一条龙、自动拾取、自动剧情、地图追踪……）。这里保留它全部的能力，只把“我天天要看到的那一层”换成自己喜欢的样子：

- 登录打开就是**昔涟粉**，背景是那张粉色玻璃房间
- 菜单、按钮、提示全部换成了昔涟的说法（启程 / 涟漪触发 / 往昔循环 / 星轨脚本 / 星图追踪 / 回响录制 / 星工坊 / 星讯 / 配置）
- 检查更新、兑换码推送、订阅脚本自动同步这些**跟上游服务器有关**的东西全部摘掉，改成读本仓库的 Release
- 加了几件自用的小东西：语音念一句话、到点自动跑一轮、配置整个搬走、皮肤换色

---

## 下载

| 文件 | 说明 |
| --- | --- |
| `BetterGI-Cyrene-Setup-<版本>.exe` | 安装包，双击装完就能用 |
| `BetterGI-Cyrene-Update-<版本>.zip` | 增量更新包，解压覆盖到安装目录 |

系统要求：Windows 10 1809 以上 / Windows 11，x64。安装包自带运行时，不需要额外装 .NET。

---

## 和上游的差别

### 界面

| 项目 | 上游 | 这里 |
| --- | --- | --- |
| 程序名 | BetterGI | 昔涟 BetterGI · 往昔的涟漪 |
| 主色 | 蓝色 `#4F7EDB` | 昔涟粉 `#F5A8C9`（另有两套：星夜蓝 / 樱花绯） |
| 主窗口背景 | 可自定义 | 内置昔涟立绘，遮罩与卡片按图重新配过 |
| 首页横幅 | 上游宣传图 | 同图裁出来的专用横幅，标题压在左侧白墙上 |
| 托盘 / 图标 | 上游 | 星芒图标，多尺寸 ico |

### 功能

- **脚本仓库**：预置“汐日仓库”，LibGit2 拉取，自动在直连与系统代理之间切换
- **检查更新**：只认本仓库 Release，不再访问上游服务器
- **语音联动**：启动、结束、一条龙跑完时念一句，接本机 GPT-SoVITS（没开服务就安静跳过）
- **定时循环**：每天 HH:mm 自动跑一次，跑完自动停
- **配置搬家**：把整个 `User` 目录导出成一个 zip，换电脑导入即可
- **皮肤切换**：三种配色即时生效，不用重启
- **去掉的东西**：兑换码推送、订阅脚本自动同步、插件入口、任务队列页、一条龙页、账号记录的相关入口

### 构建与发布

- `_cyrene\build-cyrene.ps1`：一键 编译 → 发布 → 打安装包 → 打增量包，`-Publish` 直接传 Release
- 仓库带一个 GitHub Actions：**没有源码提交时自动跳过**，只有真的推了代码才构建

---

## 快速开始

1. 装好，第一次打开会弹一个欢迎框，点“确定”就行
2. 首页点「涟漪截图器，启动♪」——不启动它，其它功能都不会醒
3. 左边「星轨脚本 → 脚本仓库」，选渠道，点「一键更新订阅」
4. 「配置 → 皮肤」可以换配色；「配置 → 配置搬家」可以把整套设置打包带走

---

## 从源码构建

需要：

- .NET SDK 10（`dotnet --version` 能看到 10.x）
- [Inno Setup 6](https://jrsoftware.org/isinfo.php)（只有打安装包时才要）

```powershell
# 只编译
.\_cyrene\build-cyrene.ps1

# 编译 + 打安装包 + 打增量包
.\_cyrene\build-cyrene.ps1 -Version 0.68.0-cyrene.8

# 再顺手传到 GitHub Release（需要已登录的 gh）
.\_cyrene\build-cyrene.ps1 -Version 0.68.0-cyrene.9 -Publish
```

产物在 `_cyrene\dist\`。

编译本身还是上游那套：

```powershell
dotnet build BetterGenshinImpact\BetterGenshinImpact.csproj -c Release
```

---

## 目录说明

```
BetterGenshinImpact\            主程序
  View\Pages\                   各个页面（文案与布局都在这里改）
  Resources\Themes\CyreneTheme.xaml   昔涟主题的配色与控件样式
  Resources\Images\             背景、横幅、图标
  Service\CyreneThemeService.cs 主题应用与皮肤切换
Fischless.*\                    截图、输入、热键等底层库
Build\                          打包工具
Test\                           单元测试
Docs\                           文档与截图（上游说明见 Docs\上游README.md）
_cyrene\                        改版自己的构建脚本、安装脚本、素材生成脚本
```

---

## 常见问题

**脚本仓库拉不下来**

先看 `配置 → 网络与代理` 是不是“跟随系统代理”。拉取会先直连、失败再走代理；两个都不通时，把仓库地址换成自己的镜像即可。

**背景想换成别的图**

`配置 → 主窗口自定义背景` 打开，选图；透明度在同一张卡片里调。想彻底替换内置图，换掉 `Resources\Images\cyrene-background.jpg` 与 `banner.jpg` 后重新编译（两张图都是 1920 宽）。

**语音不响**

语音服务（GPT-SoVITS）没在本机 9880 端口运行时会静默跳过，这是设计如此，不是坏了。

---

## 许可与声明

- 本改版基于 [better-genshin-impact](https://github.com/babalae/better-genshin-impact)，遵循上游的 **GPL-3.0**，源码在此完整公开。
- 仅个人自用，不对任何第三方收费、不代练、不承诺任何效果。
- 使用自动化工具存在账号风险，请自行判断；本仓库不为任何封号、损失负责。
- 与米哈游、HoYoverse 无任何关联。

---

<div align="center">
往昔的涟漪会一直在这里，明天见。
</div>
