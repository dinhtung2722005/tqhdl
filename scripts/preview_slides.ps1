$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$outputDir = Join-Path $projectRoot 'reports\slides_preview'
New-Item -ItemType Directory -Path $outputDir -Force | Out-Null
$powerpoint = $null
$presentation = $null
try {
    $powerpoint = New-Object -ComObject PowerPoint.Application
    $presentation = $powerpoint.Presentations.Open((Join-Path $projectRoot 'reports\slides.pptx'), -1, 0, 0)
    for ($index = 1; $index -le $presentation.Slides.Count; $index++) {
        $slidePath = Join-Path $outputDir ('slide_{0:D2}.png' -f $index)
        $presentation.Slides.Item($index).Export($slidePath, 'PNG', 1600, 900)
    }
    Write-Output ('Rendered ' + $presentation.Slides.Count + ' native PowerPoint slide previews.')
} finally {
    if ($null -ne $presentation) { $presentation.Close() }
    if ($null -ne $powerpoint) { $powerpoint.Quit() }
    if ($null -ne $presentation) { [System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($presentation) | Out-Null }
    if ($null -ne $powerpoint) { [System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($powerpoint) | Out-Null }
}
