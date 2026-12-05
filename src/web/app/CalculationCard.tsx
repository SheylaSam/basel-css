import type { Calculation } from "./contracts";

const chf = (value: number) =>
  value.toLocaleString("de-CH", { minimumFractionDigits: value % 1 ? 2 : 0, maximumFractionDigits: 2 });

/** Rechenweg der Musterrechnung zum Mitlesen: wer zahlt welchen Teil der Rechnung. */
export function CalculationCard({ calc }: { calc: Calculation }) {
  const share = (value: number) => (calc.bill > 0 ? `${(value / calc.bill) * 100}%` : "0%");
  return (
    <div className="calculation" aria-label="Rechenweg">
      <h4>Rechenweg</h4>
      <div className="calc-bar" role="img"
        aria-label={`Rechnung CHF ${chf(calc.bill)}: Franchise CHF ${chf(calc.fromDeductible)}, Selbstbehalt CHF ${chf(calc.coPay)}, Versicherung CHF ${chf(calc.insurerPays)}`}>
        {calc.fromDeductible > 0 && <span className="calc-deductible" style={{ width: share(calc.fromDeductible) }} />}
        {calc.coPay > 0 && <span className="calc-copay" style={{ width: share(calc.coPay) }} />}
        {calc.insurerPays > 0 && <span className="calc-insurer" style={{ width: share(calc.insurerPays) }} />}
      </div>
      <dl>
        <dt>Rechnung</dt>
        <dd>CHF {chf(calc.bill)}</dd>
        <dt><i className="calc-deductible" />Franchise</dt>
        <dd>CHF {chf(calc.fromDeductible)}</dd>
        <dt><i className="calc-copay" />Selbstbehalt 10 %{calc.capReached ? " (Obergrenze erreicht)" : ""}</dt>
        <dd>CHF {chf(calc.coPay)}</dd>
        <dt className="calc-total">Sie zahlen</dt>
        <dd className="calc-total">CHF {chf(calc.youPay)}</dd>
        <dt><i className="calc-insurer" />Versicherung zahlt</dt>
        <dd>CHF {chf(calc.insurerPays)}</dd>
      </dl>
      <p className="calc-year">
        Danach im Kalenderjahr noch offen: Franchise CHF {chf(calc.deductibleLeft)} von {chf(calc.deductible)}
        {" · "}Selbstbehalt bis zur Obergrenze CHF {chf(calc.coPayLeft)} von {chf(calc.coPayCap)}
      </p>
    </div>
  );
}
