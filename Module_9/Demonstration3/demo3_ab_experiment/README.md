# Demo 3 — Setting Up an A/B Experiment to Compare Two Agent Strategies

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
python dataset.py                        # create the A/B dataset once
python demo3_ab_test.py                  # run both arms, print the decision
python demo3_ab_test.py --repetitions 3  # tighter estimates, 3x the cost
python -m streamlit run app.py           # UI
```

## Arms
| Arm | How it answers | Expected trade-off |
|---|---|---|
| `single_shot` | One call, policy + order table in the prompt | Fast and cheap; guesses on unknown orders |
| `tool_agent` | Fetches policy and order facts with tools | Slower and pricier; grounded on real records |
