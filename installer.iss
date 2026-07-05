; VoltGuard kurulum betigi (Inno Setup 6)
; Derleme: ISCC.exe installer.iss  ->  installer_output\VoltGuardSetup.exe

#define AppName "VoltGuard"
#define AppExe "VoltGuard.exe"
#define AppVersion "1.0"
#define AppPublisher "Yusuf Tarlak"

[Setup]
AppId={{A3F8D2C1-5E74-4B96-9D02-6C1F8A3B7E45}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
DefaultDirName={autopf}\VoltGuard
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
OutputDir=installer_output
OutputBaseFilename=VoltGuardSetup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
; Kullanici bazli kurulum: yonetici izni istemez
PrivilegesRequired=lowest
UninstallDisplayIcon={app}\{#AppExe}
ShowLanguageDialog=yes

[Languages]
Name: "turkish"; MessagesFile: "compiler:Languages\Turkish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "german"; MessagesFile: "compiler:Languages\German.isl"
Name: "french"; MessagesFile: "compiler:Languages\French.isl"
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"
Name: "autostart"; Description: "{cm:AutoStartProgram,{#AppName}}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\{#AppExe}"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon
Name: "{userstartup}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: autostart

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; olcum verileri (CSV/JSON) silinmez
Type: files; Name: "{app}\{#AppExe}"
