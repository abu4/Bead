export function TopNav({ active, onChange }: { active: string; onChange: (value: string) => void }) {
  const items = [
    ["lab", "Trit Lab"],
    ["bead", "Bead"],
    ["abacus", "Abacus"],
    ["isa", "ISA"],
  ] as const;

  return (
    <nav className="top-nav">
      {items.map(([id, label]) => (
        <button className={active === id ? "nav-active" : ""} key={id} onClick={() => onChange(id)}>
          {label}
        </button>
      ))}
    </nav>
  );
}
