# Runs lessons with the project interpreter first. Does not modify PATH.
$ErrorActionPreference = 'Stop'
$candidates = @(
    (Join-Path $PSScriptRoot '.venv\Scripts\python.exe')
    (Join-Path $HOME '.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe')
)
foreach ($name in @('python.exe','py.exe')) {
    $found = Get-Command $name -ErrorAction SilentlyContinue
    if ($found -and $found.Source -notlike '*\Microsoft\WindowsApps\*') {
        $candidates += $found.Source
    }
}
foreach ($item in $candidates) {
    if (Test-Path -LiteralPath $item -PathType Leaf) {
        $env:PYTHONUTF8 = '1'
        Push-Location $PSScriptRoot
        try {
            if ($args.Count -eq 0) {
                & $item -B -X utf8 'Experiments/next_token.py'
            } else {
                & $item -B -X utf8 @args
            }
            $code = $LASTEXITCODE
        } finally { Pop-Location }
        exit $code
    }
}
throw 'Python >= 3.10 is required. See SETUP.md.'
