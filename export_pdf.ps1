$pptx = "C:\Users\rayan.alahmadi\Desktop\Tharwa_Deck\Tharwa_Investor_Presentation.pptx"
$pdf  = "C:\Users\rayan.alahmadi\Desktop\Tharwa_Deck\Tharwa_Investor_Presentation.pdf"

$pp = New-Object -ComObject PowerPoint.Application
# WithWindow = $false runs invisible
$pres = $pp.Presentations.Open($pptx, $true, $false, $false)

# 32 = ppSaveAsPDF
$pres.SaveAs($pdf, 32)
$pres.Close()
$pp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pp) | Out-Null

if (Test-Path $pdf) {
    Write-Host "Exported: $pdf"
    Write-Host "Size: $([math]::Round((Get-Item $pdf).Length / 1KB, 1)) KB"
}
