# Runbook

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m connect_lab.experiments
.\.venv\Scripts\python.exe -m connect_lab --host 127.0.0.1 --port 8773
```

Tokens: `lab-analyst`, `lab-engineer`, `lab-approver`. Write jobs stay `pending_approval` until `lab-approver`.
