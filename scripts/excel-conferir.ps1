param([string]$Cfg)
# Conferência de uma planilha pelo Excel (COM), numa instância própria e invisível, sobre uma CÓPIA em %TEMP%:
# recalcula tudo, lê as células pedidas, conta erros de fórmula e vínculos externos e exporta abas em PDF.
# Entrada (JSON, UTF-8): {"arq": "C:\\...xlsx", "celulas": ["Aba!A1", ...], "pdf": [{"aba_contem": "Dashboard", "saida": "C:\\...pdf"}],
#                         "saida_json": "C:\\...json"}. Nomes de aba com acento ficam no JSON (não na linha de comando).
$ErrorActionPreference = 'Stop'
if (-not ('FiltroExcelConf' -as [type])) {
Add-Type -TypeDefinition @"
using System; using System.Runtime.InteropServices;
[ComImport, Guid("00000016-0000-0000-C000-000000000046"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IOleMessageFilterConf { [PreserveSig] int HandleInComingCall(int a, IntPtr b, int c, IntPtr d); [PreserveSig] int RetryRejectedCall(IntPtr a, int b, int c); [PreserveSig] int MessagePending(IntPtr a, int b, int c); }
public class FiltroExcelConf : IOleMessageFilterConf {
  [DllImport("Ole32.dll")] private static extern int CoRegisterMessageFilter(IOleMessageFilterConf n, out IOleMessageFilterConf o);
  public static void Registrar() { IOleMessageFilterConf o; CoRegisterMessageFilter(new FiltroExcelConf(), out o); }
  int IOleMessageFilterConf.HandleInComingCall(int a, IntPtr b, int c, IntPtr d) { return 0; }
  int IOleMessageFilterConf.RetryRejectedCall(IntPtr a, int b, int c) { if (c == 2 && b < 120000) return 200; return -1; }
  int IOleMessageFilterConf.MessagePending(IntPtr a, int b, int c) { return 2; }
}
"@
}
[FiltroExcelConf]::Registrar()
$C = Get-Content -Raw -Encoding UTF8 $Cfg | ConvertFrom-Json
$tmp = Join-Path $env:TEMP ("conf_" + [guid]::NewGuid().ToString('N') + [IO.Path]::GetExtension($C.arq))
Copy-Item -Force $C.arq $tmp
$res = [ordered]@{}
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.AskToUpdateLinks = $false
try {
  $wb = $xl.Workbooks.Open($tmp, 0, $true)
  if ($null -eq $wb) { throw "não abriu $($C.arq)" }
  $xl.CalculateFull()
  foreach ($ref in @($C.celulas)) {
    $i = $ref.LastIndexOf('!'); $ws = $wb.Worksheets.Item($ref.Substring(0, $i))
    $res[$ref] = $ws.Range($ref.Substring($i + 1)).Value2
  }
  $erros = [ordered]@{}; $n = 0
  foreach ($ws in $wb.Worksheets) {
    try { $e = $ws.UsedRange.SpecialCells(-4123, 16); $erros[$ws.Name] = $e.Address($false, $false); $n += $e.Count } catch {}
  }
  $res['_erros_de_formula'] = $n; $res['_erros_onde'] = $erros
  $ls = $wb.LinkSources(1); if ($ls) { $res['_vinculos'] = @($ls).Count } else { $res['_vinculos'] = 0 }
  $res['_abas'] = @($wb.Worksheets | ForEach-Object { $_.Name })
  foreach ($p in @($C.pdf)) {
    if ($null -eq $p) { continue }
    $alvo = $null; foreach ($ws in $wb.Worksheets) { if ($ws.Name -like "*$($p.aba_contem)*") { $alvo = $ws; break } }
    if ($null -eq $alvo) { $res["_pdf_" + $p.aba_contem] = 'aba não encontrada'; continue }
    try { $alvo.ExportAsFixedFormat(0, $p.saida); $res["_pdf_" + $p.aba_contem] = $p.saida } catch { $res["_pdf_" + $p.aba_contem] = "falhou: " + $_.Exception.Message }
  }
  $wb.Close($false)
} catch { $res['_falha'] = $_.Exception.Message }
finally { $xl.Quit(); [System.Runtime.Interopservices.Marshal]::ReleaseComObject($xl) | Out-Null; Remove-Item -Force $tmp -ErrorAction SilentlyContinue }
$js = $res | ConvertTo-Json -Depth 4
[IO.File]::WriteAllText($C.saida_json, $js, (New-Object System.Text.UTF8Encoding($false)))
"OK"
