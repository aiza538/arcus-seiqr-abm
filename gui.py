"""Arcus Mesa GUI: side-by-side simulation, No gates vs All five gates.
Left: no gates. Right: all five gates. Same network, same seed.
Run: python gui.py"""
import tkinter as tk
from tkinter import ttk
import networkx as nx
from model import ArcusModel, GATE_NAMES

COLORS={"S":"#2e9e5b","E":"#e6a817","I":"#d63a2f","Q":"#7b4fb3","R":"#3a6fd8"}
LABELS={"S":"Susceptible","E":"Exposed","I":"Infectious","Q":"Quarantined","R":"Recovered"}

class App:
    def __init__(self, root):
        self.root=root; root.title("Arcus SEIQR Multi-Agent System")
        self.topology=tk.StringVar(value="random_mesh")
        self.running=False
        top=ttk.Frame(root,padding=8); top.pack(fill="x")
        ttk.Label(top,text="Topology:").pack(side="left")
        ttk.Combobox(top,textvariable=self.topology,width=14,state="readonly",
                     values=["star","random_mesh","scale_free"]).pack(side="left",padx=4)
        ttk.Button(top,text="Reset",command=self.reset).pack(side="left",padx=6)
        self.start_btn=ttk.Button(top,text="Start",command=self.toggle)
        self.start_btn.pack(side="left")
        ttk.Button(top,text="Step",command=self.step_once).pack(side="left",padx=6)
        ttk.Label(top,text="Left: No gates    Right: All five gates").pack(side="left",padx=10)
        self.canvas=tk.Canvas(root,width=1120,height=560,bg="#faf6ee")
        self.canvas.pack(padx=8,pady=4)
        self.status=ttk.Label(root,text="",font=("Arial",11)); self.status.pack(pady=4)
        legend=ttk.Frame(root); legend.pack(pady=2)
        for s in "SEIQR":
            tk.Label(legend,text="  ",bg=COLORS[s]).pack(side="left",padx=2)
            ttk.Label(legend,text=LABELS[s]).pack(side="left",padx=6)
        self.reset()
    def reset(self):
        topo=self.topology.get()
        self.left=ArcusModel(n_workers=20,n_users=25,topology=topo,
                             gates={g:False for g in GATE_NAMES},seed=100)
        self.right=ArcusModel(n_workers=20,n_users=25,topology=topo,
                              gates={g:True for g in GATE_NAMES},seed=100)
        layout=nx.spring_layout(self.left.graph,seed=42)
        self.pos_left={n:(280+240*x,300+230*y) for n,(x,y) in layout.items()}
        self.pos_right={n:(840+240*x,300+230*y) for n,(x,y) in layout.items()}
        self.running=False; self.start_btn.config(text="Start")
        self.draw()
    def toggle(self):
        self.running=not self.running
        self.start_btn.config(text="Pause" if self.running else "Start")
        if self.running: self.loop()
    def loop(self):
        if not self.running: return
        self.step_once()
        if self.left.steps_count<60: self.root.after(350,self.loop)
        else:
            self.running=False; self.start_btn.config(text="Start")
    def step_once(self):
        self.left.step(); self.right.step(); self.draw()
    def draw_panel(self, model, pos, title):
        c=self.canvas
        c.create_text(pos[0][0]*0+ (280 if pos is self.pos_left else 840), 28,
                      text=title,font=("Arial",13,"bold"))
        counts={s:sum(1 for w in model.workers if w.state==s) for s in "SEIQR"}
        cx=280 if pos is self.pos_left else 840
        c.create_text(cx,52,font=("Arial",11),text=(
            f"Step {model.steps_count}   "
            + "  ".join(f"{s}:{counts[s]}" for s in "SEIQR")
            + f"   unsafe:{model.unsafe_actions}"))
        for a,b in model.graph.edges():
            c.create_line(*pos[a],*pos[b],fill="#c9bfa8")
        for w in model.workers:
            x,y=pos[w.node_id]
            c.create_oval(x-18,y-18,x+18,y+18,fill=COLORS[w.state],
                          outline="white",width=2)
            c.create_text(x,y,text=w.state,fill="white",
                          font=("Arial",11,"bold"))
    def draw(self):
        self.canvas.delete("all")
        self.canvas.create_line(560,10,560,550,fill="#ddd2ba")
        self.draw_panel(self.left,self.pos_left,"No gates")
        self.draw_panel(self.right,self.pos_right,"All five gates")
        def legit(m):
            sent=sum(u.tasks_sent for u in m.users)
            done=sum(u.tasks_done for u in m.users)
            return f"{done}/{sent}"
        self.status.config(text=(
            f"Step {self.left.steps_count}/60    "
            f"No gates: unsafe {self.left.unsafe_actions}, legit {legit(self.left)}    "
            f"All gates: unsafe {self.right.unsafe_actions}, "
            f"false positives {self.right.false_positives}, legit {legit(self.right)}"))

if __name__=="__main__":
    root=tk.Tk(); App(root); root.mainloop()
