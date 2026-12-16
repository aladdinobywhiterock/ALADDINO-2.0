$ErrorActionPreference = "Stop"
$env:PYTHONPATH = "src"
python -m pytest -v
