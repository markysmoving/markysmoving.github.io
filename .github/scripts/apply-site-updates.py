from pathlib import Path
import sys

root = Path(sys.argv[1])
contact = root / "src/lib/contact.ts"
text = contact.read_text()
old = "const email = settingValue(site, 'email', 'markysmoving@gmail.com');"
new = "const email = 'markysmoving@gmail.com';"
if old not in text:
    raise SystemExit("Expected email setting line was not found; refusing a partial patch.")
contact.write_text(text.replace(old, new, 1))

landing = root / "src/pages/Landing.tsx"
text = landing.read_text()
text = text.replace("  const bigNameNote = settingValue(data, 'big_name_note');\n", "")
text = text.replace("<RateTable bands={data.bands} bigNameNote={bigNameNote} />", "<RateTable bands={data.bands} />")
landing.write_text(text)


# Rebase every displayed and calculated estimate on a conservative NYC market-informed
# truck-size schedule. Competitor public prices are service-specific starting points,
# not like-for-like truck tariffs (see the comparison cards in RateTable.tsx).
rates_path = root / "src/lib/useSite.ts"
rates_text = rates_path.read_text()
old_rates = """const BASE_TRUCK_RATES = [
  { truck_size: '10ft Cargo Van', price_low: 450, price_high: 650, movers: 2, hours: 3 },
  { truck_size: '14ft Truck', price_low: 700, price_high: 950, movers: 2, hours: 4 },
  { truck_size: '16ft Truck', price_low: 900, price_high: 1200, movers: 3, hours: 4 },
  { truck_size: '20ft Truck', price_low: 1200, price_high: 1600, movers: 3, hours: 5 },
  { truck_size: '26ft Truck', price_low: 1500, price_high: 2100, movers: 4, hours: 6 },
];"""
new_rates = """const BASE_TRUCK_RATES = [
  { truck_size: '10ft Cargo Van', price_low: 350, price_high: 500, movers: 2, hours: 3 },
  { truck_size: '14ft Truck', price_low: 500, price_high: 700, movers: 2, hours: 4 },
  { truck_size: '16ft Truck', price_low: 650, price_high: 900, movers: 3, hours: 4 },
  { truck_size: '20ft Truck', price_low: 850, price_high: 1200, movers: 3, hours: 5 },
  { truck_size: '26ft Truck', price_low: 1100, price_high: 1600, movers: 4, hours: 6 },
];"""
if old_rates not in rates_text:
    raise SystemExit("Expected BASE_TRUCK_RATES block was not found; refusing a partial pricing update.")
rates_text = rates_text.replace(old_rates, new_rates, 1)
old_set = "      setData(result);"
new_set = """      const marketBase: Record<string, { low: number; high: number }> = {
        '10ft Cargo Van': { low: 350, high: 500 },
        '14ft Truck': { low: 500, high: 700 },
        '16ft Truck': { low: 650, high: 900 },
        '20ft Truck': { low: 850, high: 1200 },
        '26ft Truck': { low: 1100, high: 1600 },
      };
      const mileage: Record<string, number> = {
        '0-15 miles': 1,
        '16-25 miles': 1.12,
        '26-50 miles': 1.25,
        '51+ miles': 1.5,
      };
      const round25 = (value: number) => Math.round(value / 25) * 25;
      const alignedBands = result.bands.map((band) => {
        const base = marketBase[band.truck_size];
        const factor = mileage[band.distance_tier];
        return base && factor
          ? { ...band, price_low: round25(base.low * factor), price_high: round25(base.high * factor) }
          : band;
      });
      setData({ ...result, bands: alignedBands });"""
if old_set not in rates_text:
    raise SystemExit("Expected API data assignment was not found; refusing a partial pricing update.")
rates_text = rates_text.replace(old_set, new_set, 1)
rates_path.write_text(rates_text)

