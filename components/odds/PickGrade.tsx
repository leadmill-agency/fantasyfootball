/** What the desk picked for a finished game, and whether it was right. */
export default function PickGrade({ right, text }: { right: boolean; text: string }) {
  return (
    <div className="flex items-baseline justify-between gap-3 px-3 py-2 font-data text-xs text-ink-soft">
      <span className="min-w-0 truncate">Our pick: {text}</span>
      <span
        className={`eyebrow text-[11px] shrink-0 ${right ? "text-positive" : "text-negative"}`}
      >
        {right ? "Right" : "Wrong"}
      </span>
    </div>
  );
}
