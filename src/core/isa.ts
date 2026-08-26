import type { Trit } from "./trit";

export type Operand = number | Trit;

export type Instruction =
  | { op: "LOAD"; dst: number; value: Trit }
  | { op: "ADD"; dst: number; src: number }
  | { op: "SUB"; dst: number; src: number }
  | { op: "NEG"; dst: number }
  | { op: "HOLD"; dst: number }
  | { op: "SELECT"; dst: number; whenPositive: Trit; whenNonPositive: Trit }
  | { op: "MOVE"; src: number; dst: number }
  | { op: "CHECKPOINT"; bead: number }
  | { op: "RESTORE"; bead: number }
  | { op: "SYNC"; bead: number };

export const ISA_DOCUMENT = {
  LOAD: "Set one trit in the current bead state.",
  ADD: "Add one trit register to another and normalize to balanced ternary.",
  SUB: "Subtract one trit register from another.",
  NEG: "Negate one trit register.",
  HOLD: "Explicitly preserve a trit register.",
  SELECT: "Conditional trit selection using the sign of a selector register.",
  MOVE: "Move a logical bead state to another logical bead slot.",
  CHECKPOINT: "Persist the current logical bead state in the reference runtime.",
  RESTORE: "Restore a previously checkpointed bead state.",
  SYNC: "Mark a bead as synchronized in the reference runtime.",
} as const;

export function instructionText(instruction: Instruction): string {
  switch (instruction.op) {
    case "LOAD": return `LOAD r${instruction.dst}, ${instruction.value}`;
    case "ADD": return `ADD r${instruction.dst}, r${instruction.src}`;
    case "SUB": return `SUB r${instruction.dst}, r${instruction.src}`;
    case "NEG": return `NEG r${instruction.dst}`;
    case "HOLD": return `HOLD r${instruction.dst}`;
    case "SELECT": return `SELECT r${instruction.dst}, +:${instruction.whenPositive}, <=0:${instruction.whenNonPositive}`;
    case "MOVE": return `MOVE bead${instruction.src} → bead${instruction.dst}`;
    case "CHECKPOINT": return `CHECKPOINT bead${instruction.bead}`;
    case "RESTORE": return `RESTORE bead${instruction.bead}`;
    case "SYNC": return `SYNC bead${instruction.bead}`;
  }
}
