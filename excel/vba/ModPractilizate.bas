Attribute VB_Name = "ModPractilizate"
Option Explicit

' ---------------------------------------------------------------------------
' Practilizate - macros de apoyo para el workbook analítico
' Importar este módulo en Excel: Alt+F11 > Archivo > Importar archivo...
' ---------------------------------------------------------------------------

Public Sub RefrescarTodo()
    On Error GoTo Fallo
    Application.ScreenUpdating = False
    ThisWorkbook.RefreshAll
    Application.CalculateFullRebuild
    ThisWorkbook.Worksheets("Dashboard").Activate
    MsgBox "Datos, tablas dinamicas y graficos actualizados.", vbInformation, "Practilizate"
    GoTo Salir
Fallo:
    MsgBox "No se pudo refrescar: " & Err.Description, vbExclamation, "Practilizate"
Salir:
    Application.ScreenUpdating = True
End Sub

Public Sub ExportarDashboardPDF()
    Dim ruta As String
    ruta = ThisWorkbook.Path & Application.PathSeparator & "practilizate_dashboard.pdf"
    On Error GoTo Fallo
    ThisWorkbook.Worksheets("Dashboard").ExportAsFixedFormat _
        Type:=xlTypePDF, Filename:=ruta, Quality:=xlQualityStandard, _
        IncludeDocProperties:=True, IgnorePrintAreas:=False, OpenAfterPublish:=True
    MsgBox "PDF generado: " & ruta, vbInformation, "Practilizate"
    Exit Sub
Fallo:
    MsgBox "No se pudo exportar el PDF: " & Err.Description, vbExclamation, "Practilizate"
End Sub

Public Sub LimpiarFiltros()
    Dim cache As SlicerCache
    On Error Resume Next
    For Each cache In ThisWorkbook.SlicerCaches
        cache.ClearManualFilter
    Next cache
    On Error GoTo 0
    ThisWorkbook.Worksheets("Dashboard").Activate
End Sub

Public Sub FiltrarVigentes()
    On Error GoTo Fallo
    Dim cache As SlicerCache
    Set cache = ThisWorkbook.SlicerCaches("Slicer_Estado")
    cache.ClearManualFilter
    cache.SlicerItems("Vigente").Selected = True
    ThisWorkbook.Worksheets("Dashboard").Activate
    Exit Sub
Fallo:
    MsgBox "No se encontro el segmentador de Estado.", vbExclamation, "Practilizate"
End Sub

Public Sub ActualizarPortada()
    Dim ws As Worksheet
    Set ws = ThisWorkbook.Worksheets("Portada")
    ws.Range("B6").Value = Now
    ws.Range("B6").NumberFormat = "dd/mm/yyyy hh:mm"
    ws.Range("B8").Value = "Macros: RefrescarTodo, ExportarDashboardPDF, LimpiarFiltros, FiltrarVigentes"
End Sub
