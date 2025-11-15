#include <GUIConstantsEx.au3>
#include <WindowsConstants.au3>
#include <EditConstants.au3>
#include <ScrollBarsConstants.au3>
#include <GuiListView.au3>
#include <ListViewConstants.au3>

Global $g_oShell = ObjCreate("WScript.Shell")
Global $g_hLogEdit, $g_hLV, $g_hLV_Handle
Global $g_btnRepair, $g_btnExit, $g_btnRefresh
Global $g_aDrives

Func GetRemovableDrives()
    Local $aDrives = DriveGetDrive("REMOVABLE")
    If @error Or Not IsArray($aDrives) Then Return SetError(1, 0, 0)
    Return $aDrives
EndFunc

Func LogAdd($sText)
    Local $sOld = GUICtrlRead($g_hLogEdit)
    GUICtrlSetData($g_hLogEdit, $sOld & $sText & @CRLF)
EndFunc

Func GetShortcutTarget($sLnkPath)
    If Not FileExists($sLnkPath) Then Return ""

    Local $oSc = $g_oShell.CreateShortcut($sLnkPath)
    If @error Or Not IsObj($oSc) Then Return ""
    Return $oSc.TargetPath
EndFunc

Func HeuristicRestoreHiddenData($sRoot, $sSysFolder)
    Local $h = FileFindFirstFile($sRoot & "*")
    If $h = -1 Then Return

    LogAdd("  Евристика: пошук прихованих/системних папок у корені...")

    While 1
        Local $sItem = FileFindNextFile($h)
        If @error Then ExitLoop

        If $sItem = "." Or $sItem = ".." Then ContinueLoop

        Local $sPath = $sRoot & $sItem
        Local $attr = FileGetAttrib($sPath)
        If @error Then ContinueLoop

        If Not StringInStr($attr, "D") Then ContinueLoop

        Local $sLower = StringLower($sItem)
        If $sLower = "sysvolume" _
                Or $sLower = "system volume information" _
                Or $sLower = "$recycle.bin" Then
            ContinueLoop
        EndIf

        If StringInStr($attr, "H") = 0 And StringInStr($attr, "S") = 0 Then
            ContinueLoop
        EndIf

        LogAdd("    Знайдена прихована/системна папка з даними: " & $sPath)

        Local $h2 = FileFindFirstFile($sPath & "\*")
        If $h2 <> -1 Then
            While 1
                Local $sSub = FileFindNextFile($h2)
                If @error Then ExitLoop
                If $sSub = "." Or $sSub = ".." Then ContinueLoop

                Local $src = $sPath & "\" & $sSub
                Local $dst = $sRoot & $sSub

                If FileExists($dst) Then
                    Local $attrDst = FileGetAttrib($dst)
                    If StringInStr($attrDst, "D") Then
                        DirRemove($dst, 1)
                    Else
                        FileDelete($dst)
                    EndIf
                EndIf

                LogAdd("      move: " & $src & " → " & $dst)

                Local $attrSrc = FileGetAttrib($src)
                If StringInStr($attrSrc, "D") Then
                    DirMove($src, $dst, 1)
                Else
                    FileMove($src, $dst, 1)
                EndIf
            WEnd
            FileClose($h2)
        EndIf

        LogAdd("    Видаляю приховану папку з даними: " & $sPath)
        DirRemove($sPath, 1)
    WEnd

    FileClose($h)
EndFunc

