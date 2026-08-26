import type { BeadSnapshot } from "../core";
import { StateStrip } from "./StateStrip";

export function BeadCard({ bead, selected, onSelect }: { bead: BeadSnapshot; selected: boolean; onSelect: () => void }) {
  return (
    <button className={`bead-card ${selected ? "selected" : ""}`} onClick={onSelect}>
      <div className="bead-card-head">
        <span className="bead-id">BEAD {String(bead.id).padStart(2, "0")}</span>
        <span className={`status ${bead.status.toLowerCase()}`}>{bead.status}</span>
      </div>
      <StateStrip trits={bead.trits.slice(0, 6)} />
      <div className="bead-meta">v{bead.version}</div>
    </button>
  );
}
