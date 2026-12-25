# The package on a Windows computer without the game: its core tests, the setup window, and the console ROM running with an
# empty disc, which is this program's translated code at work. Pictures and logs go to -Results.
param([Parameter(Mandatory)][string]$Package, [Parameter(Mandatory)][string]$Results)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing, System.Windows.Forms

$Results = (New-Item -ItemType Directory -Force $Results).FullName
# A folder with a space and a Polish letter, as some players have.
$place = Join-Path $env:RUNNER_TEMP "$([char]0x0141)ukasz AVPE"
Expand-Archive (Join-Path $Package 'AVPE-windows-x86_64.zip') $place
$program = Join-Path $place 'AVPE\AVPE.exe'

function Save-Picture([string]$name) {
    $screen = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $picture = [System.Drawing.Bitmap]::new($screen.Width, $screen.Height)
    [System.Drawing.Graphics]::FromImage($picture).CopyFromScreen($screen.Location, [System.Drawing.Point]::Empty, $screen.Size)
    $picture.Save((Join-Path $Results "$name.png"))
}

# Starts the program, waits for its window, takes a picture some seconds later and closes it as a player would.
function Watch-Program([string]$name, [string[]]$arguments, [int]$seconds) {
    $options = @{ FilePath = $program; PassThru = $true }
    if ($arguments) { $options.ArgumentList = $arguments }
    $process = Start-Process @options
    $null = $process.Handle # or its exit code is not kept
    $deadline = (Get-Date).AddSeconds(60)
    while (-not $process.HasExited -and $process.MainWindowHandle -eq 0 -and (Get-Date) -lt $deadline) {
        Start-Sleep -Milliseconds 500
        $process.Refresh()
    }
    if (-not $process.HasExited) { Start-Sleep $seconds }
    Save-Picture $name
    if ($process.HasExited) { throw "${name}: the program ended by itself with $($process.ExitCode)" }
    $process.Refresh()
    Write-Host "${name}: window '$($process.MainWindowTitle)', $([int]($process.WorkingSet64 / 1MB)) MB"
    if ($process.MainWindowHandle -eq 0) { $process.Kill(); throw "${name}: no window" }
    $null = $process.CloseMainWindow()
    if (-not $process.WaitForExit(30000)) { Save-Picture "$name-open"; $process.Kill(); throw "${name}: it did not close" }
    if ($process.ExitCode -ne 0) { throw "${name}: closed with $($process.ExitCode)" }
}

# It reads the program's own resources.
$tests = (Resolve-Path (Join-Path $Package 'core_test.exe')).Path
Push-Location (Split-Path $program)
& $tests *> (Join-Path $Results 'core_test.txt')
$failed = $LASTEXITCODE
Pop-Location
Get-Content (Join-Path $Results 'core_test.txt') -Tail 8
if ($failed -ne 0) { throw "core_test ended with $failed" }

Watch-Program 'setup' @() 8
$data = Join-Path $env:LOCALAPPDATA 'AVPE'
if (-not (Test-Path $data)) { throw "no data folder at $data" }

$disc = Join-Path $env:RUNNER_TEMP 'empty.iso'
[System.IO.File]::WriteAllBytes($disc, [byte[]]::new(4MB))
$log = Join-Path $Results 'console-rom.txt'
try { Watch-Program 'console-rom' @('-logfile', "`"$log`"", "`"$disc`"") 30 }
finally { if (Test-Path $log) { Get-Content $log -Tail 40 } }
