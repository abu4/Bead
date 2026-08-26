import type { Instruction } from "./isa";
import { Bead, type BeadSnapshot } from "./bead";
import type { Trit } from "./trit";

export interface Link { from: number; to: number; }

export interface AbacusSnapshot {
  beads: BeadSnapshot[];
  links: Link[];
}

export class Abacus {
  readonly beads: Bead[];
  readonly links: Link[] = [];

  constructor(public readonly beadCount = 16, public readonly tritWidth = 8) {
    this.beads = Array.from({ length: beadCount }, (_, id) => new Bead(tritWidth, id));
  }

  bead(id: number): Bead {
    const bead = this.beads[id];
    if (!bead) throw new Error(`Unknown bead ${id}`);
    return bead;
  }

  load(id: number, trits: readonly Trit[]): void {
    const bead = this.bead(id);
    if (trits.length !== this.tritWidth) throw new Error("Incorrect trit width.");
    trits.forEach((value, index) => bead.execute({ op: "LOAD", dst: index, value }));
  }

  checkpoint(id: number): BeadSnapshot {
    return this.bead(id).checkpointState();
  }

  restore(id: number): BeadSnapshot {
    return this.bead(id).restoreState();
  }

  move(src: number, dst: number): void {
    if (src === dst) return;
    const source = this.bead(src).snapshot();
    const target = this.bead(dst);
    source.trits.forEach((value, index) => target.execute({ op: "LOAD", dst: index, value }));
  }

  link(from: number, to: number): void {
    if (from === to) throw new Error("A bead cannot link to itself.");
    if (!this.beads[from] || !this.beads[to]) throw new Error("Unknown bead.");
    if (!this.links.some((link) => link.from === from && link.to === to)) {
      this.links.push({ from, to });
    }
  }

  unlink(from: number, to: number): void {
    const index = this.links.findIndex((link) => link.from === from && link.to === to);
    if (index >= 0) this.links.splice(index, 1);
  }

  snapshot(): AbacusSnapshot {
    return {
      beads: this.beads.map((bead) => bead.snapshot()),
      links: [...this.links],
    };
  }

  executeBead(id: number, instruction: Exclude<Instruction, { op: "MOVE" | "CHECKPOINT" | "RESTORE" | "SYNC" }>) {
    return this.bead(id).execute(instruction);
  }
}
