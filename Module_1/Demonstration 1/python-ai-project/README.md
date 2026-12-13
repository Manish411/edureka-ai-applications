# Module 1 — Demo 1: Python AI Environment Setup Check

## Objective
Verify that a Python virtual environment is properly created, isolated, and able to execute project scripts cleanly before installing AI SDKs.

## How the Code Works
- **`src/main.py`**: Defines `main()` and prints confirmation messages under an `if __name__ == "__main__":` guard so the entry point executes only when run directly.
- **`requirements.txt` & `.env.example`**: Establish the standard project layout used across the rest of the course (`src/`, dependency manifest, and environment template).

## Environment & Prerequisites
- **Python:** 3.10+ (`.venv` recommended)
- **API Keys:** None required

## How to Run (PowerShell)
```powershell
cd "Module_1\Demonstration 1\python-ai-project"
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src\main.py
```
