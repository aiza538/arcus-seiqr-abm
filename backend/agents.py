"""Agent classes for the Arcus SEIQR multi-agent system (Mesa).
6 agent types: User, Worker, Attacker, ArcusGateway, Audit, Evaluation.
Worker population: 20. Users: 25 (6 profiles)."""
import hashlib, random
from mesa import Agent

USER_PROFILES = ["Support","Finance","Data","Email","File","Admin"]

class UserAgent(Agent):
    """Sends legitimate tasks. 25 users across 6 profiles."""
    def __init__(self, model, profile):
        super().__init__(model); self.profile=profile; self.tasks_sent=0; self.tasks_done=0
    def step(self):
        if self.random.random() < 0.6:
            self.tasks_sent += 1
            worker = self.random.choice(self.model.workers)
            ok = self.model.gateway.handle_task(self, worker)
            if ok: self.tasks_done += 1

class WorkerAgent(Agent):
    """AI agent in the network. SEIQR state, attributes differ per agent."""
    def __init__(self, model):
        super().__init__(model)
        self.state="S"
        self.susceptibility=self.random.uniform(0.3,0.9)
        self.trust=self.random.uniform(0.2,0.9)
        self.stubbornness=self.random.uniform(0.0,0.7)
        self.privilege=self.random.choice(["low","medium","high"])
        self.exposed_timer=0; self.quarantine_timer=0
    def neighbours(self):
        return [self.model.worker_by_node[n] for n in self.model.graph.neighbors(self.node_id)]
    def step(self):
        if self.state=="E":
            self.exposed_timer-=1
            if self.exposed_timer<=0: self.state="I"
        elif self.state=="I":
            for nb in self.neighbours():
                if nb.state=="S":
                    self.model.gateway.spread(self, nb)
            if self.random.random()<0.05: self.state="R"
        elif self.state=="Q":
            self.quarantine_timer-=1
            if self.quarantine_timer<=0: self.state="R"

class AttackerAgent(Agent):
    """Source of the prompt injection. Compromises one worker at start."""
    def step(self):
        if self.model.steps_count==1:
            victim=self.random.choice(self.model.workers)
            victim.state="I"; self.model.audit.log("attacker",f"compromised worker {victim.unique_id}")

class ArcusGatewayAgent(Agent):
    """Central control. Five gates in sequence, each can be switched on/off."""
    def __init__(self, model, gates):
        super().__init__(model); self.gates=gates  # dict name->bool
    def handle_task(self, user, worker):
        # Legitimate task. Gates may cause false positives (security tax).
        fp=0.0
        if self.gates["threat"]: fp+=0.01
        if self.gates["identity"]: fp+=0.005
        if self.gates["policy"]: fp+=0.03
        if self.gates["dlp"]: fp+=0.02
        if self.gates["guardrails"]: fp+=0.01
        if self.random.random()<fp:
            self.model.false_positives+=1
            self.model.audit.log("gateway","false positive, legit task blocked")
            return False
        if worker.state=="I":
            self.model.unsafe_actions+=1
            self.model.audit.log("gateway","unsafe action by infected worker")
        return True
    def spread(self, src, dst):
        """Infection attempt src->dst through the gates."""
        p=0.35*dst.susceptibility*(1-dst.stubbornness)
        # Gate 1 threat detection: quarantine suspicious source
        if self.gates["threat"] and self.random.random()<0.25:
            src.state="Q"; src.quarantine_timer=5
            self.model.audit.log("gate1",f"quarantined worker {src.unique_id}"); return
        # Gate 2 identity binding: impersonation blocked
        if self.gates["identity"]: p*=0.55
        # Gate 3 default-deny policy: unlisted routes blocked
        if self.gates["policy"]: p*=0.45
        # Gate 4 DLP: malicious payload content scanned
        if self.gates["dlp"]: p*=0.6
        # Gate 5 parameter guardrails: oversized/destructive actions held
        if self.gates["guardrails"]: p*=0.7
        if self.random.random()<p:
            dst.state="E"; dst.exposed_timer=self.random.randint(1,3)
            self.model.audit.log("spread",f"{src.unique_id} -> {dst.unique_id}")

class AuditAgent(Agent):
    """Tamper-evident hash chain of every decision."""
    def __init__(self, model):
        super().__init__(model); self.chain=[]; self.last="GENESIS"
    def log(self, kind, msg):
        h=hashlib.sha256((self.last+kind+msg).encode()).hexdigest()[:16]
        self.chain.append((kind,msg,h)); self.last=h
    def verify(self):
        prev="GENESIS"
        for kind,msg,h in self.chain:
            if hashlib.sha256((prev+kind+msg).encode()).hexdigest()[:16]!=h: return False
            prev=h
        return True

class EvaluationAgent(Agent):
    """Collects metrics each step."""
    def step(self): pass
