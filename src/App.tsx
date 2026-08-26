import { useMemo, useState } from "react";
import { Abacus, addTrit, numberToBalancedTernary, tritLabel, type Trit, type Instruction } from "./core";
import { BeadCard } from "./components/BeadCard";
import { StateStrip } from "./components/StateStrip";
import { TopNav } from "./components/TopNav";
import { SectionTitle } from "./components/SectionTitle";
import { TritPill } from "./components/TritPill";

const abacus = new Abacus(16, 8);

function App() {
  const [section, setSection] = useState("lab");
  const [selectedBead, setSelectedBead] = useState(0);
  const [, refresh] = useState(0);
  const [history, setHistory] = useState<string[]>([]);
  const [inputA, setInputA] = useState<Trit>(1);
  const [inputB, setInputB] = useState<Trit>(1);

  const snapshot = useMemo(() => abacus.snapshot(), [history]);
  const bead = snapshot.beads[selectedBead];
  const addResult = addTrit(inputA, inputB);

  const rerender = () => refresh((value) => value + 1);
  const log = (message: string) => setHistory((items) => [...items.slice(-9), message]);

  function execute(instruction: Instruction) {
    try {
      if (instruction.op === "CHECKPOINT") {
        abacus.checkpoint(instruction.bead);
        log(`CHECKPOINT bead${instruction.bead}`);
      } else if (instruction.op === "RESTORE") {
        abacus.restore(instruction.bead);
        log(`RESTORE bead${instruction.bead}`);
      } else if (instruction.op === "MOVE") {
        abacus.move(instruction.src, instruction.dst);
        log(`MOVE bead${instruction.src} → bead${instruction.dst}`);
      } else if (instruction.op === "SYNC") {
        log(`SYNC bead${instruction.bead}`);
      } else {
        abacus.executeBead(selectedBead, instruction);
        log(`${instruction.op} bead${selectedBead}`);
      }
      rerender();
    } catch (error) {
      log(`ERROR: ${error instanceof Error ? error.message : String(error)}`);
      rerender();
    }
  }

  function rotateTrit(current: Trit): Trit {
    return current === -1 ? 0 : current === 0 ? 1 : -1;
  }

  return (
    <div className="app-shell">
      <header className="hero">
        <div className="brand-row">
          <div>
            <div className="brand-mark">ZTURN</div>
            <div className="brand-sub">TERNARY LAB</div>
          </div>
          <TopNav active={section} onChange={setSection} />
          <a className="github-link" href="https://github.com/" target="_blank" rel="noreferrer">GitHub ↗</a>
        </div>

        <div className="hero-grid">
          <div>
            <div className="eyebrow">Balanced ternary • Bead • Abacus</div>
            <h1>What if a computer had <span>three states</span> instead of two?</h1>
            <p className="hero-copy">Learn, simulate, and build a tiny balanced-ternary computer. This MVP is the reference playground for Zturn’s future Bead ISA and Abacus fabric.</p>
            <div className="hero-actions">
              <button className="primary" onClick={() => setSection("abacus")}>Play with 16 Beads</button>
              <button className="secondary" onClick={() => setSection("isa")}>Explore the ISA</button>
            </div>
          </div>
          <div className="hero-trit-card">
            <div className="hero-card-label">THE THREE STATES</div>
            <div className="hero-trits">
              {([-1, 0, 1] as Trit[]).map((value) => <TritPill key={value} value={value} large />)}
            </div>
            <div className="hero-equation">−1 · inhibit &nbsp; 0 · hold &nbsp; +1 · activate</div>
          </div>
        </div>
      </header>

      <main>
        {section === "lab" && (
          <section className="content-section">
            <SectionTitle eyebrow="01 · Trit Lab" title="Start with one trit">The simulator uses balanced ternary values −1, 0, +1. Click a state to cycle it, then watch the same semantics appear in the arithmetic table.</SectionTitle>

            <div className="lab-grid">
              <div className="panel demo-panel">
                <div className="panel-head"><span>Your trit</span><span className="muted">click to rotate</span></div>
                <button className="single-trit" onClick={() => setInputA(rotateTrit(inputA))}><TritPill value={inputA} large /></button>
                <div className="mini-controls">
                  {([-1, 0, 1] as Trit[]).map((value) => <button key={value} className={inputA === value ? "active" : ""} onClick={() => setInputA(value)}>{tritLabel(value)}</button>)}
                </div>
              </div>

              <div className="panel demo-panel">
                <div className="panel-head"><span>Ternary addition</span><span className="muted">normalized</span></div>
                <div className="equation-row">
                  <TritPill value={inputA} large /> <strong>+</strong> <TritPill value={inputB} large /> <strong>=</strong> <TritPill value={addResult.trit} large />
                </div>
                <div className="carry-line">carry {tritLabel(addResult.carry)}</div>
                <div className="mini-controls">
                  {([-1, 0, 1] as Trit[]).map((value) => <button key={value} className={inputB === value ? "active" : ""} onClick={() => setInputB(value)}>{tritLabel(value)}</button>)}
                </div>
              </div>

              <div className="panel demo-panel wide">
                <div className="panel-head"><span>Balanced ternary number</span><span className="muted">integer ↔ trits</span></div>
                <div className="number-box">
                  <strong>42</strong>
                  <span>→</span>
                  <StateStrip trits={numberToBalancedTernary(42, 7)} />
                </div>
              </div>
            </div>
          </section>
        )}

        {section === "bead" && (
          <section className="content-section">
            <SectionTitle eyebrow="02 · Bead-0" title={`Operate Bead ${String(selectedBead).padStart(2, "0")}`}>The Bead is a logical state object. Its machine contract is intentionally tiny; the browser runtime is the golden reference.</SectionTitle>
            <div className="bead-workspace">
              <div className="panel bead-inspector">
                <div className="bead-big-title">BEAD {String(selectedBead).padStart(2, "0")}</div>
                <StateStrip trits={bead.trits} />
                <div className="stats-grid">
                  <div><span>version</span><strong>{bead.version}</strong></div>
                  <div><span>status</span><strong>{bead.status}</strong></div>
                  <div><span>timestamp</span><strong>{new Date(bead.timestamp).toLocaleTimeString()}</strong></div>
                </div>
                <div className="instruction-grid">
                  <button onClick={() => execute({ op: "LOAD", dst: 0, value: 1 })}>LOAD +1</button>
                  <button onClick={() => execute({ op: "NEG", dst: 0 })}>NEG</button>
                  <button onClick={() => execute({ op: "HOLD", dst: 0 })}>HOLD</button>
                  <button onClick={() => execute({ op: "ADD", dst: 0, src: 1 })}>ADD r0,r1</button>
                  <button onClick={() => execute({ op: "CHECKPOINT", bead: selectedBead })}>CHECKPOINT</button>
                  <button onClick={() => execute({ op: "RESTORE", bead: selectedBead })}>RESTORE</button>
                </div>
              </div>
              <div className="panel trace-panel">
                <div className="panel-head"><span>Transition log</span><span className="muted">last 10</span></div>
                {history.length === 0 ? <div className="empty-state">Execute an instruction to create a state transition.</div> : <div className="trace-list">{history.map((item, index) => <div key={`${item}-${index}`} className="trace-row"><span>{String(index + 1).padStart(2, "0")}</span><code>{item}</code></div>)}</div>}
              </div>
            </div>
          </section>
        )}

        {section === "abacus" && (
          <section className="content-section">
            <SectionTitle eyebrow="03 · Abacus" title="16 logical beads">This is the first public Zturn fabric demo. Click a bead, then use MOVE / CHECKPOINT / RESTORE to explore the logical-identity idea.</SectionTitle>
            <div className="abacus-toolbar panel">
              <div><strong>Selected:</strong> bead {selectedBead}</div>
              <button onClick={() => execute({ op: "MOVE", src: selectedBead, dst: (selectedBead + 1) % 16 })}>MOVE → next</button>
              <button onClick={() => execute({ op: "CHECKPOINT", bead: selectedBead })}>CHECKPOINT</button>
              <button onClick={() => execute({ op: "RESTORE", bead: selectedBead })}>RESTORE</button>
            </div>
            <div className="abacus-grid">{snapshot.beads.map((item) => <BeadCard key={item.id} bead={item} selected={item.id === selectedBead} onSelect={() => setSelectedBead(item.id)} />)}</div>
          </section>
        )}

        {section === "isa" && (
          <section className="content-section">
            <SectionTitle eyebrow="04 · Bead ISA" title="The machine contract">The teaching ‘口诀’ is a human semantic layer. The machine interface is the Bead ISA below.</SectionTitle>
            <div className="isa-grid">
              {Object.entries({
                LOAD: "Set one trit register.",
                ADD: "Add and normalize balanced ternary.",
                SUB: "Subtract and normalize.",
                NEG: "Flip the sign of a trit.",
                HOLD: "Explicitly preserve state.",
                SELECT: "Choose a trit by sign condition.",
                MOVE: "Move logical state between bead slots.",
                CHECKPOINT: "Persist a logical bead snapshot.",
                RESTORE: "Restore a checkpointed state.",
                SYNC: "Mark a bead synchronized.",
              }).map(([name, description]) => (
                <div className="panel isa-card" key={name}><code>{name}</code><p>{description}</p></div>
              ))}
            </div>
          </section>
        )}
      </main>

      <footer className="footer">
        <div><strong>ZTURN</strong> · Ternary Lab v0.1</div>
        <div>Browser-first reference implementation · No backend required for the simulator.</div>
      </footer>
    </div>
  );
}

export default App;
