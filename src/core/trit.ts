export type Trit = -1 | 0 | 1;

export const TRITS: readonly Trit[] = [-1, 0, 1] as const;

export function assertTrit(value: number): asserts value is Trit {
  if (value !== -1 && value !== 0 && value !== 1) {
    throw new Error(`Invalid trit: ${value}`);
  }
}

export function normalizeBalancedTernary(value: number): { trit: Trit; carry: Trit } {
  if (value >= -1 && value <= 1) {
    return { trit: value as Trit, carry: 0 };
  }

  if (value === 2) return { trit: -1, carry: 1 };
  if (value === -2) return { trit: 1, carry: -1 };

  throw new Error(`Bead-0 currently normalizes only [-2, 2], got ${value}`);
}

export function addTrit(a: Trit, b: Trit, carry: Trit = 0) {
  assertTrit(a);
  assertTrit(b);
  assertTrit(carry);
  return normalizeBalancedTernary(a + b + carry);
}

export function negateTrit(value: Trit): Trit {
  assertTrit(value);
  return (-value) as Trit;
}

export function multiplyTrit(a: Trit, b: Trit): Trit {
  assertTrit(a);
  assertTrit(b);
  return (a * b) as Trit;
}

export function tritLabel(value: Trit): string {
  return value === 1 ? "+1" : value === -1 ? "−1" : "0";
}

export function tritToChar(value: Trit): string {
  return value === 1 ? "+" : value === -1 ? "−" : "0";
}

export function balancedTernaryToNumber(trits: readonly Trit[]): number {
  return trits.reduce<number>((acc, trit) => acc * 3 + trit, 0);
}

export function numberToBalancedTernary(value: number, width = 8): Trit[] {
  if (!Number.isInteger(value)) throw new Error("Only integers are supported.");
  if (value === 0) return Array(width).fill(0) as Trit[];

  const output: Trit[] = [];
  let remaining = value;
  while (remaining !== 0 && output.length < width) {
    let remainder = remaining % 3;
    remaining = Math.trunc(remaining / 3);

    if (remainder === 2) {
      remainder = -1;
      remaining += 1;
    } else if (remainder === -2) {
      remainder = 1;
      remaining -= 1;
    }

    output.unshift(remainder as Trit);
  }

  if (remaining !== 0) {
    throw new Error(`Value ${value} does not fit in ${width} trits.`);
  }

  while (output.length < width) output.unshift(0);
  return output;
}
