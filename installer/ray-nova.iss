#ifndef AppVersion
  #define AppVersion "0.9.1"
#endif
[Setup]
AppId={{DAD59882-ED83-48BB-AF8D-8853ABF3446D}
AppName=Ray Nova
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\Ray Nova
DefaultGroupName=Ray Nova
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\release
OutputBaseFilename=RayNova-v{#AppVersion}-Windows-x64-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\RayNova.exe
CloseApplications=yes
[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked
[Files]
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\THIRD_PARTY_NOTICES.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\RayNova.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\MANUAL.md"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{group}\Ray Nova"; Filename: "{app}\RayNova.exe"
Name: "{group}\Uninstall Ray Nova"; Filename: "{uninstallexe}"
Name: "{userdesktop}\Ray Nova"; Filename: "{app}\RayNova.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\RayNova.exe"; Description: "Launch Ray Nova"; Flags: nowait postinstall skipifsilent
