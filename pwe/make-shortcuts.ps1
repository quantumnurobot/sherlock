# Creates "PWE Search Confident" shortcuts on the Desktop and in the Start menu.
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$pyw = (Get-Command pyw -ErrorAction Stop).Source
$gui = Join-Path $root 'pwe\pwe_gui.py'
$sh = New-Object -ComObject WScript.Shell
$dirs = @([Environment]::GetFolderPath('Desktop'),
          (Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs'))
foreach ($dir in $dirs) {
    $lnk = $sh.CreateShortcut((Join-Path $dir 'PWE Search Confident.lnk'))
    $lnk.TargetPath = $pyw
    $lnk.Arguments = '-3.12 "' + $gui + '"'
    $lnk.WorkingDirectory = $root
    $lnk.Description = 'PWE Search Confident'
    $lnk.Save()
    Write-Host "Created $($lnk.FullName)"
}
