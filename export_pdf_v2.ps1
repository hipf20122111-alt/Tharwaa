$pptx = "C:\Users\rayan.alahmadi\Desktop\Tharwa_Deck\Tharwa_Investor_Presentation.pptx"
$pdf  = "C:\Users\rayan.alahmadi\Desktop\Tharwa_Deck\Tharwa_Investor_Presentation.pdf"

# Force-remove any stale PDF
if (Test-Path $pdf) {
    Remove-Item $pdf -Force
}

# Kill any lingering PowerPoint process from prior failed runs
Get-Process POWERPNT -ErrorAction SilentlyContinue | Stop-Process -Force

$pp = New-Object -ComObject PowerPoint.Application
$pres = $pp.Presentations.Open($pptx, $true, $false, $false)

try {
    $pres.ExportAsFixedFormat($pdf, 2)  # 2 = ppFixedFormatTypePDF
    Write-Host "Export via ExportAsFixedFormat succeeded"
} catch {
    Write-Host "ExportAsFixedFormat failed: $_"
    try {
        $pres.SaveAs($pdf, 32)
        Write-Host "Export via SaveAs succeeded"
    } catch {
        Write-Host "SaveAs also failed: $_"
    }
}

$pres.Close()
$pp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres) | Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pp) | Out-Null
[System.GC]::Collect()
[System.GC]::WaitForPendingFinalizers()

Start-Sleep -Seconds 1

if (Test-Path $pdf) {
    $info = Get-Item $pdf
    Write-Host "Exported: $($info.FullName)"
    Write-Host "Size: $([math]::Round($info.Length / 1KB, 1)) KB"
    Write-Host "Modified: $($info.LastWriteTime)"
} else {
    Write-Host "PDF not created."
}
