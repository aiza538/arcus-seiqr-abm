# Arcus SEIQR Multi-Agent System

Containing a Prompt-Injection Epidemic in a Network of AI Agents: An Agent-Based SEIQR Model with Arcus Gateway Gates as Interventions.

This is a full-stack web application for the Agent Based Modelling course project by Asra Shaheen (2024-CS-139) and Aiza Nadeem (2024-CS-144), Department of Computer Science, University of Engineering and Technology, Lahore.

## Live deployment

- Netlify frontend: https://arcus-seiqr-abm.netlify.app
-  Render full-stack service: https://arcus-mesa-fullstack.onrender.com
The Netlify site hosts the React frontend and sends API requests to the Render backend. The Render link runs the complete frontend and backend together. Free services can sleep when idle, so the first load can take about one minute.

## What this project shows

AI agents share messages, memory and tools. If one agent is compromised by prompt injection, the malicious instruction can spread to other agents like an epidemic. This project models that spread with an SEIQR model and tests whether the five Arcus gateway gates can contain it, and what each defence costs legitimate work.

The simulation runs live in the browser, step by step. It starts paused at step 0 and begins only when the user presses **Run live simulation**. The user can pause at any step, move one step at a time, reset, and change the playback speed. Workers that change state in a step are highlighted with a black ring, and the panel states the change in English, for example: "Worker 7 changed from Exposed to Infectious."

## Main features

- 6 agent types: User, Worker, Attacker, Arcus Gateway, Audit and Evaluation
- Worker states: Susceptible, Exposed, Infectious, Quarantined and Recovered
- 20 workers by default, with 50 and 100 worker options
- 25 user agents in 6 profiles: Support, Finance, Data, Email, File and Admin
- 5 switchable Arcus gates: threat detection, identity binding, default-deny policy, data loss prevention and parameter guardrails
- 3 network topologies: star, random mesh and scale-free
- Side-by-side comparison: no gates on the left, chosen gates on the right, same network and same seed
- Live step-by-step playback with Play, Pause, Step +1, Reset and speed control
- Five tabs: Simulation, Live Graph, Audit Log, Results Table and User Agents
- Tamper-evident audit hash chain with a Verify audit action
- Measured results from 210 experiment runs: 7 configurations, 3 topologies, 10 seeds and 60 steps each

## Headline results

Random-mesh means over 10 seeds:

- No gates: peak 13.1 of 20 workers infected, 272.5 unsafe actions, 100 percent legitimate task completion
- Threat gate alone: peak 0.7 infected, containment in about 3.5 steps, 99.1 percent legitimate completion
- All five gates: peak 0.4 infected, 0.2 unsafe actions, 91.9 percent legitimate completion

The threat gate gives the best balance because quarantine removes the infectious source. All gates contain slightly better, but the drop in legitimate completion is the security tax. Parameters are illustrative rather than calibrated to a real company, and the workers are rule-based autonomous agents, not LLM agents.

## Technology

- Frontend: React and Vite
- Backend: Python, FastAPI and Mesa
- API: `/api/run`, `/api/results` and `/api/verify`
- Deployment: Render for the full-stack service, Netlify for the frontend

## Project structure

    backend/
      main.py              FastAPI API
      agents.py            6 agent types
      model.py             SEIQR Mesa model
      run_experiments.py   experiment runner
      requirements.txt     Python packages
      results/             measured result CSV files
    frontend/
      src/App.jsx          web application interface
      src/styles.css       blue and white design
      package.json         frontend packages
    render.yaml            Render deployment settings
    netlify.toml           Netlify deployment settings

## Run locally

Install Python 3.10 or newer and Node.js 18 or newer. No API key is required.

Terminal 1, backend:

    cd backend
    py -m pip install -r requirements.txt
    py -m uvicorn main:app --reload --port 8000

Terminal 2, frontend:

    cd frontend
    npm install
    npm run dev

Then open `http://localhost:5173` in the browser.

## Deployment

Render runs the complete application as one free web service. The build installs the Python packages, builds the React frontend, and starts the FastAPI backend, which also serves the built frontend.

Netlify hosts the React frontend. API requests from the Netlify site are redirected to the Render backend through `netlify.toml`, so the same Mesa model and results are used on both deployments.

Free services can sleep when idle, so the first request after a pause can take about one minute.
