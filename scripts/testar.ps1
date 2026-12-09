# Roda uma suíte (unidade | api | ui) ou todas, com relatório HTML e JUnit XML em relatorios\.
param([string[]]$Suites = @("unidade", "api", "ui"))
Set-Location (Join-Path $PSScriptRoot "..")
$Py = ".\.venv\Scripts\python.exe"
New-Item -ItemType Directory -Force relatorios | Out-Null
$falhou = 0
foreach ($s in $Suites) {
    $extra = @()
    if ($s -eq "unidade") {
        $extra = @("--cov=treino.domain.ajuste_diario", "--cov=treino.domain.politica", "--cov=treino.domain.limites",
                   "--cov=treino.api.erros", "--cov-report=html:relatorios/cobertura", "--cov-report=term")
    }
    & $Py -m pytest -m $s @extra --html="relatorios/$s.html" --self-contained-html --junitxml="relatorios/$s.xml"
    if ($LASTEXITCODE -ne 0) { $falhou = 1 }
}
exit $falhou
