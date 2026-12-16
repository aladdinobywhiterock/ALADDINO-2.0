param(
  [int]$Port = 8090,
  [string]$DbPath = "data/aladdino.db",
  [string]$ConfigPath = "config/aladdino.example.json"
)
$ErrorActionPreference = "Stop"
$env:PYTHONPATH = "src"
python -m aladdino.api.server --port $Port --db $DbPath --config $ConfigPath
