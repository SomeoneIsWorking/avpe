# The package on a Windows computer without the game: its core tests, the setup window, and the console ROM running with an
# empty disc, which is this program's translated code at work and is told by the log. Pictures and logs go to -Results.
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

$tests = (Resolve-Path (Join-Path $Package 'core_test.exe')).Path
function Test-Core([string]$name, [string]$folder, [string]$filter) {
    $output = Join-Path $Results "$name.txt"
    Push-Location $folder
    & $tests "--gtest_filter=$filter" *> $output
    $failed = $LASTEXITCODE
    Pop-Location
    Get-Content $output -Tail 8
    if ($failed -ne 0) { throw "$name ended with $failed" }
    if (-not (Select-String -Path $output -Pattern '^\[  PASSED  \] [1-9]' -Quiet)) { throw "$name ran no test" }
}
# These name their folder in the system's code page, which has no Polish letter: AVPE.exe asks for UTF-8, core_test.exe does not, nor does
# the second process that GoogleTest starts for the first of them.
$plainFolder = 'EeProgram.OneCycleABlockAtDeviceSpeed:ControlChannel.*'
# The tests read the program's own resources from the folder they run in.
Test-Core 'core_test' (Split-Path $program) "-$plainFolder"
Test-Core 'core_test-plain-folder' $env:RUNNER_TEMP $plainFolder

Watch-Program 'setup' @() 8
$data = Join-Path $env:LOCALAPPDATA 'AVPE'
if (-not (Test-Path $data)) { throw "no data folder at $data" }

# An empty disc, which a player could not start: the ROM runs, finds no game, and the program says so in its own setup window.
$disc = Join-Path $env:RUNNER_TEMP 'empty.iso'
[System.IO.File]::WriteAllBytes($disc, [byte[]]::new(4MB))
$log = Join-Path $Results 'console-rom.txt'
try { Watch-Program 'console-rom' @('-logfile', "`"$log`"", "`"--unjudged-game=$disc`"") 30 }
finally { if (Test-Path $log) { Get-Content $log -Tail 40 } }
# Both of the console's processors had a part in what this line says of the disc.
if (-not (Select-String -Path $log -SimpleMatch 'found no game to start: [openbios:osd] drive' -Quiet)) { throw 'the console ROM did not run up to its look at the disc' }
