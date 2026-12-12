; 昔涟 BetterGI · 私人自用版 安装脚本（Inno Setup 6）
; 编译：ISCC.exe /Qp cyrene-setup.iss

#define MyAppName "昔涟 BetterGI"
#define MyAppVersion "0.68.0-cyrene.8"
#define MyAppPublisher "Elysia9527-1"
#define MyAppURL "https://github.com/Elysia9527-1/BetterGI-Cyrene"
#define MyAppExeName "BetterGI.exe"
#define SrcDir "E:\BetterGI-Cyrene-v2"

[Setup]
AppId={{9E0D5B1A-7C3F-4E2B-9A51-C1E7E5A7B001}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}/releases
; 装到用户目录：程序要在自己目录里写 User、log、Repos，系统目录会因权限不足出错
DefaultDirName={localappdata}\Programs\BetterGI-Cyrene
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=E:\bgi-src\_cyrene\dist
OutputBaseFilename=BetterGI-Cyrene-Setup-{#MyAppVersion}
SetupIconFile=E:\bgi-src\BetterGenshinImpact\Resources\Images\logo.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
ShowLanguageDialog=no
VersionInfoVersion=0.68.0.8
VersionInfoCompany={#MyAppPublisher}
VersionInfoDescription={#MyAppName} 安装程序
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion=0.68.0

[Languages]
Name: "cn"; MessagesFile: "E:\bgi-src\_cyrene\dist\ChineseSimplified.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
; 不打包 User（个人配置/脚本）、log、Repos（本地仓库缓存，首次打开会自动拉）
Source: "{#SrcDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "User,User\*,log,log\*,*.log,*.pdb"

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\log"
Type: filesandordirs; Name: "{app}\Repos"
