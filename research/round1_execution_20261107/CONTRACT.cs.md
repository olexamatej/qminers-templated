# Round 1 aktivní exekuce

G00: koordinátor vlastní runtime.json, registrace, katalog a integrace. Neměnný DAG je research/next_round_campaign_20261107/parallel/dag.json; runtime je oddělen od výsledků trackeru. D01/G01 převzaté z 6f1d726, ne nové měření.

Vstup je jediný zamčený manifest 362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940. Workers pouze train [8661,7200000000) us. Cache obnovovat přes experiment.py cache; žádná nová registrace. Žádné final, validation, submission, síťové sdílení. Python /home/dev/projects/personal/qminers-templated/.venv/bin/python je již připravený; nikdy uv sync ve sdíleném prostředí. Engine/runner nezměněny od 6f1d726; 5ms/FIFO/fees=0/20 tick; account flat-cold-start-market-history-eof-drain-v1.

Sloty se rezervují i pro queued/preparing. Sol koordinátor + maximálně 4 pracovníci, gpt-6.1-sol/high/default. Luna maximálně 40, gpt-6-luna/xhigh/priority. Žádná delegace potomků. Replay pool počátečně 2, analytický scan pool 2, přípravy bez ekonomického čtení volné. OPENBLAS_NUM_THREADS=OMP_NUM_THREADS=MKL_NUM_THREADS=1 pro běhy.

D02 vlastní causal.py a train artefakty. Povinný vstup manifest/train interval, stop před reserve; prefix s engine a nezávislou FIFO referencí, suffix-invariance test. Společná mřížka 100ms as-of <=t s časem zdroje, missingness, mid,bid,ask,bid_qty,ask_qty,depth bid/ask levels 1..5,event OFI cumulative, market-market signed trade volume cumulative. Žádný future backfill; horizonty 100ms/1s/5s, label source <7200000000. Konkrétní rozhraní dodá D02, konzumenti zatím připraví čisté funkce a fixtures. Malé evidence v experimentu, bulk ignorované logs.

D08 vlastní standalone order management core a řízené testy; T18 a potomci kopírují přesný ověřený commit, nikoli import proměnlivého helperu. Limit běžně 20 lots, quantity 1. Registrace hypotéz hotová před měřením. Kandidáty zmrazí/publikuje koordinátor po přijetí implementace; žádný worker neměří bez explicitního povolení konkrétního uzlu.

Handoff v přiděleném experimentu/handoff.json: experiment/DAG nodes, commit, branch, changed paths, verification commands/results, artifact schema and source/hash; při measure candidate/run/request/outcome/source, čísla a limity, závěr a jeden další test. Žádné falešné PnL. Worker při chybě zachová checkpoint a skončí. Commit ověřenou identitou nejpozději 30 min; bez squash/rebase/force push.

Verification: order lifecycle/races v řízených engine příkladech; kauzalita změnou suffixu, reference a objemová bilance; runtime readiness/duplicate claims/caps/budget/terminal failures ověřit před automatizovaným dispatch. Validation zatím zavřená; cohort a numerický Dmax zmrazit později před otevřením. R25.measure nepovolené bez explicitně ověřené infrastruktury.
