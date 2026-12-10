param([string]$Arq, [string]$Dir, [int]$Linhas = 45, [int]$Colunas = 40)
# Fotografa o topo de cada aba visível de uma planilha como aparece na tela do Excel (R65.10): faixa do título, rótulo da revisão,
# data, colunas novas e destaques. Uso: powershell -File excel-fotos-abas.ps1 -Arq C:\...\EAP.xlsx -Dir C:\...\fotos
# Saída: <Dir>\tela<N>.png, uma por aba visível, na ordem das abas. Abre só para leitura; não altera a planilha.
# Compare cada foto com a da revisão anterior olhando a imagem antes de entregar.
$ErrorActionPreference = 'Stop'
$xl = New-Object -ComObject Excel.Application; $xl.Visible = $false; $xl.DisplayAlerts = $false
try {
  $wb = $xl.Workbooks.Open($Arq, 0, $true)
  $i = 0; $falhas = @()
  foreach ($ws in $wb.Worksheets) {
    if ($ws.Visible -ne -1) { continue }
    $ur = $ws.UsedRange; $nc = [Math]::Min($ur.Column + $ur.Columns.Count - 1, $Colunas); $nr = [Math]::Min($ur.Row + $ur.Rows.Count - 1, $Linhas)
    $rg = $ws.Range($ws.Cells.Item(1, 1), $ws.Cells.Item($nr, $nc))
    $ok = $false
    for ($t = 1; $t -le 3 -and -not $ok; $t++) {          # a área de transferência pode estar ocupada: tenta de novo
      try {
        $rg.CopyPicture(1, 2) | Out-Null
        $co = $ws.ChartObjects().Add(0, 0, [Math]::Min($rg.Width, 4000), [Math]::Min($rg.Height, 3000))
        $co.Activate() | Out-Null; Start-Sleep -Milliseconds 400
        $co.Chart.Paste() | Out-Null
        $co.Chart.Export((Join-Path $Dir ("tela$i.png"))) | Out-Null; $co.Delete(); $ok = $true
      } catch { Start-Sleep -Milliseconds 800 }
    }
    if (-not $ok) { $falhas += $ws.Name }
    $i++
  }
  $wb.Close($false)
  if ($falhas.Count) { Write-Output ("PARCIAL $i abas · sem foto: " + ($falhas -join ', ') + " (use exportar_abas.ps1 para PDF)") } else { Write-Output "OK $i abas" }
} finally { $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl) }
