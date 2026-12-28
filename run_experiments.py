"""7 gate experiments x 3 topologies x 10 seeds. Real measured results."""
import pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from model import ArcusModel, GATE_NAMES
CONFIGS={"no_gates":{g:False for g in GATE_NAMES},
 "threat_only":{g:(g=="threat") for g in GATE_NAMES},
 "identity_only":{g:(g=="identity") for g in GATE_NAMES},
 "policy_only":{g:(g=="policy") for g in GATE_NAMES},
 "dlp_only":{g:(g=="dlp") for g in GATE_NAMES},
 "guardrails_only":{g:(g=="guardrails") for g in GATE_NAMES},
 "all_gates":{g:True for g in GATE_NAMES}}
rows=[]; curves={}
for topo in ["star","random_mesh","scale_free"]:
 for name,gates in CONFIGS.items():
  for seed in range(10):
   m=ArcusModel(topology=topo,gates=gates,seed=100+seed)
   res,df=m.run(60); res.update(topology=topo,config=name,seed=100+seed); rows.append(res)
   if seed==0: curves[(topo,name)]=df["I"].tolist()
df=pd.DataFrame(rows); df.to_csv("results/all_runs.csv",index=False)
summary=df.groupby(["topology","config"]).mean(numeric_only=True).round(2)
summary.to_csv("results/summary.csv"); print(summary.to_string())
# Graph 1: infection curves random_mesh
plt.figure(figsize=(10,6))
for name in CONFIGS: plt.plot(curves[("random_mesh",name)],label=name)
plt.xlabel("Step"); plt.ylabel("Infected workers (of 20)"); plt.legend(fontsize=8)
plt.title("Prompt-injection spread, random mesh, 20 workers, 25 users")
plt.tight_layout(); plt.savefig("results/infection_curves.png",dpi=200)
# Graph 2: peak by topology/config
piv=summary.reset_index().pivot(index="config",columns="topology",values="peak_infected")
piv.plot(kind="bar",figsize=(11,6)); plt.ylabel("Mean peak infected")
plt.title("Mean peak infection by gate configuration and topology")
plt.tight_layout(); plt.savefig("results/peak_by_config.png",dpi=200)
# Graph 3: security tax
tax=summary.reset_index().groupby("config")[["unsafe_actions","false_positives","legit_completion_pct"]].mean()
tax[["unsafe_actions","false_positives"]].plot(kind="bar",figsize=(10,6))
plt.ylabel("Mean count"); plt.title("Unsafe actions vs false positives (security tax)")
plt.tight_layout(); plt.savefig("results/security_tax.png",dpi=200)
print("\nSaved results/all_runs.csv, summary.csv and 3 graphs")
