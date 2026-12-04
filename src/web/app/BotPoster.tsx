/**
 * 2D-Bild des CSS-Bots: Anzeige, solange das 3D-Modell lädt
 * oder wenn die 3D-Ansicht ausgeschaltet ist. Pulsiert leicht mit dem Pegel.
 */
export function BotPoster({ level = 0 }: { level?: number }) {
  const scale = 1 + Math.min(1, Math.max(0, level)) * 0.04;
  return (
    <img
      className="bot-poster"
      src="/images/css-bot.webp"
      alt="CSS-Assistent"
      width={640}
      height={640}
      decoding="async"
      style={{ transform: `scale(${scale})` }}
    />
  );
}
