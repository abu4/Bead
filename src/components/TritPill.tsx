import type { Trit } from "../core";
import { tritLabel } from "../core";

export function TritPill({ value, large = false }: { value: Trit; large?: boolean }) {
  const className = `trit-pill trit-${value < 0 ? "neg" : value > 0 ? "pos" : "zero"}${large ? " large" : ""}`;
  return <span className={className}>{tritLabel(value)}</span>;
}
