$ErrorActionPreference = "Stop"
$src = "D:\Projects\CreatorOS\documentation\Complete_Project_Understanding_and_Technical_Documentation.docx"
$out = "D:\Projects\CreatorOS\documentation\_build\docx_preview.pdf"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $doc = $word.Documents.Open($src, $false, $true)
  try {
    # Refresh fields (TOC and page totals) before export.
    foreach ($f in $doc.Fields) { $f.Update() | Out-Null }
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    $doc.ExportAsFixedFormat($out, 17)
  } finally {
    $doc.Close($false)
  }
} finally {
  $word.Quit()
}
Write-Output "DOCX preview PDF written: $out"
