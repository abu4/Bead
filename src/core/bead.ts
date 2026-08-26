import type { Instruction } from "./isa";
import { addTrit, negateTrit, type Trit } from "./trit";

export type BeadStatus = "ACTIVE" | "IDLE" | "FAULT";

export interface BeadSnapshot {
  id: number;
  trits: Trit[];
  version: number;
  timestamp: number;
  status: BeadStatus;
}

export interface BeadTransition {
  instruction: Instruction;
  before: BeadSnapshot;
  after: BeadSnapshot;
}

export class Bead {
  private _state: BeadSnapshot;
  private checkpoint?: BeadSnapshot;

  constructor(public readonly width: number, id = 0) {
    if (width < 1 || width > 64) throw new Error("Bead width must be 1..64.");
    this._state = {
      id,
      trits: Array(width).fill(0) as Trit[],
      version: 0,
      timestamp: Date.now(),
      status: "IDLE",
    };
  }

  get state(): BeadSnapshot {
    return this.snapshot();
  }

  snapshot(): BeadSnapshot {
    return {
      ...this._state,
      trits: [...this._state.trits],
    };
  }

  reset(): void {
    this._state = {
      ...this._state,
      trits: Array(this.width).fill(0) as Trit[],
      version: this._state.version + 1,
      timestamp: Date.now(),
      status: "IDLE",
    };
  }

  execute(instruction: Instruction): BeadTransition {
    const before = this.snapshot();
    const working = [...before.trits];

    try {
      switch (instruction.op) {
        case "LOAD":
          working[instruction.dst] = instruction.value;
          break;
        case "ADD": {
          working[instruction.dst] = addTrit(working[instruction.dst], working[instruction.src]).trit;
          break;
        }
        case "SUB": {
          working[instruction.dst] = addTrit(working[instruction.dst], negateTrit(working[instruction.src])).trit;
          break;
        }
        case "NEG":
          working[instruction.dst] = negateTrit(working[instruction.dst]);
          break;
        case "HOLD":
          working[instruction.dst] = working[instruction.dst];
          break;
        case "SELECT":
          working[instruction.dst] = working[instruction.dst] > 0 ? instruction.whenPositive : instruction.whenNonPositive;
          break;
        case "MOVE":
        case "CHECKPOINT":
        case "RESTORE":
        case "SYNC":
          throw new Error(`${instruction.op} is an Abacus-level instruction and is not executed inside one Bead.`);
      }

      const after: BeadSnapshot = {
        ...before,
        trits: working,
        version: before.version + 1,
        timestamp: Date.now(),
        status: working.every((trit) => trit === 0) ? "IDLE" : "ACTIVE",
      };
      this._state = after;
      return { instruction, before, after: this.snapshot() };
    } catch (error) {
      this._state = { ...before, status: "FAULT" };
      throw error;
    }
  }

  checkpointState(): BeadSnapshot {
    this.checkpoint = this.snapshot();
    return this.snapshot();
  }

  restoreState(): BeadSnapshot {
    if (!this.checkpoint) throw new Error("No checkpoint exists for this bead.");
    this._state = {
      ...this.checkpoint,
      version: this._state.version + 1,
      timestamp: Date.now(),
    };
    return this.snapshot();
  }
}
