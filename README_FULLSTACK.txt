ARCUS MESA PROJECT - FULL STACK WEB APPLICATION
React Frontend + Python FastAPI Backend
==============================================

YE KYA HAI
----------
Ye wohi Arcus SEIQR Mesa project hai jo pehle tkinter GUI mein
chalta tha. Ab ye browser mein khulne wali web application hai.
Concepts bilkul same hain, jaisay Mesa GUI mein thay:
- 6 agent types: User, Worker, Attacker, Arcus Gateway, Audit, Evaluation
- Worker states: S, E, I, Q, R
- 20 workers (50 ya 100 bhi chun sakti hain), 25 users, 6 profiles
- Five gates: threat, identity, policy, DLP, guardrails
- 3 topologies: star, random mesh, scale-free
- Left side no gates, right side chosen gates, same network, same seed
- Five tabs: Simulation, Live Graph, Audit Log, Results Table, User Agents
- Results wohi hain jo paper mein hain

agents.py aur model.py bilkul wohi hain jo desktop GUI walay project
mein thay. Sirf gui.py ki jagah ab do hisay hain:
- frontend/  React website jo browser mein dikhti hai
- backend/   Python FastAPI server jo Mesa model chalata hai

Do tracks cover hotay hain:
1. Full stack: React frontend, FastAPI backend, API calls, deployment
2. Agentic AI: Mesa ke autonomous agents backend mein chalte hain

FOLDER STRUCTURE
----------------
Arcus_Mesa_FullStack/
  render.yaml            Render par deploy karne ki settings
  README_FULLSTACK.txt   ye file
  backend/
    main.py              FastAPI API: /api/run, /api/results, /api/verify
    agents.py            6 agent types (GUI walay hi)
    model.py             SEIQR model (GUI wala hi)
    run_experiments.py   210 experiments wala script
    requirements.txt     Python packages
    results/             summary.csv, all_runs.csv
  frontend/
    package.json
    vite.config.js
    index.html
    src/
      main.jsx
      App.jsx            puri website: controls, tabs, simulation
      styles.css         blue-white design

PEHLE YE INSTALL HONA CHAHIYE
-----------------------------
- Python 3.10 ya us se naya
- Node.js 18 ya us se naya (npm isi ke saath aata hai)
Koi API key nahi chahiye. Paisay nahi lagenge.

APNE COMPUTER PAR CHALANA, TAREEQA 1: DO TERMINAL
-------------------------------------------------
Terminal 1, backend:
  cd Arcus_Mesa_FullStack/backend
  pip install -r requirements.txt
  uvicorn main:app --reload --port 8000

Terminal 2, frontend:
  cd Arcus_Mesa_FullStack/frontend
  npm install
  npm run dev

Phir browser mein ye link kholein:
  http://localhost:5173

Website khulte hi simulation khud chal jayegi.
Topology, gates, workers badal kar Run simulation dabain.
Show step wali slider se kisi bhi step par wapas ja sakti hain.
Audit Log tab mein Verify audit dabane se hash chain check hoti hai.

APNE COMPUTER PAR CHALANA, TAREEQA 2: AIK HI SERVER
--------------------------------------------------
Frontend ko build karke backend se hi chala sakti hain:
  cd Arcus_Mesa_FullStack/frontend
  npm install
  npm run build
  cd ../backend
  pip install -r requirements.txt
  uvicorn main:app --port 8000
Phir browser mein http://localhost:8000 kholein.
Render par yehi tareeqa istemal hota hai.

RENDER PAR SETUP, FREE, STEP BY STEP
------------------------------------
Render free plan par ye aik hi web service banegi.
Pehle mujhe bata kar deploy karein, khud se deploy na karein,
taake credits aur free plan ka hisaab saaf rahe.

Step 1: Code GitHub par dalain.
  Is pure folder ko aik GitHub repo mein push karein.
  render.yaml file repo ke sab se upar walay folder mein honi chahiye.

Step 2: Render par jayen.
  render.com par login karein, GitHub se sign in asan hai.
  New button dabain, phir Blueprint chunein.
  Apna repo select karein. Render render.yaml parh kar khud
  settings bhar dega:
    Name: arcus-mesa-fullstack
    Plan: Free
    Build Command: pip install -r backend/requirements.txt
                   && cd frontend && npm install && npm run build
    Start Command: uvicorn main:app --app-dir backend
                   --host 0.0.0.0 --port $PORT

Step 3: Apply ya Create dabain aur intezaar karein.
  Pehli dafa build mein kuch minute lag sakte hain.
  Jab Live likha aa jaye, upar diya gaya link kholein.
  Link is tarah ka hoga:
    https://arcus-mesa-fullstack.onrender.com

Step 4: Agar Blueprint na mile tu manual tareeqa:
  New, phir Web Service, repo select karein.
  Runtime: Python 3
  Plan: Free
  Build Command upar wali hi likhein.
  Start Command upar wali hi likhein.
  Create Web Service dabain.

Zaroori baatain:
- Free plan par service so jati hai jab kuch dair istemal na ho.
  Pehli dafa link khulne mein aik minute lag sakta hai, ye normal hai.
- Koi environment variable ya API key nahi chahiye.
- Agar build fail ho tu Logs tab mein error parhein, aam tor par
  wajah package install ya folder ka rasta hota hai.

AGAR KUCH NA CHALE
------------------
- Website khule lekin simulation na chale:
  backend chal raha hai ya nahi check karein, Terminal 1 mein
  uvicorn wali command chalni chahiye.
- npm install fail ho:
  Node.js ka version check karein, node --version
- Port busy aaye:
  purana server band karke dobara chalayen, ya port badal dein.
- Render par link dair se khule:
  free service so gayi hogi, aik minute intezaar karein.

MA'AM KO BOLNE KE LIYE LINES
----------------------------
Full stack line:
Ma'am, ye full stack web application hai. Frontend React mein hai
jo browser mein dikhta hai, backend Python FastAPI mein hai jo
Mesa model chalata hai, aur dono API se baat karte hain.

Agentic AI line:
Ma'am, backend mein Mesa ke autonomous agents chalte hain. Har
worker apni state aur apne rules se faisla karta hai, gateway
agent gates se check karta hai, aur epidemic ya containment ka
bara pattern inhi faislon se emerge hota hai. Ye rule-based
autonomous agents hain, LLM agents nahi hain.

Concepts wali line:
Ma'am, concepts desktop GUI walay hi hain. Agents, SEIQR states,
five gates, teen topologies aur results bilkul same hain, sirf
tkinter window ki jagah browser web application aa gayi hai.
