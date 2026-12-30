"""Arcus Mesa GUI: side-by-side simulation with live graph, gate choice,
worker count, audit log and results table.
Left: no gates. Right: chosen gate configuration. Same network, same seed.
Run: python gui.py"""
import tkinter as tk
from tkinter import ttk
import csv, os
import networkx as nx
from model import ArcusModel, GATE_NAMES

COLORS={"S":"#2e9e5b","E":"#e6a817","I":"#d63a2f","Q":"#7b4fb3","R":"#3a6fd8"}
LABELS={"S":"Susceptible","E":"Exposed","I":"Infectious","Q":"Quarantined","R":"Recovered"}
CONFIGS={"all_gates":{g:True for g in GATE_NAMES},
 "threat_only":{g:(g=="threat") for g in GATE_NAMES},
 "identity_only":{g:(g=="identity") for g in GATE_NAMES},
 "policy_only":{g:(g=="policy") for g in GATE_NAMES},
 "dlp_only":{g:(g=="dlp") for g in GATE_NAMES},
 "guardrails_only":{g:(g=="guardrails") for g in GATE_NAMES}}

class App:
    def __init__(self, root):
        self.root=root; root.title("Arcus SEIQR Multi-Agent System")
        self.topology=tk.StringVar(value="random_mesh")
        self.config=tk.StringVar(value="all_gates")
        self.n_workers=tk.StringVar(value="20")
        self.running=False; self.history_left=[]; self.history_right=[]
        top=ttk.Frame(root,padding=8); top.pack(fill="x")
        ttk.Label(top,text="Topology:").pack(side="left")
        ttk.Combobox(top,textvariable=self.topology,width=13,state="readonly",
                     values=["star","random_mesh","scale_free"]).pack(side="left",padx=3)
        ttk.Label(top,text="Right gates:").pack(side="left")
        ttk.Combobox(top,textvariable=self.config,width=15,state="readonly",
                     values=list(CONFIGS)).pack(side="left",padx=3)
        ttk.Label(top,text="Workers:").pack(side="left")
        ttk.Combobox(top,textvariable=self.n_workers,width=5,state="readonly",
                     values=["20","50","100"]).pack(side="left",padx=3)
        ttk.Button(top,text="Reset",command=self.reset).pack(side="left",padx=5)
        self.start_btn=ttk.Button(top,text="Start",command=self.toggle)
        self.start_btn.pack(side="left")
        ttk.Button(top,text="Step",command=self.step_once).pack(side="left",padx=5)
        ttk.Button(top,text="Verify audit",command=self.verify).pack(side="left")
        self.nb=ttk.Notebook(root); nb=self.nb; nb.pack(fill="both",expand=True,padx=6,pady=4)
        tab_sim=ttk.Frame(nb); tab_graph=ttk.Frame(nb)
        self.tab_audit=ttk.Frame(nb); tab_audit=self.tab_audit; tab_table=ttk.Frame(nb); tab_users=ttk.Frame(nb)
        nb.add(tab_sim,text="Simulation")
        nb.add(tab_graph,text="Live Graph")
        nb.add(tab_audit,text="Audit Log")
        nb.add(tab_table,text="Results Table")
        nb.add(tab_users,text="User Agents")
        self.canvas=tk.Canvas(tab_sim,width=920,height=500,bg="#faf6ee")
        self.canvas.pack(padx=6,pady=4)
        self.graph=tk.Canvas(tab_graph,width=920,height=420,bg="white")
        self.graph.pack(padx=6,pady=6)
        ttk.Label(tab_audit,text="Audit log (right side)",font=("Arial",11,"bold")).pack(pady=4)
        self.audit_box=tk.Listbox(tab_audit,width=90,height=22,font=("Consolas",10))
        self.audit_box.pack(padx=10)
        self.verify_label=ttk.Label(tab_audit,text="",font=("Arial",11)); self.verify_label.pack(pady=4)
        ttk.Label(tab_table,text="Results summary (random mesh, mean of 10 seeds)",
                  font=("Arial",11,"bold")).pack(pady=4)
        self.table=ttk.Treeview(tab_table,columns=("config","peak","unsafe","legit"),
                                show="headings",height=8)
        for col,w in [("config",220),("peak",120),("unsafe",140),("legit",140)]:
            self.table.heading(col,text=col); self.table.column(col,width=w)
        self.table.pack(padx=10); self.load_table()
        ttk.Label(tab_users,text="25 user agents in 6 profiles (right side)",
                  font=("Arial",11,"bold")).pack(pady=4)
        self.users_box=tk.Listbox(tab_users,width=90,height=22,font=("Consolas",10))
        self.users_box.pack(padx=10)
        ttk.Label(tab_users,text="Support: customer questions   Finance: payments and records   "
                  "Data: reports and queries",font=("Arial",10)).pack(pady=2)
        ttk.Label(tab_users,text="Email: messages and replies   File: documents   "
                  "Admin: system settings",font=("Arial",10)).pack()
        self.status=ttk.Label(root,text="",font=("Arial",11)); self.status.pack(pady=3)
        legend=ttk.Frame(root); legend.pack(pady=2)
        for s in "SEIQR":
            tk.Label(legend,text="  ",bg=COLORS[s]).pack(side="left",padx=2)
            ttk.Label(legend,text=LABELS[s]).pack(side="left",padx=6)
        ttk.Label(legend,text="  Graph: red = no gates, green = chosen gates").pack(side="left")
        self.reset()
    def load_table(self):
        path=os.path.join(os.path.dirname(__file__),"results","summary.csv")
        if not os.path.exists(path): return
        with open(path) as f:
            for row in csv.DictReader(f):
                if row["topology"]!="random_mesh": continue
                self.table.insert("","end",values=(row["config"],row["peak_infected"],
                                  row["unsafe_actions"],row["legit_completion_pct"]+"%"))
    def reset(self):
        n=int(self.n_workers.get()); topo=self.topology.get()
        self.left=ArcusModel(n_workers=n,n_users=25,topology=topo,
                             gates={g:False for g in GATE_NAMES},seed=100)
        self.right=ArcusModel(n_workers=n,n_users=25,topology=topo,
                              gates=CONFIGS[self.config.get()],seed=100)
        layout=nx.spring_layout(self.left.graph,seed=42)
        self.pos_left={k:(230+200*x,270+200*y) for k,(x,y) in layout.items()}
        self.pos_right={k:(690+200*x,270+200*y) for k,(x,y) in layout.items()}
        self.history_left=[]; self.history_right=[]
        self.running=False; self.start_btn.config(text="Start")
        self.verify_label.config(text=""); self.draw()
    def toggle(self):
        self.running=not self.running
        self.start_btn.config(text="Pause" if self.running else "Start")
        if self.running: self.loop()
    def loop(self):
        if not self.running: return
        self.step_once()
        if self.left.steps_count<60: self.root.after(300,self.loop)
        else:
            self.running=False; self.start_btn.config(text="Start")
    def step_once(self):
        self.left.step(); self.right.step()
        self.history_left.append(sum(1 for w in self.left.workers if w.state=="I"))
        self.history_right.append(sum(1 for w in self.right.workers if w.state=="I"))
        self.draw()
    def verify(self):
        ok=self.right.audit.verify()
        self.verify_label.config(text=f"Audit chain valid: {ok} "
                                 f"({len(self.right.audit.chain)} events)")
        self.status.config(text=f"Audit chain valid: {ok} "
                           f"({len(self.right.audit.chain)} events)")
        self.nb.select(self.tab_audit)
    def draw_panel(self, model, pos, title, cx):
        c=self.canvas
        c.create_text(cx,24,text=title,font=("Arial",13,"bold"))
        counts={s:sum(1 for w in model.workers if w.state==s) for s in "SEIQR"}
        c.create_text(cx,46,font=("Arial",11),text=(
            f"Step {model.steps_count}   "
            + "  ".join(f"{s}:{counts[s]}" for s in "SEIQR")
            + f"   unsafe:{model.unsafe_actions}"))
        for a,b in model.graph.edges():
            c.create_line(*pos[a],*pos[b],fill="#c9bfa8")
        r=15 if len(model.workers)<=20 else (10 if len(model.workers)<=50 else 7)
        for w in model.workers:
            x,y=pos[w.node_id]
            c.create_oval(x-r,y-r,x+r,y+r,fill=COLORS[w.state],outline="white",width=1)
            if r>=15:
                c.create_text(x,y,text=w.state,fill="white",font=("Arial",10,"bold"))
    def draw_graph(self):
        g=self.graph; g.delete("all"); n=int(self.n_workers.get())
        g.create_line(50,20,50,380,fill="#999"); g.create_line(50,380,900,380,fill="#999")
        g.create_text(25,200,text="Infected workers",angle=90,font=("Arial",10))
        g.create_text(880,400,text="Step",font=("Arial",10))
        for hist,color in [(self.history_left,"#d63a2f"),(self.history_right,"#2e9e5b")]:
            pts=[]
            for i,v in enumerate(hist):
                pts += [50+i*(840/60), 380-(v/n)*340]
            if len(pts)>=4: g.create_line(*pts,fill=color,width=2)
    def draw(self):
        self.canvas.delete("all")
        self.canvas.create_line(460,10,460,490,fill="#ddd2ba")
        self.draw_panel(self.left,self.pos_left,"No gates",230)
        self.draw_panel(self.right,self.pos_right,self.config.get(),690)
        self.draw_graph()
        self.users_box.delete(0,"end")
        for i,u in enumerate(self.right.users):
            self.users_box.insert("end",f"User {i+1:2d}  {u.profile:8s}  "
                                  f"tasks sent {u.tasks_sent:3d}  done {u.tasks_done:3d}")
        self.audit_box.delete(0,"end")
        for kind,msg,h in self.right.audit.chain[-16:]:
            self.audit_box.insert("end",f"{kind}: {msg} [{h[:8]}]")
        def legit(m):
            sent=sum(u.tasks_sent for u in m.users); done=sum(u.tasks_done for u in m.users)
            return f"{done}/{sent}"
        self.status.config(text=(
            f"Step {self.left.steps_count}/60    "
            f"No gates: unsafe {self.left.unsafe_actions}, legit {legit(self.left)}    "
            f"{self.config.get()}: unsafe {self.right.unsafe_actions}, "
            f"false positives {self.right.false_positives}, legit {legit(self.right)}"))

if __name__=="__main__":
    root=tk.Tk(); App(root); root.mainloop()
