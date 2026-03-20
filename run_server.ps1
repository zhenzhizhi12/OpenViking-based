$ErrorActionPreference = "Stop"

$runtimeJson = & "python" -c "import json; from repo_runtime import ensure_runtime_configs; print(json.dumps(ensure_runtime_configs(), ensure_ascii=False))"
$runtime = $runtimeJson | ConvertFrom-Json

$env:OPENVIKING_CONFIG_FILE = $runtime.ov_conf_path
$env:OPENVIKING_CLI_CONFIG_FILE = $runtime.ovcli_conf_path

Write-Host "Using config:" $env:OPENVIKING_CONFIG_FILE
Write-Host "Using cli config:" $env:OPENVIKING_CLI_CONFIG_FILE

$serverCmd = Get-Command "openviking-server" -ErrorAction SilentlyContinue
if ($serverCmd) {
	& $serverCmd.Source
	exit
}

$fallbackServerPath = & "python" -c "import sys, pathlib; print(pathlib.Path(sys.executable).parent / 'Scripts' / 'openviking-server.exe')"
if (Test-Path $fallbackServerPath) {
	& $fallbackServerPath
	exit
}

throw "Cannot find openviking-server. Please install package: python -m pip install openviking"
