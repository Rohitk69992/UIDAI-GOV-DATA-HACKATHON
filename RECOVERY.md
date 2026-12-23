# UIDAI-GOV-DATA-HACKATHON recovery

The Streamlit dashboard consumes geographic strategy and execution tables produced by the Aadhaar analysis notebooks.

## Source record for 2026-12-23

[UIDAI-GOV-DATA-HACKATHON](https://github.com/Rohitk69992/UIDAI-GOV-DATA-HACKATHON) on `main` at `e33a716f5d4fe3989cd01d7b1d37aee790020f83` is the inspected source before this guide. Source date 2026-10-07T17:15:24+05:30. A commit identifies source, not a last known passing build.

The audit used the remote tree. A corresponding working Git checkout was not verified. Private runtime settings and local-only progress remain unknown.

## Fresh Windows checkout

Install Git for Windows and PowerShell. Authenticate with an authorized account using Git Credential Manager. Install Python with the Windows launcher. Use 3.11 as a reconstruction baseline unless the project manifest specifies otherwise. Start in a new parent directory. Review storage and network requirements before fetching a full clone. Stop after any failed command.

```powershell
$source = "e33a716f5d4fe3989cd01d7b1d37aee790020f83"
git clone --branch main https://github.com/Rohitk69992/UIDAI-GOV-DATA-HACKATHON.git UIDAI-GOV-DATA-HACKATHON
if ($LASTEXITCODE) { throw "Clone failed" }
Set-Location UIDAI-GOV-DATA-HACKATHON
git switch -c recovery-$($source.Substring(0,8)) $source
if ($LASTEXITCODE -or (git rev-parse HEAD) -ne $source) { throw "Source check failed" }
git status --short
```

## Dependencies and private inputs

GitHub language inventory includes Jupyter Notebook, Python. No complete version lock was identified. Do not commit recovered settings or data. Use a separate encrypted store for irreplaceable inputs. No external backup ID or validated restore was established.

The dashboard reads three CSVs under outputs but the snapshot stores them at the root. Stage copies in a fresh directory. Preserve the original source batches, geographic normalization rules and executed notebooks separately. The dashboard imports ReportLab to produce PDFs. Install it even if the analysis notebooks are not needed. Notebook imports also include NumPy, Seaborn, scikit-learn, RapidFuzz, Matplotlib and ReportLab. Their versions and the raw input release are unverified.

## Rebuild the environment

Work in a new checkout. Review package scripts before installation. Use the same PowerShell session for the checks below.

```powershell
py -3.11 -m venv .recovery-venv
. .\.recovery-venv\Scripts\Activate.ps1
python -m pip install streamlit plotly pandas requests reportlab
```

## Checks and startup

Run checks first.

```powershell
if (!(Test-Path outputs)) { New-Item -ItemType Directory outputs | Out-Null }
foreach ($f in "state_strategy.csv","district_strategy.csv","execution_queue.csv") {
  if (!(Test-Path (Join-Path outputs $f))) { Copy-Item $f outputs }
}
python -m pip check
```

Continue with the following commands after resolving the prerequisites above.

```powershell
python -m streamlit run dashboard.py --server.address 127.0.0.1
```

## Next development task

Inspect dashboard.py and reconcile the state and district totals against the three restored files. Review the adhaar notebooks before acquiring original inputs. No automated test suite was identified.

## Verification and troubleshooting

PARTIALLY VERIFIED. The default branch, source object, tracked paths and available implementation were inspected. Runtime behavior and the last fully working state are unverified. All other installation, service, data recovery and test steps are DOCUMENTED BUT NOT EXECUTED. If a file is missing, compare git ls-tree -r --name-only HEAD with the expected path and check the private manifest. On version conflicts, compare the active runtime and dependency pins before changing any lockfile. Preserve the failing copy and diagnostic output privately.
