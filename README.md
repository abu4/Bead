# Zturn Ternary Lab

**Learn. Simulate. Build.**

Zturn Ternary Lab is a browser-first reference implementation for balanced ternary computing, Bead state machines, and the early Zturn Abacus model.

The project deliberately keeps the core simulator independent from the UI so the same semantics can later target:

- browser simulation
- C/Python reference implementations
- STM32 firmware
- FPGA RTL
- Verilog/Yosys flows
- future ASIC implementations

## Current MVP

This repository contains:

- Balanced ternary values `{-1, 0, +1}`
- Truth-table style ternary arithmetic
- A single Bead state machine
- Checkpoint / restore
- Logical Bead movement
- A 16-Bead Abacus playground
- A minimal Bead ISA reference
- Browser-only execution with no backend required

## Stack

- React + TypeScript
- Vite
- Pure TypeScript simulation core
- SVG-based visualization
- Vitest tests

## Development

```bash
npm install
npm run dev
```

Open the local URL printed by Vite.

## Validation

```bash
npm run check
npm test
npm run build
```

## Architecture

```text
Human semantics / teaching
        ↓
      L4 IR
        ↓
     Bead ISA
        ↓
  Ternary State Engine
        ↓
 Simulator / FPGA / ASIC
```

The educational "口诀" layer is intentionally not the machine specification. It is a human-readable semantic layer over the Bead ISA.

## Cloudflare Pages

Build command:

```text
npm run build
```

Output directory:

```text
dist
```

This app is fully static for the first version, so the simulator runs in the browser.

## License

MIT. Third-party projects and research mentioned by the site may have their own licenses.
