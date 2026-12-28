# Arcus SEIQR Multi-Agent System (Mesa)

Containing a Prompt-Injection Epidemic in a Network of AI Agents:
An Agent-Based SEIQR Model with Arcus Gateway Gates as Interventions

Agent Based Modelling, UET Lahore
Asra Shaheen (2024-CS-139), Aiza Nadeem (2024-CS-144)
Submitted to Ma'am Rimsha Afzal

## Framework
Python Mesa, as suggested and allowed by ma'am (any framework).
Mesa is built for agent-based epidemic simulation: agent classes,
network space, scheduling and a DataCollector for repeatable
experiments. No LLM API key and no cost.

## Architecture
Hybrid: centralized, because the Arcus gateway controls all agent
communication; sequential, because every request passes through
the five gates one after another. (Lecture Final AM, Part 3.)

## Agents
6 agent types, 20 worker agents, 25 users.
1. User Agent: 25 users, 6 profiles (Support, Finance, Data,
   Email, File, Admin). Sends legitimate tasks.
2. Worker Agent: 20 AI agents in the network. SEIQR state
   (Susceptible, Exposed, Infectious, Quarantined, Recovered),
   susceptibility, trust, stubbornness, privilege.
3. Attacker Agent: compromises one worker with a prompt injection.
4. Arcus Gateway Agent: five gates in sequence, each switchable:
   threat detection and quarantine, identity binding,
   default-deny policy, DLP, parameter guardrails.
5. Audit Agent: tamper-evident hash chain of every decision.
6. Evaluation Agent: metrics through Mesa DataCollector.

## Experiments
7 configurations (no gates, each gate alone, all gates) x
3 topologies (star, random mesh, scale-free) x 10 seeds,
60 steps each. Metrics: peak infected, ever infected,
containment step, unsafe actions, false positives,
legitimate task completion (the security tax).

## Run
pip install mesa networkx matplotlib pandas
python run_experiments.py

Results are written to results/: all_runs.csv, summary.csv,
infection_curves.png, peak_by_config.png, security_tax.png.

## GUI
python gui.py

Opens a window with two simulations side by side on the same
network and seed: left with no gates, right with all five
gates. Workers are coloured by SEIQR state: green Susceptible,
yellow Exposed, red Infectious, purple Quarantined, blue
Recovered. Topology can be changed (star, random mesh,
scale-free) with Reset, and the simulation runs with Start,
Pause and Step.

## Results Summary
Without gates on a random mesh, mean peak 13.1 of 20 infected
and 272 unsafe actions. Threat detection with quarantine alone
reduced the mean peak to 0.7, contained in about 3.5 steps,
with 99.1 percent legitimate completion. All five gates gave
mean peak 0.4 but legitimate completion fell to 91.9 percent,
the security tax. Star spread slowest (peak 7.8), random mesh
fastest (13.1). The audit hash chain verified in every run.
Parameters are illustrative rather than calibrated, so results
compare interventions inside the model.

## Files
- agents.py: the 6 agent types
- model.py: network, topologies, DataCollector, run
- gui.py: side-by-side GUI, no gates vs all five gates
- run_experiments.py: 210 runs, CSVs and graphs
- results/: all_runs.csv, summary.csv, 3 graphs