Func CleanDrive($sRoot)
    If StringRight($sRoot, 1) <> "\" Then $sRoot &= "\"
    LogAdd("Опрацьовую: " & $sRoot)

    If Not FileExists($sRoot) Then
        LogAdd("  Корінь недоступний, пропускаю.")
        Return
    EndIf

    Local $sSysFolderRoot = $sRoot & "sysvolume"
    Local $h = FileFindFirstFile($sRoot & "*.lnk")
    If $h <> -1 Then
        While True
            Local $sFile = FileFindNextFile($h)
            If @error Then ExitLoop

            Local $sLnk = $sRoot & $sFile
            LogAdd("  Ярлик: " & $sFile)

            Local $sTarget = GetShortcutTarget($sLnk)
            If $sTarget = "" Then
                LogAdd("    Target пустий або не зчитався, пропуск (буде спроба через евристику).")
                ContinueLoop
            EndIf

            LogAdd("    Target: " & $sTarget)

            If StringInStr(StringLower($sTarget), "\sysvolume\") = 0 Then
                LogAdd("    Не sysvolume → пропуск.")
                ContinueLoop
            EndIf

            LogAdd("    → Заражений ярлик!")

            Local $sBase = StringTrimRight($sFile, 4)
            Local $sDataFolder = $sRoot & $sBase
            Local $sSysFolder  = $sSysFolderRoot
            If FileExists($sDataFolder) And StringInStr(FileGetAttrib($sDataFolder), "D") Then
                LogAdd("    Переміщую файли з: " & $sDataFolder)

                Local $h2 = FileFindFirstFile($sDataFolder & "\*")
                If $h2 <> -1 Then
                    While True
                        Local $item = FileFindNextFile($h2)
                        If @error Then ExitLoop

                        If $item = "." Or $item = ".." Then ContinueLoop

                        Local $src = $sDataFolder & "\" & $item
                        Local $dst = $sRoot & $item
                        If FileExists($dst) Then
                            If StringInStr(FileGetAttrib($dst), "D") Then
                                DirRemove($dst, 1)
                            Else
                                FileDelete($dst)
                            EndIf
                        EndIf

                        LogAdd("      move: " & $src & " → " & $dst)

                        If StringInStr(FileGetAttrib($src), "D") Then
                            DirMove($src, $dst, 1)
                        Else
                            FileMove($src, $dst, 1)
                        EndIf
                    WEnd
                    FileClose($h2)
                EndIf

                LogAdd("    Видаляю папку з даними: " & $sDataFolder)
                DirRemove($sDataFolder, 1)
            Else
                LogAdd("    Папка з даними (" & $sDataFolder & ") не знайдена.")
            EndIf
            If FileExists($sSysFolder) Then
                LogAdd("    Видаляю sysvolume: " & $sSysFolder)
                DirRemove($sSysFolder, 1)
            Else
                LogAdd("    Папка sysvolume не знайдена.")
            EndIf
            LogAdd("    Видаляю ярлик: " & $sLnk)
            FileDelete($sLnk)

            LogAdd("    === Очищено (через ярлик) ===")
        WEnd

        FileClose($h)
    Else
        LogAdd("  Ярликів у корені не знайдено.")
    EndIf

    If FileExists($sSysFolderRoot) Then
        LogAdd("  Додаткова очистка: виявлено sysvolume у корені.")
        HeuristicRestoreHiddenData($sRoot, $sSysFolderRoot)

        If FileExists($sSysFolderRoot) Then
            LogAdd("  Видаляю sysvolume: " & $sSysFolderRoot)
            DirRemove($sSysFolderRoot, 1)
        EndIf
        LogAdd("  === Додаткова очистка sysvolume завершена ===")
    EndIf
EndFunc

Func RefreshDriveList()
    Local $aDrives = GetRemovableDrives()

    _GUICtrlListView_DeleteAllItems($g_hLV_Handle)
    $g_aDrives = 0

    If @error Or Not IsArray($aDrives) Or $aDrives[0] = 0 Then
        LogAdd("USB-носії не знайдено.")
        Return
    EndIf

    $g_aDrives = $aDrives

    For $i = 1 To $aDrives[0]
        Local $sDrive = $aDrives[$i] & "\"
        Local $idx = _GUICtrlListView_AddItem($g_hLV_Handle, $sDrive)
        _GUICtrlListView_SetItemChecked($g_hLV_Handle, $idx, True)
    Next

    LogAdd("Оновлено список USB-носіїв. Знайдено: " & $aDrives[0])
EndFunc

Local $W = 520, $H = 430
Local $hGUI = GUICreate("USB sysvolume Cleaner", $W, $H)
GUICtrlCreateLabel("Вибери USB-носії для відновлення:", 10, 10, 250, 20)

$g_hLV = GUICtrlCreateListView("USB-носій", 10, 30, $W - 20, 120, _
    BitOR($LVS_REPORT, $LVS_SINGLESEL, $LVS_SHOWSELALWAYS))
$g_hLV_Handle = GUICtrlGetHandle($g_hLV)
_GUICtrlListView_SetExtendedListViewStyle($g_hLV_Handle, _
    BitOR($LVS_EX_CHECKBOXES, $LVS_EX_FULLROWSELECT, $LVS_EX_GRIDLINES))

$g_btnRefresh = GUICtrlCreateButton("Оновити", 10, 160, 100, 30)
$g_btnRepair  = GUICtrlCreateButton("Виправити", 120, 160, 100, 30)
$g_btnExit    = GUICtrlCreateButton("Вихід", 230, 160, 100, 30)

GUICtrlCreateLabel("Лог:", 10, 200, 50, 20)
$g_hLogEdit = GUICtrlCreateEdit("", 10, 220, $W - 20, $H - 230, _
    BitOR($ES_AUTOVSCROLL, $WS_VSCROLL, $ES_READONLY))
GUISetState(@SW_SHOW)
RefreshDriveList()
While True
    Switch GUIGetMsg()
        Case $GUI_EVENT_CLOSE, $g_btnExit
            Exit

        Case $g_btnRefresh
            RefreshDriveList()

        Case $g_btnRepair
            GUICtrlSetState($g_btnRepair, $GUI_DISABLE)
            LogAdd("=== Починаю відновлення вибраних носіїв ===")

            If IsArray($g_aDrives) Then
                Local $iCount = _GUICtrlListView_GetItemCount($g_hLV_Handle)
                For $i = 0 To $iCount - 1
                    If _GUICtrlListView_GetItemChecked($g_hLV_Handle, $i) Then
                        Local $sDrive = _GUICtrlListView_GetItemText($g_hLV_Handle, $i)
                        CleanDrive($sDrive)
                    EndIf
                Next
            Else
                LogAdd("Немає доступних USB-носіїв для відновлення.")
            EndIf

            LogAdd("=== Відновлення завершено ===")
            GUICtrlSetState($g_btnRepair, $GUI_ENABLE)
    EndSwitch
WEnd
