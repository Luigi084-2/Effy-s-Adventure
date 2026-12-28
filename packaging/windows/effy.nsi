; Installateur Windows (NSIS). Sert aussi de mise à jour : lancé avec /MAJ, il remplace l'ancienne version sans question puis relance le jeu.
Unicode true
!include "MUI2.nsh"
!include "FileFunc.nsh"
!include "x64.nsh"
!ifndef VERSION
  !define VERSION "0.0.0"
!endif
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\EffysAdventure"
Name "Effy's Adventure"
OutFile "${OUT}"
InstallDir "$PROGRAMFILES64\Effys Adventure"
RequestExecutionLevel admin
SetCompressor /SOLID lzma
BrandingText "Effy's Adventure ${VERSION}"
VIProductVersion "${VERSION}.0"
VIAddVersionKey /LANG=1036 "ProductName" "Effy's Adventure"
VIAddVersionKey /LANG=1036 "FileDescription" "Installation d'Effy's Adventure"
VIAddVersionKey /LANG=1036 "FileVersion" "${VERSION}"
VIAddVersionKey /LANG=1036 "LegalCopyright" "Luigi Laplace, GPL-3.0"
!define MUI_ICON "${SRC}\packaging\windows\effy.ico"
!define MUI_UNICON "${SRC}\packaging\windows\effy.ico"
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_TEXT "Jouer maintenant"
!define MUI_FINISHPAGE_RUN_FUNCTION Lancer
!define MUI_PAGE_CUSTOMFUNCTION_PRE SauterSiMaj
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!define MUI_PAGE_CUSTOMFUNCTION_PRE SauterSiMaj
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "French"
Var Maj
Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_ICONSTOP "Effy's Adventure demande un Windows 64 bits."
    Abort
  ${EndIf}
  SetRegView 64
  ReadRegStr $0 HKLM "${KEY}" "InstallLocation"
  ${If} $0 != ""
    StrCpy $INSTDIR $0
  ${EndIf}
  StrCpy $Maj 0
  ${GetParameters} $1
  ClearErrors
  ${GetOptions} $1 "/MAJ" $2
  ${IfNot} ${Errors}
    StrCpy $Maj 1
    SetAutoClose true
  ${EndIf}
FunctionEnd
Function SauterSiMaj
  ${If} $Maj = 1
    Abort
  ${EndIf}
FunctionEnd
Function Lancer
  ; explorer relance le jeu avec les droits normaux de l'utilisateur
  Exec '"$WINDIR\explorer.exe" "$INSTDIR\effys-adventure.exe"'
FunctionEnd
Section
  SetRegView 64
  SetShellVarContext all
  ; attend la fermeture du jeu avant de remplacer les fichiers
  StrCpy $3 0
  attendre:
    IfFileExists "$INSTDIR\effys-adventure.exe" 0 pret
    ClearErrors
    FileOpen $4 "$INSTDIR\effys-adventure.exe" a
    IfErrors 0 libre
    IntOp $3 $3 + 1
    Sleep 500
    IntCmp $3 40 occupe attendre occupe
  occupe:
    MessageBox MB_RETRYCANCEL|MB_ICONEXCLAMATION "Effy's Adventure est encore ouvert. Fermez le jeu puis réessayez." IDRETRY attendre
    Abort
  libre:
    FileClose $4
  pret:
  RMDir /r "$INSTDIR\data"
  SetOutPath "$INSTDIR"
  File "${BIN}\effys-adventure.exe"
  File "${SRC}\LICENSE"
  File "${SRC}\THIRD_PARTY.md"
  SetOutPath "$INSTDIR\data"
  File /r "${SRC}\data\*.*"
  SetOutPath "$INSTDIR"
  WriteUninstaller "$INSTDIR\desinstaller.exe"
  CreateShortcut "$SMPROGRAMS\Effy's Adventure.lnk" "$INSTDIR\effys-adventure.exe"
  ${If} $Maj = 0
    CreateShortcut "$DESKTOP\Effy's Adventure.lnk" "$INSTDIR\effys-adventure.exe"
  ${EndIf}
  WriteRegStr HKLM "${KEY}" "DisplayName" "Effy's Adventure"
  WriteRegStr HKLM "${KEY}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKLM "${KEY}" "Publisher" "Luigi Laplace"
  WriteRegStr HKLM "${KEY}" "DisplayIcon" "$INSTDIR\effys-adventure.exe"
  WriteRegStr HKLM "${KEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKLM "${KEY}" "UninstallString" '"$INSTDIR\desinstaller.exe"'
  WriteRegDWORD HKLM "${KEY}" "NoModify" 1
  WriteRegDWORD HKLM "${KEY}" "NoRepair" 1
  ${GetSize} "$INSTDIR" "/S=0K" $5 $6 $7
  WriteRegDWORD HKLM "${KEY}" "EstimatedSize" $5
SectionEnd
Function .onInstSuccess
  ${If} $Maj = 1
    Call Lancer
  ${EndIf}
FunctionEnd
Section "Uninstall"
  SetRegView 64
  SetShellVarContext all
  ; uniquement ce que l'installateur a posé (les sauvegardes restent dans le profil)
  RMDir /r "$INSTDIR\data"
  Delete "$INSTDIR\effys-adventure.exe"
  Delete "$INSTDIR\LICENSE"
  Delete "$INSTDIR\THIRD_PARTY.md"
  Delete "$INSTDIR\desinstaller.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\Effy's Adventure.lnk"
  Delete "$DESKTOP\Effy's Adventure.lnk"
  DeleteRegKey HKLM "${KEY}"
SectionEnd
