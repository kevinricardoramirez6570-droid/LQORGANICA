; Instalador Inno Setup para LQO - Little- Química Orgánica
[Setup]
AppName=LQO - Química Orgánica Didáctica
AppVersion=2.0.0
AppPublisher=Kevin Ricardo Ramírez
DefaultDirName={autopf}\LQO
DefaultGroupName=LQO
SetupIconFile=assets\icon.ico
WizardImageFile=assets\wizard.bmp
WizardSmallImageFile=assets\wizard_small.bmp
OutputDir=Output
OutputBaseFilename=LQO-Setup
Compression=lzma2
SolidCompression=yes
ChangesAssociations=yes
UninstallDisplayIcon={app}\assets\icon.ico

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "Crear acceso directo en el Escritorio"; GroupDescription: "Accesos directos:"

[Files]
Source: "dist\LQO\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
; Copia explícita de icon.ico en {app}\assets\ (PyInstaller 6 guarda datas en _internal\assets\)
Source: "assets\icon.ico"; DestDir: "{app}\assets"; Flags: ignoreversion

[Icons]
Name: "{group}\LQO - Química Orgánica"; Filename: "{app}\LQO.exe"; IconFilename: "{app}\assets\icon.ico"
Name: "{group}\Desinstalar LQO"; Filename: "{uninstallexe}"
Name: "{autodesktop}\LQO"; Filename: "{app}\LQO.exe"; IconFilename: "{app}\assets\icon.ico"; Tasks: desktopicon

[Registry]
; Asociar archivos .lqo para abrir con doble clic
Root: HKA; Subkey: "Software\Classes\.lqo"; ValueType: string; ValueName: ""; ValueData: "LQO.Project"; Flags: uninsdeletevalue
Root: HKA; Subkey: "Software\Classes\LQO.Project"; ValueType: string; ValueName: ""; ValueData: "Proyecto LQO de Química Orgánica"; Flags: uninsdeletekey
Root: HKA; Subkey: "Software\Classes\LQO.Project\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\assets\icon.ico,0"
Root: HKA; Subkey: "Software\Classes\LQO.Project\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\LQO.exe"" ""%1"""

[Run]
Filename: "{app}\LQO.exe"; Description: "Iniciar LQO ahora"; Flags: nowait postinstall skipifsilent
