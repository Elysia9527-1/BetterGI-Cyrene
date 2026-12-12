# -*- coding: utf-8 -*-
"""从 Inno Setup 自带 Default.isl 生成一份简体中文消息文件。

只替换安装向导里最常出现的那几十条，剩下的保留英文兜底
（比缺条目直接让 ISCC 报错安全得多）。
"""
import re
from pathlib import Path

SRC = Path(r"C:\Program Files (x86)\Inno Setup 6\Default.isl")
DST = Path(r"E:\bgi-src\_cyrene\dist\ChineseSimplified.isl")

text = SRC.read_text(encoding="utf-8-sig")

text = text.replace("LanguageName=English", "LanguageName=简体中文")
text = text.replace("LanguageID=$0409", "LanguageID=$0804")
text = text.replace("LanguageCodePage=0", "LanguageCodePage=936")

# 说明：条目名一行一条，值为中文；Inno 会在需要处自动补句号，这里不重复加
MESSAGES = {
    "SetupAppTitle": "安装程序",
    "SetupWindowTitle": "安装 - %1",
    "UninstallAppTitle": "卸载",
    "UninstallAppFullTitle": "卸载 %1",
    "InformationTitle": "提示",
    "ConfirmTitle": "确认",
    "ErrorTitle": "错误",
    "ButtonBack": "< 上一步(&B)",
    "ButtonNext": "下一步(&N) >",
    "ButtonInstall": "安装(&I)",
    "ButtonOK": "确定",
    "ButtonCancel": "取消",
    "ButtonYes": "是(&Y)",
    "ButtonNo": "否(&N)",
    "ButtonFinish": "完成(&F)",
    "ButtonBrowse": "浏览(&B)...",
    "WelcomeLabel1": "欢迎使用 [name] 安装向导",
    "WelcomeLabel2": "本程序将把 [name] 安装到你的电脑上。%n%n建议关闭其它正在运行的程序后再继续安装。",
    "WizardSelectDir": "选择安装位置",
    "SelectDirDesc": "[name] 会安装到哪个文件夹？",
    "SelectDirLabel3": "安装程序将把 [name] 安装到下面的文件夹。",
    "SelectDirBrowseLabel": "要继续请点「下一步」；想装到别的文件夹就点「浏览」。",
    "DiskSpaceMBLabel": "至少需要 [mb] MB 的可用磁盘空间。",
    "WizardSelectTasks": "选择附加任务",
    "SelectTasksDesc": "安装 [name] 时还要做哪些事？",
    "SelectTasksLabel2": "安装程序可以在安装 [name] 的同时完成下面这些事，需要哪些就在前面打勾：",
    "CreateDesktopIcon": "创建桌面快捷方式(&D)",
    "AdditionalIcons": "附加快捷方式：",
    "WizardReady": "准备安装",
    "ReadyLabel1": "安装程序已经准备好，马上开始安装 [name]。",
    "ReadyLabel2a": "点「安装」开始安装；想再检查一遍设置就点「上一步」。",
    "ReadyLabel2b": "点「安装」开始安装。",
    "WizardInstalling": "正在安装",
    "InstallingLabel": "正在安装 [name]，请稍候……",
    "FinishedHeadingLabel": "[name] 安装完成",
    "FinishedLabelNoIcons": "[name] 已经安装好了。",
    "FinishedLabel": "[name] 已经安装好了，可以用开始菜单里的快捷方式启动。",
    "ClickFinish": "点「完成」结束安装。",
    "RunEntryExec": "运行 %1",
    "UninstallAppRunningError": "%1 正在运行，请先关掉它再卸载。",
    "ConfirmUninstall": "确定要卸载 %1 吗？",
    "UninstalledAll": "%1 已经从你的电脑上卸载。",
    "UninstalledMost": "%1 卸载完成。%n%n有少量文件无法删除，可以手动处理。",
    "UninstalledAndNeedsRestart": "要完成 %1 的卸载，需要重启电脑。%n%n现在就重启吗？",
    "UninstalledUninstaller": "%1 卸载完成。",
    "ExitSetupTitle": "退出安装",
    "ExitSetupMessage": "还没装完就要退出吗？%n%n以后想继续安装，重新运行安装程序即可。",
    "ConfirmDeleteSharedFileTitle": "删除共用文件",
    "ConfirmDeleteSharedFile2": "要删掉这个共用文件吗？没有别的程序在用它了，删掉不会有影响。",
    "ErrorChangingAttr": "无法修改下列文件属性：%n%1%n%n可能另一个程序正在使用它，请关闭相关程序后重试。",
    "ErrorCreatingTemp": "无法在目标文件夹里创建临时文件：%n%1",
    "ErrorReadingSource": "读取文件时出错：%n%1%n%n%2",
    "ErrorCopying": "复制文件时出错：%n%1%n%n%2",
    "ErrorCreatingDir": "无法创建文件夹：%n%1",
    "ErrorTooManyFiles": "复制时出错：目标文件夹里的文件太多了。",
    "ErrorCreateRegKey": "无法创建注册表项：%n%1%n%n系统错误：%2",
    "ErrorOpenLogFile": "无法创建安装日志文件：%n%1",
    "ErrorFileAssocFailed": "无法为 %1 建立文件关联，这一步已经跳过。",
    "ErrorAddSpace": "安装程序无法在磁盘上申请足够空间，请清理后重试。",
    "ErrorSaveSettings": "无法保存安装设置。%n%n%1",
    "ErrorTooManyFilesInDir": "无法把文件复制到文件夹「%1」，里面文件太多了。",
    "UninstallNotFound": "文件「%1」不存在，无法卸载。",
    "UninstallOpenError": "文件「%1」打不开，无法卸载。",
    "UninstallUnsupportedVer": "卸载程序不认识这个版本的卸载记录（「%1」），只能手动删除。",
    "UninstallUnknownEntry": "卸载记录里有一项看不懂（「%1」），卸载可能不完整。",
    "ConfirmUninstallNotDeleted": "安装目录里还有一些文件不归安装程序管，它们不会被删掉。%n%n要继续卸载吗？",
}

lines = text.split("\n")
out = []
in_messages = False
for line in lines:
    if line.strip().startswith("["):
        in_messages = line.strip().lower() == "[messages]"
        out.append(line)
        continue
    if in_messages:
        m = re.match(r"^([A-Za-z0-9_]+)=(.*)$", line.rstrip("\r"))
        if m and m.group(1) in MESSAGES:
            out.append(f"{m.group(1)}={MESSAGES[m.group(1)]}")
            continue
    out.append(line)

DST.write_text("\n".join(out), encoding="utf-8-sig")
print("written", DST, DST.stat().st_size, "bytes")
