import type { Trit } from "../core";
import { TritPill } from "./TritPill";

export function StateStrip({ trits, onClick }: { trits: readonly Trit[]; onClick?: (index: number) => void }) {
  return (
    <div className="state-strip" aria-label="trit state">
      {trits.map((trit, index) => (
        <button
          key={`${index}-${trit}`}
          className="state-cell"
          onClick={() => onClick?.(index)}
          title={`Trit ${index}: ${trit}`}
        >
          <TritPill value={trit} />
        </button>
      ))}
    </div>
  );
}
