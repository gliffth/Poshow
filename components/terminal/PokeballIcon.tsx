interface Props { size?: number; className?: string }

/** A Poké Ball outline in the dock's icon style (stroke follows the text colour). */
export function PokeballIcon({ size = 24, className }: Props) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2}
      strokeLinecap="round" strokeLinejoin="round" className={className} aria-hidden="true">
      <circle cx="12" cy="12" r="10" />
      <path d="M2 12h6.5M15.5 12H22" />
      <circle cx="12" cy="12" r="3.5" />
    </svg>
  );
}