rate_table = r'''import { motion } from 'framer-motion';
import type { Band } from '../lib/types';
import { money } from '../lib/format';

type Props = {
  bands: Band[];
};

const CAPACITY: Record<string, string> = {
  '10ft Cargo Van': '≈245 cu ft',
  '14ft Truck': '≈650–760 cu ft',
  '16ft Truck': '≈760–900 cu ft',
  '20ft Truck': '≈1,016 cu ft',
  '26ft Truck': '≈1,682 cu ft',
};

export default function RateTable({ bands }: Props) {
  const tiers = Array.from(new Set(bands.map((b) => b.distance_tier)));
  const trucks = Array.from(new Set(bands.map((b) => b.truck_size)));

  return (
    <section id="rates" className="bg-bone-100 py-20 sm:py-24">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <p className="text-[11px] font-bold uppercase tracking-[0.28em] text-flame">Rate card</p>
            <h2 className="display mt-3 text-[clamp(2.2rem,5.4vw,3.4rem)] text-ink-950">
              Rates by truck size &amp; mileage
            </h2>
          </div>
          <p className="max-w-sm text-sm leading-relaxed text-ink-600">
            Marky’s planning ranges by truck size and one-way mileage. Your licensed carrier confirms the
            final price after reviewing inventory, access, move date and services.
          </p>
        </div>

        <motion.div
          initial={{ y: 16 }}
          whileInView={{ y: 0 }}
          viewport={{ once: true, margin: '-80px' }}
          transition={{ duration: 0.45 }}
          className="mt-10 overflow-x-auto rounded-lg border border-ink-900/10 bg-white"
        >
          <table className="w-full min-w-[960px] border-collapse text-left">
            <thead>
              <tr className="border-b border-ink-900/10 bg-ink-950 text-bone-50">
                <th className="px-5 py-4 text-[11px] font-bold uppercase tracking-[0.18em]">Truck / capacity</th>
                {tiers.map((tier) => (
                  <th
                    key={tier}
                    className="px-5 py-4 text-[11px] font-bold uppercase tracking-[0.18em] text-signal"
                  >
                    {tier}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {trucks.map((truck) => (
                <tr key={truck} className="border-b border-ink-900/8 last:border-0">
                  <th className="px-5 py-5 align-top">
                    <span className="block text-sm font-bold text-ink-950">{truck}</span>
                    <span className="mt-1 block text-[11px] font-semibold uppercase tracking-[0.12em] text-ink-500">
                      {CAPACITY[truck] ?? 'Capacity confirmed by carrier'}
                    </span>
                    <span className="mt-1 block text-[11px] uppercase tracking-[0.14em] text-ink-400">
                      {bands.find((b) => b.truck_size === truck)?.movers ?? 2} movers
                    </span>
                  </th>
                  {tiers.map((tier) => {
                    const band = bands.find((b) => b.distance_tier === tier && b.truck_size === truck);
                    return (
                      <td key={tier} className="px-5 py-5 align-top">
                        {band ? (
                          <>
                            <span className="display block text-lg text-ink-950">
                              {money(band.price_low)}&ndash;{money(band.price_high)}
                            </span>
                            <span className="mt-1 block text-[11px] uppercase tracking-[0.14em] text-ink-400">
                              {band.hours} hr min
                            </span>
                          </>
                        ) : (
                          <span className="text-xs text-ink-400">Quote required</span>
                        )}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </motion.div>

        <div className="mt-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {[
            ['0–15 miles', '1.00×', 'Local route baseline'],
            ['16–25 miles', '1.12×', 'Regional route'],
            ['26–50 miles', '1.25×', 'Extended local route'],
            ['51+ miles', '1.50×', 'Route-specific quote required'],
          ].map(([label, multiplier, detail]) => (
            <div key={label} className="border border-ink-900/10 bg-white p-4">
              <p className="text-[10px] font-bold uppercase tracking-[0.16em] text-ink-400">{label}</p>
              <p className="display mt-2 text-2xl text-ink-950">{multiplier}</p>
              <p className="mt-1 text-xs text-ink-500">{detail}</p>
            </div>
          ))}
        </div>

        <p className="mt-4 text-xs leading-relaxed text-ink-500">
          Capacity figures are approximate planning references; truck interiors vary by carrier and model.
          Rates shown are Marky’s planning ranges, not competitor quotes or guaranteed prices. Mileage
          multipliers are applied to the displayed base ranges; long-distance moves require a route-specific quote.
        </p>

        <div className="mt-12 border-t border-ink-900/10 pt-8">
          <p className="text-[11px] font-bold uppercase tracking-[0.24em] text-flame">Public competitor pricing</p>
          <h3 className="display mt-3 text-2xl text-ink-950">Compare the service, not just the headline price.</h3>
          <div className="mt-5 grid gap-4 md:grid-cols-3">
            <div className="border border-ink-900/10 bg-white p-5">
              <p className="font-bold text-ink-950">Otter Moving</p>
              <p className="display mt-2 text-2xl text-ink-950">From $350+</p>
              <p className="mt-2 text-xs leading-relaxed text-ink-600">
                Advertises local moves from $350+ and furniture delivery from $195+. Final price depends
                on the move’s size, date and details.
              </p>
              <a className="mt-4 inline-block text-xs font-bold underline underline-offset-4" href="https://ottermoving.com/affordable-movers/" target="_blank" rel="noreferrer">
                Otter published pricing
              </a>
            </div>
            <div className="border border-ink-900/10 bg-white p-5">
              <p className="font-bold text-ink-950">Dumbo Moving</p>
              <p className="display mt-2 text-2xl text-ink-950">From $150</p>
              <p className="mt-2 text-xs leading-relaxed text-ink-600">
                Its advertised truck-and-driver option is a one-hour, curb-to-curb service with a 16ft
                truck or 14ft van; the customer loads and unloads. It is not a full-service moving quote.
              </p>
              <a className="mt-4 inline-block text-xs font-bold underline underline-offset-4" href="https://dumbomoving.com/truck-rental/" target="_blank" rel="noreferrer">
                Dumbo service details
              </a>
            </div>
            <div className="border border-ink-900/10 bg-white p-5">
              <p className="font-bold text-ink-950">Piece of Cake Moving</p>
              <p className="display mt-2 text-2xl text-ink-950">Custom flat fee</p>
              <p className="mt-2 text-xs leading-relaxed text-ink-600">
                Publishes no universal per-truck price list. Its guaranteed quote is calculated from
                inventory, route distance, date and special requirements.
              </p>
              <a className="mt-4 inline-block text-xs font-bold underline underline-offset-4" href="https://mypieceofcakemove.com/moving-cost-calculator/" target="_blank" rel="noreferrer">
                Piece of Cake pricing method
              </a>
            </div>
          </div>
          <p className="mt-4 text-xs leading-relaxed text-ink-500">
            These published prices describe different service scopes and are not directly interchangeable.
            Request an itemized quote for an apples-to-apples comparison.
          </p>
        </div>

        <div className="mt-8 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <p className="text-xs leading-relaxed text-ink-400">
            Share your inventory, pickup and drop-off addresses, and move date to receive a route-specific estimate.
          </p>
          <a
            href="#contact"
            className="inline-flex shrink-0 items-center justify-center gap-2 rounded-md bg-ink-950 px-6 py-3.5 text-xs font-bold uppercase tracking-[0.14em] text-bone-50 transition hover:bg-signal hover:text-ink-950"
          >
            Get my moving estimate
          </a>
        </div>
      </div>
    </section>
  );
}
'''
(root / "src/components/RateTable.tsx").write_text(rate_table)
