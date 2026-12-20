# Demo 2 — Running an Automated Evaluation Suite with LLM-as-Judge

## Setup
```bash
py -m venv venv
.\venv\Scripts\Activate.ps1      # Windows PowerShell
# source venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
copy .env.example .env           # then paste your keys
```

## Run
```bash
python dataset.py                        # create the dataset once
python demo2_evaluate.py                 # evaluate v1 and v2, print regression report
python demo2_evaluate.py --only v2-hardened
python -m streamlit run app.py           # UI
```

## Cost note
10 examples x 2 prompt versions x (1 agent call + 1 judge call) = ~40 model calls.
