param([string]$Src, [string]$Out, [string]$Ops)
# Aplica operações (JSON) numa planilha pelo Excel (COM), preservando formatação e extensões.
# ATENÇÃO: variáveis do PowerShell não diferenciam maiúsculas — não reutilizar $src/$out/$ops (são os parâmetros tipados).
$ErrorActionPreference = 'Stop'
# Filtro de mensagens COM: pasta pesada deixa o Excel "ocupado" e a chamada volta RPC_E_CALL_REJECTED (0x80010001);
# o filtro repete a chamada por até 120 s. Padrão de automação do Office (Obra M, 18/10/2026, R31.29).
if (-not ('FiltroExcelOps' -as [type])) {
Add-Type -TypeDefinition @"
using System; using System.Runtime.InteropServices;
[ComImport, Guid("00000016-0000-0000-C000-000000000046"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IOleMessageFilterOps { [PreserveSig] int HandleInComingCall(int a, IntPtr b, int c, IntPtr d); [PreserveSig] int RetryRejectedCall(IntPtr a, int b, int c); [PreserveSig] int MessagePending(IntPtr a, int b, int c); }
public class FiltroExcelOps : IOleMessageFilterOps {
  [DllImport("Ole32.dll")] private static extern int CoRegisterMessageFilter(IOleMessageFilterOps n, out IOleMessageFilterOps o);
  public static void Registrar() { IOleMessageFilterOps o; CoRegisterMessageFilter(new FiltroExcelOps(), out o); }
  int IOleMessageFilterOps.HandleInComingCall(int a, IntPtr b, int c, IntPtr d) { return 0; }
  int IOleMessageFilterOps.RetryRejectedCall(IntPtr a, int b, int c) { if (c == 2 && b < 120000) return 200; return -1; }
  int IOleMessageFilterOps.MessagePending(IntPtr a, int b, int c) { return 2; }
}
"@
}
[FiltroExcelOps]::Registrar()
$raw = Get-Content -Raw -Encoding UTF8 $Ops | ConvertFrom-Json
$opList = @($raw | ForEach-Object { $_ })
Copy-Item -Force $Src $Out
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.AskToUpdateLinks = $false
$wb = $xl.Workbooks.Open($Out, 0, $false)
$xl.Calculation = -4135   # manual durante a escrita
$log = @()
try {
  foreach ($op in $opList) {
    switch ($op.type) {
      'changelink' {
        foreach ($l in $wb.LinkSources(1)) {
          if ($l -like "*$($op.match)*") { $wb.ChangeLink($l, $wb.FullName, 1); $log += "changelink: $l" }
        }
      }
      'insert_row' {
        $ws = $wb.Worksheets.Item($op.sheet)
        $ws.Rows($op.row).Insert(-4121, 0) | Out-Null          # desloca para baixo, formato de cima
        $ws.Rows($op.copy_from).Copy($ws.Rows($op.row)) | Out-Null   # sem área de transferência
        $ws.Rows($op.row).ClearContents() | Out-Null
        $ws.Rows($op.row).ClearComments() | Out-Null              # linha nova nasce sem comentários (Copy leva os de cima)
        $log += "insert_row: $($op.sheet) $($op.row)"
      }
      'comment' {
        # troca só o comentário (valor/fórmula da célula intactos)
        $c = $wb.Worksheets.Item($op.sheet).Range($op.cell)
        if ($c.Comment) { $c.Comment.Delete() }
        if ($op.comment) {
          $cm = $c.AddComment([string]$op.comment)
          $cm.Shape.TextFrame.AutoSize = $true
          $cm.Shape.Width = 300
        }
      }
      'delete_row' {
        $wb.Worksheets.Item($op.sheet).Rows($op.row).Delete(-4162) | Out-Null   # desloca para cima
        $log += "delete_row: $($op.sheet) $($op.row)"
      }
      'import_sheet' {
        # aba montada fora (ex.: dashboard em openpyxl): copia para cá e religa as fórmulas à própria pasta
        # cópia local: arquivo em \\wsl.localhost abre em Modo Protegido e Open() devolve nulo
        $tmp = Join-Path $env:TEMP ("imp_" + [guid]::NewGuid().ToString('N') + [IO.Path]::GetExtension($op.from))
        Copy-Item -Force $op.from $tmp
        $impWb = $xl.Workbooks.Open($tmp, 0, $true)
        if ($null -eq $impWb) { throw "import_sheet: não abriu $($op.from)" }
        $impName = $impWb.Name
        $after = $wb.Worksheets.Item($op.after)
        if ($op.replace) { foreach ($s in @($wb.Worksheets)) { if ($s.Name -eq $op.name) { $s.Delete() } } }
        $impWb.Worksheets.Item($op.name).Copy([System.Reflection.Missing]::Value, $after)
        $impWb.Close($false); Remove-Item -Force $tmp
        foreach ($l in @($wb.LinkSources(1))) { if ($l -like "*$impName") { $wb.ChangeLink($l, $wb.FullName, 1) } }
        # vínculo que sobrar para o temporário (órfão: nenhuma fórmula aponta para ele) faria o Excel pedir "atualizar vínculos" ao abrir
        foreach ($l in @($wb.LinkSources(1))) { if ($l -like "*imp_*") { $wb.BreakLink($l, 1); $log += "breaklink: $l" } }
        $log += "import_sheet: $($op.name)"
      }
      'copy_format_cols' {
        $ws = $wb.Worksheets.Item($op.sheet)
        $ws.Columns($op.from).Copy($ws.Columns($op.to)) | Out-Null
        $ws.Columns($op.to).ClearContents() | Out-Null
        $ws.Columns($op.to).Hidden = $false
        if ($op.width) { $ws.Columns($op.to).ColumnWidth = $op.width }
      }
      'unhide_col' { $wb.Worksheets.Item($op.sheet).Columns($op.col).Hidden = $false }
      'col_width' {   # largura (e, opcional, fonte cinza em itálico — coluna auxiliar) de uma coluna; Range("X1").EntireColumn (R30.5)
        $cl = $wb.Worksheets.Item($op.sheet).Range("$($op.col)1").EntireColumn; $cl.ColumnWidth = [double]$op.width
        if ($op.aux) { $r = $wb.Worksheets.Item($op.sheet).Range("$($op.col)$($op.from_row):$($op.col)$($op.to_row)"); $r.Font.Italic = $true; $r.Font.Color = 0x8B7464 }
      }
      'set' {
        $ws = $wb.Worksheets.Item($op.sheet); $c = $ws.Range($op.cell)
        if ($op.format_from) { $ws.Range($op.format_from).Copy($c) | Out-Null }   # opcional: formato da célula vizinha (copia tudo; o valor vem logo abaixo)
        if ($null -ne $op.formula) { $c.Formula = [string]$op.formula }
        elseif ($null -ne $op.value) {
          $v = $op.value
          if ($v -is [string]) { $c.Value2 = [string]$v } else { $c.Value2 = [double]$v }
        }
        else { $c.ClearContents() | Out-Null }
        if ($op.numfmt) { $c.NumberFormat = $op.numfmt }
        if ($op.comment) {
          if ($c.Comment) { $c.Comment.Delete() }
          $cm = $c.AddComment([string]$op.comment)
          $cm.Shape.TextFrame.AutoSize = $true
          $cm.Shape.Width = 300
        }
      }
      'delete_sheet' {   # aba que a base traz e a entrega não leva (ex.: aba-ponte de outra disciplina) — Obra A R+1, 14/11/2026
        foreach ($s in @($wb.Worksheets)) { if ($s.Name -eq $op.sheet) { $s.Delete(); $log += "delete_sheet: $($op.sheet)" } }
      }
      'rename_sheet' {
        foreach ($s in @($wb.Worksheets)) { if ($s.Name -eq $op.sheet) { $s.Name = [string]$op.name; $log += "rename_sheet: $($op.sheet) -> $($op.name)" } }
      }
      'add_sheet' {
        $after = $wb.Worksheets.Item($op.after)
        $ns = $wb.Worksheets.Add([System.Reflection.Missing]::Value, $after)
        $ns.Name = $op.name
        $xl.ActiveWindow.DisplayGridlines = $false
      }
      'write_table' {
        $ws = $wb.Worksheets.Item($op.sheet)
        $ws.Cells.Font.Name = 'Calibri'; $ws.Cells.Font.Size = 10
        $ws.Range('B2').Value2 = $op.title
        $ws.Range('B2').Font.Size = 14; $ws.Range('B2').Font.Bold = $true; $ws.Range('B2').Font.Color = 0x7A513E
        $ws.Range('B3').Value2 = $op.subtitle; $ws.Range('B3').Font.Italic = $true; $ws.Range('B3').Font.Color = 0x8B7464
        $top = [int]$op.top; $nc = $op.header.Count
        for ($j = 0; $j -lt $nc; $j++) { $ws.Cells.Item($top, 2 + $j).Value2 = [string]$op.header[$j] }
        $h = $ws.Range($ws.Cells.Item($top, 2), $ws.Cells.Item($top, 1 + $nc))
        $h.Interior.Color = 0x7A513E; $h.Font.Color = 0xFFFFFF; $h.Font.Bold = $true
        $h.HorizontalAlignment = -4108; $h.VerticalAlignment = -4108; $h.RowHeight = 30; $h.WrapText = $true
        $nr = $op.rows.Count
        $body = $ws.Range($ws.Cells.Item($top + 1, 2), $ws.Cells.Item($top + $nr, 1 + $nc))
        $body.NumberFormat = '@'
        for ($i = 0; $i -lt $nr; $i++) { for ($j = 0; $j -lt $nc; $j++) {
          $ws.Cells.Item($top + 1 + $i, 2 + $j).Value2 = [string]$op.rows[$i][$j] } }
        $body.WrapText = $true; $body.VerticalAlignment = -4160
        $body.Borders.Item(12).LineStyle = 1; $body.Borders.Item(12).Color = 0xF0E8E2
        for ($i = 0; $i -lt $nr; $i += 2) {
          $ws.Range($ws.Cells.Item($top + 1 + $i, 2), $ws.Cells.Item($top + 1 + $i, 1 + $nc)).Interior.Color = 0xFAF7F5
        }
        $ws.Columns.Item(1).ColumnWidth = 2
        for ($j = 0; $j -lt $op.widths.Count; $j++) { $ws.Columns.Item(2 + $j).ColumnWidth = $op.widths[$j] }
        $ws.Activate(); $ws.Range("B$($top + 1)").Select(); $xl.ActiveWindow.FreezePanes = $true
        $ws.Range($ws.Cells.Item($top, 2), $ws.Cells.Item($top + $nr, 1 + $nc)).AutoFilter() | Out-Null
        # impressão: paisagem, uma página de largura, título repetido (Obra A R+1, 14/11/2026 — o registro saía cortado no PDF)
        $ps = $ws.PageSetup; $ps.Orientation = 2; $ps.Zoom = $false; $ps.FitToPagesWide = 1; $ps.FitToPagesTall = $false
        $ps.PrintTitleRows = "`$$($top):`$$($top)"; $ps.PrintArea = $ws.Range($ws.Cells.Item(2, 2), $ws.Cells.Item($top + $nr, 1 + $nc)).Address()
      }
      default { throw "op desconhecida: $($op.type)" }
    }
  }
  $xl.Calculation = -4105
  $wb.Application.CalculateFull()
  $wb.Save()
  "OK " + ($log -join " | ")
}
finally { $wb.Close($false); $xl.Quit(); [System.Runtime.Interopservices.Marshal]::ReleaseComObject($xl) | Out-Null }
