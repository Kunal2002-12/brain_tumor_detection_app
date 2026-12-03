# Downloads the Linux (Python 3.11) packages from requirements.txt into wheels/,
# so `docker build` can install them without internet access.
# Use this when Docker can't reach PyPI on your network (the build hangs or times out).
# Run it again whenever requirements.txt changes.

# Don't use $ErrorActionPreference = 'Stop' here: in Windows PowerShell 5.1 it turns
# pip's harmless stderr notices into fatal errors. pip's exit code is checked instead.
Push-Location -Path $PSScriptRoot -ErrorAction Stop
try {
    # Remove old wheels so outdated versions don't pile up (keeps .gitkeep)
    Get-ChildItem -Path wheels -Filter *.whl -ErrorAction SilentlyContinue | Remove-Item -Force

    Write-Host "Downloading Linux packages into $PSScriptRoot\wheels (about 450 MB)..."
    py -m pip download -r requirements.txt -d wheels --only-binary=:all: `
        --python-version 3.11 --implementation cp --abi cp311 `
        --platform manylinux2014_x86_64 --platform manylinux_2_17_x86_64 `
        --platform manylinux_2_27_x86_64 --platform manylinux_2_28_x86_64 `
        --platform any
    if ($LASTEXITCODE -ne 0) { throw "pip download failed" }

    $count = (Get-ChildItem -Path wheels -Filter *.whl).Count
    Write-Host ""
    Write-Host "Done: $count packages in wheels\"
    Write-Host "Now build the image from the repo root:"
    Write-Host "    docker build -t brain-tumor-app Brain_App"
} finally {
    Pop-Location   # return to the folder you ran the script from
}
