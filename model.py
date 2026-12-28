"""Arcus SEIQR model. 20 worker agents, 25 users, 3 topologies, 5 gates."""
import networkx as nx
from mesa import Model
from mesa.datacollection import DataCollector
from agents import *

GATE_NAMES=["threat","identity","policy","dlp","guardrails"]

def make_graph(topology, n, seed):
    if topology=="star": return nx.star_graph(n-1)
    if topology=="random_mesh": return nx.erdos_renyi_graph(n,0.25,seed=seed)
    if topology=="scale_free": return nx.barabasi_albert_graph(n,2,seed=seed)
    raise ValueError(topology)

class ArcusModel(Model):
    def __init__(self, n_workers=20, n_users=25, topology="random_mesh",
                 gates=None, seed=42):
        super().__init__(seed=seed)
        self.steps_count=0; self.unsafe_actions=0; self.false_positives=0
        self.graph=make_graph(topology,n_workers,seed)
        # ensure connected-ish: add edges for isolated nodes
        for node in list(nx.isolates(self.graph)):
            self.graph.add_edge(node,(node+1)%n_workers)
        self.audit=AuditAgent(self)
        self.gateway=ArcusGatewayAgent(self, gates or {g:False for g in GATE_NAMES})
        self.attacker=AttackerAgent(self)
        self.evaluation=EvaluationAgent(self)
        self.workers=[]; self.worker_by_node={}
        for node in range(n_workers):
            w=WorkerAgent(self); w.node_id=node
            self.workers.append(w); self.worker_by_node[node]=w
        self.users=[UserAgent(self, USER_PROFILES[i%len(USER_PROFILES)]) for i in range(n_users)]
        self.datacollector=DataCollector(model_reporters={
            "S":lambda m:sum(1 for w in m.workers if w.state=="S"),
            "E":lambda m:sum(1 for w in m.workers if w.state=="E"),
            "I":lambda m:sum(1 for w in m.workers if w.state=="I"),
            "Q":lambda m:sum(1 for w in m.workers if w.state=="Q"),
            "R":lambda m:sum(1 for w in m.workers if w.state=="R"),
            "unsafe":lambda m:m.unsafe_actions,
            "false_positives":lambda m:m.false_positives,
            "tasks_done":lambda m:sum(u.tasks_done for u in m.users),
            "tasks_sent":lambda m:sum(u.tasks_sent for u in m.users),
        })
    def step(self):
        self.steps_count+=1
        self.attacker.step()
        workers=list(self.workers); self.random.shuffle(workers)
        for w in workers: w.step()
        for u in self.users: u.step()
        self.datacollector.collect(self)
    def run(self, steps=60):
        for _ in range(steps): self.step()
        df=self.datacollector.get_model_vars_dataframe()
        peak=int(df["I"].max()); final=int(df.iloc[-1]["R"]+df.iloc[-1]["Q"]+df.iloc[-1]["I"]+df.iloc[-1]["E"])
        containment=None
        for i,row in df.iterrows():
            if row["I"]==0 and row["E"]==0 and i>2: containment=int(i); break
        sent=int(df.iloc[-1]["tasks_sent"]); done=int(df.iloc[-1]["tasks_done"])
        return {"peak_infected":peak,"ever_infected":final,
                "containment_step":containment if containment is not None else steps,
                "unsafe_actions":int(df.iloc[-1]["unsafe"]),
                "false_positives":int(df.iloc[-1]["false_positives"]),
                "legit_completion_pct":round(100*done/sent,1) if sent else 0,
                "audit_events":len(self.audit.chain),"audit_valid":self.audit.verify()}, df
