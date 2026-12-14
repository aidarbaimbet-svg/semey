# Runs Part A end to end on Windows and prints the run time of each notebook.
# Usage (PowerShell, from this folder):  .\run_partA.ps1
# If scripts are blocked:  powershell -ExecutionPolicy Bypass -File .\run_partA.ps1
# Needs Python 3.10+ in the active environment and MachineLearningCSV.zip in your Downloads folder.
$zip = Join-Path $env:USERPROFILE "Downloads\MachineLearningCSV.zip"
if (-not (Test-Path $zip)) { Write-Error "Archive not found: $zip (edit the path in this script)"; exit 1 }

Write-Host "Archive MD5:" (Get-FileHash $zip -Algorithm MD5).Hash.ToLower()
Write-Host "Expected    : 4f83860afbf29cac8163854095bf6cf7"

if (-not (Test-Path "data\MachineLearningCVE")) { Expand-Archive -Path $zip -DestinationPath "data" }
$env:CICIDS_DIR = (Resolve-Path "data\MachineLearningCVE").Path
Write-Host "Data folder:" $env:CICIDS_DIR

python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Warning "Pinned versions not available here, installing unpinned packages"
    python -m pip install numpy pandas scikit-learn matplotlib joblib jupyter nbconvert ipykernel
}

foreach ($nb in "01_data_audit", "02_cleaning_splits") {
    $t = Measure-Command { python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=3000 "$nb.ipynb" }
    Write-Host ("{0}: {1:N1} min" -f $nb, $t.TotalMinutes)
}
python --version
Write-Host "Done. Check: 2,199,160 rows after cleaning and overlap 0 / 0 / 0 in notebook 02."
