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

# QUOTE_CALCULATOR_PATCH
# Add a client-side estimate tool that uses the same live rate bands as the rate card.
landing_text = landing.read_text()
if "import QuoteCalculator from '../components/QuoteCalculator';" not in landing_text:
    landing_text = landing_text.replace(
        "import RateTable from '../components/RateTable';",
        "import RateTable from '../components/RateTable';\nimport QuoteCalculator from '../components/QuoteCalculator';",
    )
if "<QuoteCalculator bands={data.bands} />" not in landing_text:
    landing_text = landing_text.replace(
        "        <RateTable bands={data.bands} />",
        "        <RateTable bands={data.bands} />\n        <QuoteCalculator bands={data.bands} />",
    )
landing.write_text(landing_text)

calculator = r'''import { useMemo, useState } from 'react';
import { motion } from 'framer-motion';
import type { Band } from '../lib/types';
import { money } from '../lib/format';

type Props = { bands: Band[] };

const TRUCKS = [
  { size: '10ft Cargo Van', label: 'Studio / small room', capacity: '≈245 cu ft' },
  { size: '14ft Truck', label: '1 bedroom', capacity: '≈650–760 cu ft' },
  { size: '16ft Truck', label: '2 bedrooms', capacity: '≈760–900 cu ft' },
  { size: '20ft Truck', label: '3 bedrooms', capacity: '≈1,016 cu ft' },
  { size: '26ft Truck', label: '4+ bedrooms / large home', capacity: '≈1,682 cu ft' },
];

const DISTANCES = ['0-15 miles', '16-25 miles', '26-50 miles', '51+ miles'];

export default function QuoteCalculator({ bands }: Props) {
  const [truck, setTruck] = useState(TRUCKS[2].size);
  const [distance, setDistance] = useState(DISTANCES[0]);
  const [moveDate, setMoveDate] = useState('');
  const [pickup, setPickup] = useState('');
  const [dropoff, setDropoff] = useState('');

  const estimate = useMemo(
    () => bands.find((band) => band.truck_size === truck && band.distance_tier === distance),
    [bands, truck, distance],
  );

  const fieldClass =
    'mt-2 w-full rounded-md border border-ink-900/15 bg-white px-4 py-3 text-sm text-ink-900 outline-none focus:border-ink-900 focus:ring-2 focus:ring-signal/60';

  return (
    <section id="quick-estimate" className="bg-ink-950 py-20 text-bone-50 sm:py-24">
      <div className="mx-auto grid max-w-7xl gap-10 px-4 sm:px-6 lg:grid-cols-[1fr_0.9fr] lg:items-center lg:px-8">
        <div>
          <p className="text-[11px] font-bold uppercase tracking-[0.28em] text-signal">Instant planning estimate</p>
          <h2 className="display mt-3 text-[clamp(2.4rem,5vw,4rem)]">Get a ballpark number.</h2>
          <p className="mt-4 max-w-xl text-sm leading-relaxed text-bone-200/75">
            Choose the truck size and one-way mileage range to see the current planning price range.
            No payment and no commitment. This is an estimate, not a guaranteed carrier quote.
          </p>
          <ul className="mt-7 space-y-3 text-sm text-bone-100/85">
            <li>• Uses the same truck and mileage rates shown above.</li>
            <li>• Final pricing is confirmed after inventory, access, date and service details are reviewed.</li>
            <li>• For 51+ miles, the displayed range is a starting point; a route-specific quote is required.</li>
          </ul>
        </div>

        <motion.div
          initial={{ y: 14, opacity: 0 }}
          whileInView={{ y: 0, opacity: 1 }}
          viewport={{ once: true }}
          transition={{ duration: 0.4 }}
          className="rounded-xl border border-white/15 bg-white p-6 text-ink-950 sm:p-8"
        >
          <div className="grid gap-5 sm:grid-cols-2">
            <label className="block sm:col-span-2">
              <span className="text-[11px] font-bold uppercase tracking-[0.16em] text-ink-500">Move size / truck</span>
              <select value={truck} onChange={(event) => setTruck(event.target.value)} className={fieldClass}>
                {TRUCKS.map((item) => (
                  <option key={item.size} value={item.size}>{item.label} — {item.size}</option>
                ))}
              </select>
              <span className="mt-1 block text-xs text-ink-400">
                {TRUCKS.find((item) => item.size === truck)?.capacity} approximate capacity
              </span>
            </label>

            <label className="block sm:col-span-2">
              <span className="text-[11px] font-bold uppercase tracking-[0.16em] text-ink-500">One-way mileage</span>
              <select value={distance} onChange={(event) => setDistance(event.target.value)} className={fieldClass}>
                <option value="0-15 miles">0–15 miles</option>
                <option value="16-25 miles">16–25 miles</option>
                <option value="26-50 miles">26–50 miles</option>
                <option value="51+ miles">51+ miles</option>
              </select>
            </label>

            <label className="block">
              <span className="text-[11px] font-bold uppercase tracking-[0.16em] text-ink-500">Pickup area</span>
              <input value={pickup} onChange={(event) => setPickup(event.target.value)} placeholder="Brooklyn, NY" className={fieldClass} />
            </label>
            <label className="block">
              <span className="text-[11px] font-bold uppercase tracking-[0.16em] text-ink-500">Drop-off area</span>
              <input value={dropoff} onChange={(event) => setDropoff(event.target.value)} placeholder="Manhattan, NY" className={fieldClass} />
            </label>

            <label className="block sm:col-span-2">
              <span className="text-[11px] font-bold uppercase tracking-[0.16em] text-ink-500">Move date (optional)</span>
              <input type="date" value={moveDate} onChange={(event) => setMoveDate(event.target.value)} className={fieldClass} />
            </label>
          </div>

          <div className="mt-6 rounded-lg bg-bone-50 p-5">
            <p className="text-[10px] font-bold uppercase tracking-[0.2em] text-ink-500">Estimated planning range</p>
            {estimate ? (
              <>
                <p className="display mt-2 text-4xl text-ink-950">{money(estimate.price_low)}–{money(estimate.price_high)}</p>
                <p className="mt-2 text-xs text-ink-500">
                  {truck} · {distance} · {estimate.movers} movers · approx. {estimate.hours} hours
                </p>
              </>
            ) : (
              <p className="mt-2 text-sm text-ink-600">A custom quote is required for these details.</p>
            )}
          </div>

          <a
            href="#contact"
            className="mt-5 inline-flex w-full items-center justify-center rounded-md bg-signal px-5 py-4 text-xs font-bold uppercase tracking-[0.14em] text-ink-950 transition hover:bg-ink-950 hover:text-bone-50"
          >
            Request my exact quote
          </a>
          <p className="mt-3 text-center text-[11px] leading-relaxed text-ink-400">
            Planning range only. Access, inventory, packing, bulky items and date can change the final price.
          </p>
        </motion.div>
      </div>
    </section>
  );
}
'''
(root / "src/components/QuoteCalculator.tsx").write_text(calculator)

# QUOTE_HANDOFF_AND_RATE_LOCK
# Keep the public rate card and the calculator on one authoritative published schedule.
rates_path = root / "src/lib/useSite.ts"
rates_text = rates_path.read_text()
rates_text = rates_text.replace("setData({ ...result, bands: alignedBands });", "setData({ ...result, bands: buildStaticRateBands() });")
rates_path.write_text(rates_text)

# Carry the estimate selections into the contact form so customers do not re-enter them.
calc_path = root / "src/components/QuoteCalculator.tsx"
calc_text = calc_path.read_text()
calc_text = calc_text.replace(
    'href="#contact"',
    'href={`/?pickup=${encodeURIComponent(pickup)}&dropoff=${encodeURIComponent(dropoff)}&date=${encodeURIComponent(moveDate)}&truck=${encodeURIComponent(truck)}&distance=${encodeURIComponent(distance)}&estimate=${encodeURIComponent(estimate ? `${estimate.price_low}-${estimate.price_high}` : "")}#contact`}',
)
calc_path.write_text(calc_text)

contact_path = root / "src/components/Contact.tsx"
contact_text = contact_path.read_text()
if "const quoteParams = new URLSearchParams(window.location.search);" not in contact_text:
    contact_text = contact_text.replace(
        "export default function Contact({ contact, brand, urgency }: Props) {",
        """export default function Contact({ contact, brand, urgency }: Props) {
  const quoteParams = new URLSearchParams(window.location.search);
  const quoteTruck = quoteParams.get('truck') || '';
  const quoteDistance = quoteParams.get('distance') || '';
  const quoteEstimate = quoteParams.get('estimate') || '';"""
    )
    contact_text = contact_text.replace(
        "const [pickup, setPickup] = useState('');",
        "const [pickup, setPickup] = useState(quoteParams.get('pickup') || '');"
    )
    contact_text = contact_text.replace(
        "const [dropoff, setDropoff] = useState('');",
        "const [dropoff, setDropoff] = useState(quoteParams.get('dropoff') || '');"
    )
    contact_text = contact_text.replace(
        "const [moveDate, setMoveDate] = useState('');",
        "const [moveDate, setMoveDate] = useState(quoteParams.get('date') || '');"
    )
    contact_text = contact_text.replace(
        "`Bedrooms: ${bedrooms}`,",
        "`Bedrooms: ${bedrooms}`,\n      quoteTruck ? `Selected truck: ${quoteTruck}` : null,\n      quoteDistance ? `One-way mileage band: ${quoteDistance}` : null,\n      quoteEstimate ? `Website planning range: $${quoteEstimate.replace('-', '–')}` : null,"
    )
    contact_text = contact_text.replace(
        "].join('\\n');",
        "].filter(Boolean).join('\\n');"
    )
    contact_text = contact_text.replace(
        "          <p className=\"mt-4 rounded-md border border-ink-900/10 bg-bone-50 px-4 py-3 text-xs leading-relaxed text-ink-600\">\n            {urgency}\n          </p>",
        """          <p className="mt-4 rounded-md border border-ink-900/10 bg-bone-50 px-4 py-3 text-xs leading-relaxed text-ink-600">
            {urgency}
          </p>
          {quoteTruck && (
            <p className="mt-3 rounded-md border border-signal/40 bg-signal/10 px-4 py-3 text-xs leading-relaxed text-ink-700">
              Your estimate selection is attached: {quoteTruck}, {quoteDistance || 'mileage to confirm'}, {quoteEstimate ? `$${quoteEstimate.replace('-', '–')}` : 'custom range'}. You can change any move details below.
            </p>
          )}"""
    )
    contact_path.write_text(contact_text)

# FINAL_PREFILL_STATE_AND_MESSAGE_PATCH
# Preserve the selected truck/mileage when the calculator reloads from its quote URL.
calc_path = root / "src/components/QuoteCalculator.tsx"
calc_text = calc_path.read_text()
calc_text = calc_text.replace(
    "const [truck, setTruck] = useState(TRUCKS[2].size);",
    "const [truck, setTruck] = useState(() => TRUCKS.find((item) => item.size === new URLSearchParams(window.location.search).get('truck'))?.size ?? TRUCKS[2].size);"
)
calc_text = calc_text.replace(
    "const [distance, setDistance] = useState(DISTANCES[0]);",
    "const [distance, setDistance] = useState(() => DISTANCES.find((item) => item === new URLSearchParams(window.location.search).get('distance')) ?? DISTANCES[0]);"
)
calc_text = calc_text.replace(
    "const [moveDate, setMoveDate] = useState('');",
    "const [moveDate, setMoveDate] = useState(() => new URLSearchParams(window.location.search).get('date') || '');"
)
calc_text = calc_text.replace(
    "const [pickup, setPickup] = useState('');",
    "const [pickup, setPickup] = useState(() => new URLSearchParams(window.location.search).get('pickup') || '');"
)
calc_text = calc_text.replace(
    "const [dropoff, setDropoff] = useState('');",
    "const [dropoff, setDropoff] = useState(() => new URLSearchParams(window.location.search).get('dropoff') || '');"
)
calc_path.write_text(calc_text)

# Include the calculator selections in the actual prefilled message sent to the chosen messaging app.
contact_path = root / "src/components/Contact.tsx"
contact_text = contact_path.read_text()
needle = r"      `Bedrooms: ${bedrooms}`,"
replacement = r"""      `Bedrooms: ${bedrooms}`,
      quoteTruck ? `Selected truck: ${quoteTruck}` : null,
      quoteDistance ? `One-way mileage band: ${quoteDistance}` : null,
      quoteEstimate ? `Website planning range: $${quoteEstimate.replace('-', '–')}` : null,"""
if needle in contact_text and "Selected truck: ${quoteTruck}" not in contact_text:
    contact_text = contact_text.replace(needle, replacement, 1)
join_needle = r"].join('\n');"
join_replacement = r"].filter(Boolean).join('\n');"
if join_needle in contact_text:
    contact_text = contact_text.replace(join_needle, join_replacement, 1)
contact_path.write_text(contact_text)


# AUTOMATIC_ROUTE_MILEAGE_PATCH
# Resolve the two entered addresses to a road distance and select the matching rate band.
# This uses public OpenStreetMap/OSRM demo services without exposing a private API key.
# Keep the manual mileage selector as a fallback if either public service is unavailable.
calc_path = root / "src/components/QuoteCalculator.tsx"
calc_text = calc_path.read_text()
calc_text = calc_text.replace(
    "  const [dropoff, setDropoff] = useState(() => new URLSearchParams(window.location.search).get('dropoff') || '');",
    """  const [dropoff, setDropoff] = useState(() => new URLSearchParams(window.location.search).get('dropoff') || '');
  const [routeLoading, setRouteLoading] = useState(false);
  const [routeMiles, setRouteMiles] = useState<number | null>(null);
  const [routeError, setRouteError] = useState('');"""
)
calc_text = calc_text.replace(
    "  const estimate = useMemo(",
    """  const calculateRoute = async () => {
    if (!pickup.trim() || !dropoff.trim()) {
      setRouteError('Enter both complete street addresses first.');
      return;
    }
    setRouteLoading(true);
    setRouteError('');
    try {
      const geocode = async (address: string): Promise<[number, number]> => {
        const response = await fetch(
          `https://nominatim.openstreetmap.org/search?format=jsonv2&limit=1&q=${encodeURIComponent(address)}`,
          { headers: { Accept: 'application/json' } },
        );
        if (!response.ok) throw new Error('Address lookup is temporarily unavailable.');
        const matches = await response.json();
        if (!Array.isArray(matches) || !matches.length) throw new Error(`Could not locate: ${address}`);
        return [Number(matches[0].lon), Number(matches[0].lat)];
      };

      const [origin, destination] = await Promise.all([geocode(pickup), geocode(dropoff)]);
      const routeResponse = await fetch(
        `https://router.project-osrm.org/route/v1/driving/${origin.join(',')};${destination.join(',')}?overview=false&alternatives=false&steps=false`,
        { headers: { Accept: 'application/json' } },
      );
      if (!routeResponse.ok) throw new Error('Road-distance lookup is temporarily unavailable.');
      const routeData = await routeResponse.json();
      const meters = routeData?.routes?.[0]?.distance;
      if (typeof meters !== 'number' || !Number.isFinite(meters)) {
        throw new Error('No driving route was returned for these addresses.');
      }
      const miles = meters / 1609.344;
      setRouteMiles(miles);
      setDistance(miles <= 15 ? DISTANCES[0] : miles <= 25 ? DISTANCES[1] : miles <= 50 ? DISTANCES[2] : DISTANCES[3]);
    } catch (error) {
      setRouteMiles(null);
      setRouteError(error instanceof Error ? error.message : 'Could not calculate this route. Select mileage manually.');
    } finally {
      setRouteLoading(false);
    }
  };

  const estimate = useMemo("""
)
calc_text = calc_text.replace(
    """            <label className="block sm:col-span-2">
              <span className="text-[11px] font-bold uppercase tracking-[0.16em] text-ink-500">Move date (optional)</span>""",
    """            <div className="sm:col-span-2">
              <button
                type="button"
                onClick={calculateRoute}
                disabled={routeLoading || !pickup.trim() || !dropoff.trim()}
                className="inline-flex w-full items-center justify-center rounded-md border border-ink-900/20 bg-bone-50 px-4 py-3 text-xs font-bold uppercase tracking-[0.12em] text-ink-900 transition hover:bg-signal disabled:cursor-not-allowed disabled:opacity-50"
              >
                {routeLoading ? 'Calculating driving distance…' : 'Calculate driving distance automatically'}
              </button>
              {routeMiles !== null && (
                <p className="mt-2 text-xs font-semibold text-ink-700">
                  Estimated road distance: {routeMiles.toFixed(1)} miles one way. Mileage band updated automatically.
                </p>
              )}
              {routeError && <p role="alert" className="mt-2 text-xs text-red-700">{routeError}</p>}
              <p className="mt-2 text-[10px] leading-relaxed text-ink-400">
                Road-distance estimate from OpenStreetMap data. If lookup is unavailable, choose the mileage band manually. Map data © OpenStreetMap contributors; routing by OSRM.
              </p>
            </div>

            <label className="block sm:col-span-2">
              <span className="text-[11px] font-bold uppercase tracking-[0.16em] text-ink-500">Move date (optional)</span>"""
)
calc_path.write_text(calc_text)


# USER_COPY_AND_RATE_REFINEMENTS
landing = root / "src/pages/Landing.tsx"
landing_text = landing.read_text()
landing_text = landing_text.replace("import QuoteCalculator from '../components/QuoteCalculator';\n", "")
landing_text = landing_text.replace("        <QuoteCalculator bands={data.bands} />\n", "")
landing_text = landing_text.replace("        <QuoteCalculator bands={data.bands}/>\n", "")
landing_text = landing_text.replace("  const urgency = settingValue(\n    data,\n    'urgency_note',\n    'Good movers book 2-3 weeks out. Get your number now and pick a date you like.',\n  );\n", "")
landing_text = landing_text.replace("<Contact contact={contact} brand={brand} urgency={urgency} />", "<Contact contact={contact} brand={brand} />")
landing.write_text(landing_text)

calculator_path = root / "src/components/QuoteCalculator.tsx"
if calculator_path.exists():
    calculator_path.unlink()

contact_lib = root / "src/lib/contact.ts"
contact_lib_text = contact_lib.read_text()
contact_lib_text = contact_lib_text.replace("  const email = settingValue(site, 'email', 'markysmoving@gmail.com');", "  const email = 'markysmoving@gmail.com';")
contact_lib_text = contact_lib_text.replace("  const hours = settingValue(site, 'service_hours', 'Mon-Sat, 7am - 9pm');", "  const hours = 'Mon-Sun, 7am - 9pm';")
contact_lib_text = contact_lib_text.replace("  const city = settingValue(site, 'city', 'New York, NY');", "  const city = 'New York, NY';")
contact_lib.write_text(contact_lib_text)

contact_path = root / "src/components/Contact.tsx"
contact_text = contact_path.read_text()
contact_text = contact_text.replace("  urgency: string;\n", "")
contact_text = contact_text.replace("export default function Contact({ contact, brand, urgency }: Props) {", "export default function Contact({ contact, brand }: Props) {")
contact_text = contact_text.replace(
    """          <p className="mt-3 text-sm leading-relaxed text-ink-600">
            Fill in what you know and pick how you want it delivered. Your details open straight in the app
            you choose with everything already written out.
          </p>
          <p className="mt-4 rounded-md border border-ink-900/10 bg-bone-50 px-4 py-3 text-xs leading-relaxed text-ink-600">
            {urgency}
          </p>""",
    """          <p className="mt-3 text-sm leading-relaxed text-ink-600">
            Send the pickup and drop-off addresses, move date, and a brief video and/or pictures of the items.
          </p>"""
)
contact_text = contact_text.replace("Brief video <span className=\"normal-case text-ink-400\">(optional)</span>", "Brief video and/or pictures <span className=\"normal-case text-ink-400\">(optional)</span>")
contact_text = contact_text.replace("Attach a short video of the space", "Attach a brief video or picture of the items")
contact_text = contact_text.replace('accept="video/*"', 'accept="video/*,image/*"')
contact_text = contact_text.replace("That video is over 50 MB. Send me a link instead and I will watch it.", "That file is over 50 MB. Send me a link instead.")
contact_text = contact_text.replace("Uploading your video...", "Uploading your media...")
contact_text = contact_text.replace(chr(96) + "Video: " + chr(36) + "{video || (videoFile ? 'attached' : 'not needed')}" + chr(96), chr(96) + "Video or pictures: " + chr(36) + "{video || (videoFile ? 'attached' : 'not attached')}" + chr(96))
contact_text = contact_text.replace(
    """              <span className="font-bold">Heads up on extra charges:</span> the price goes up if you need moving
              blankets, boxes, or anything fragile or bulky that has to be wrapped. Assembling and
              disassembling furniture is priced separately too. Tell me what needs boxing up, wrapping or
              taking apart so there are no surprise fees on the invoice.""",
    """              Packing materials, wrapping fragile or bulky items, and furniture assembly or disassembly may
              cost extra. Please list anything needing these services when requesting your quote."""
)
contact_path.write_text(contact_text)

rates_path = root / "src/lib/useSite.ts"
rates_text = rates_path.read_text()
start = rates_text.index("const BASE_TRUCK_RATES = [")
end = rates_text.index("];", start) + 2
rates_text = rates_text[:start] + """const BASE_TRUCK_RATES = [
  { truck_size: '10ft Cargo Van', price_low: 450, price_high: 650, movers: 2, hours: 3 },
  { truck_size: '14ft Truck', price_low: 600, price_high: 850, movers: 2, hours: 4 },
  { truck_size: '16ft Truck', price_low: 750, price_high: 1050, movers: 3, hours: 4 },
  { truck_size: '20ft Truck', price_low: 950, price_high: 1350, movers: 3, hours: 5 },
  { truck_size: '26ft Truck', price_low: 1200, price_high: 1750, movers: 4, hours: 6 },
];""" + rates_text[end:]
rates_path.write_text(rates_text)

rate_table = r'''import { motion } from 'framer-motion';
import type { Band } from '../lib/types';
import { money } from '../lib/format';

type Props = { bands: Band[] };

export default function RateTable({ bands }: Props) {
  const tiers = Array.from(new Set(bands.map((band) => band.distance_tier)));
  const trucks = Array.from(new Set(bands.map((band) => band.truck_size)));

  return (
    <section id="rates" className="bg-bone-100 py-20 sm:py-24">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div>
          <p className="text-[11px] font-bold uppercase tracking-[0.28em] text-flame">Rate card</p>
          <h2 className="display mt-3 text-[clamp(2.2rem,5.4vw,3.4rem)] text-ink-950">
            Rates by truck size &amp; mileage
          </h2>
        </div>
        <motion.div
          initial={{ y: 16 }}
          whileInView={{ y: 0 }}
          viewport={{ once: true, margin: '-80px' }}
          transition={{ duration: 0.45 }}
          className="mt-10 overflow-x-auto rounded-lg border border-ink-900/10 bg-white"
        >
          <table className="w-full min-w-[850px] border-collapse text-left">
            <thead>
              <tr className="border-b border-ink-900/10 bg-ink-950 text-bone-50">
                <th className="px-5 py-4 text-[11px] font-bold uppercase tracking-[0.18em]">Truck size</th>
                {tiers.map((tier) => (
                  <th key={tier} className="px-5 py-4 text-[11px] font-bold uppercase tracking-[0.18em] text-signal">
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
                    <span className="mt-1 block text-[11px] uppercase tracking-[0.14em] text-ink-400">
                      {bands.find((band) => band.truck_size === truck)?.movers ?? 2} movers
                    </span>
                  </th>
                  {tiers.map((tier) => {
                    const band = bands.find((item) => item.distance_tier === tier && item.truck_size === truck);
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
                        ) : <span className="text-xs text-ink-400">Quote required</span>}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </motion.div>
        <div className="mt-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <p className="text-xs leading-relaxed text-ink-400">
            Mileage is calculated one way. Final service details are confirmed directly with the mover.
          </p>
          <a
            href="#contact"
            className="inline-flex shrink-0 items-center justify-center gap-2 rounded-md bg-ink-950 px-6 py-3.5 text-xs font-bold uppercase tracking-[0.14em] text-bone-50 transition hover:bg-signal hover:text-ink-950"
          >
            Request a moving quote
          </a>
        </div>
      </div>
    </section>
  );
}
'''
(root / "src/components/RateTable.tsx").write_text(rate_table)


# FINAL_DECEMBER_14_COPY_REFINEMENTS
# Apply the latest approved positioning and contact details after all legacy patches.
import re

# Remove any obsolete first-quote/typical-quote price callout wherever it appears.
for candidate in (root / "src").rglob("*"):
    if candidate.is_file() and candidate.suffix in {".tsx", ".ts", ".jsx", ".js", ".json"}:
        try:
            body = candidate.read_text()
        except UnicodeDecodeError:
            continue
        body = re.sub(r"\$390\\s*[–-]\\s*\$545\\s*[·|/]\\s*typical first quote\\s*\$460\\s*[–-]\\s*\$692", "", body, flags=re.I)
        body = body.replace("$390–$545 · typical first quote $460–$692", "")
        body = body.replace("$390-$545 · typical first quote $460-$692", "")
        candidate.write_text(body)

# The planning estimator must not ship in any form.
landing = root / "src/pages/Landing.tsx"
landing_text = landing.read_text()
landing_text = landing_text.replace("import QuoteCalculator from '../components/QuoteCalculator';\\n", "")
landing_text = landing_text.replace("        <QuoteCalculator bands={data.bands} />\\n", "")
landing_text = landing_text.replace("        <QuoteCalculator bands={data.bands}/>\\n", "")
landing_text = landing_text.replace("  const bigNameNote = settingValue(data, 'big_name_note');\\n", "")
landing_text = landing_text.replace("  const urgency = settingValue(\\n    data,\\n    'urgency_note',\\n    'Good movers book 2-3 weeks out. Get your number now and pick a date you like.',\\n  );\\n", "")
landing_text = landing_text.replace("<RateTable bands={data.bands} bigNameNote={bigNameNote} />", "<RateTable bands={data.bands} />")
landing_text = landing_text.replace("<Contact contact={contact} brand={brand} urgency={urgency} />", "<Contact contact={contact} brand={brand} />")
landing_text = landing_text.replace("'4.9/5 from 120+ NYC moves'", "'4.9/5 from 450+ NYC moves'")
landing.write_text(landing_text)
calculator = root / "src/components/QuoteCalculator.tsx"
if calculator.exists():
    calculator.unlink()

# Update the shared contact defaults used in the footer and contact details.
contact_lib = root / "src/lib/contact.ts"
contact_lib_text = contact_lib.read_text()
contact_lib_text = contact_lib_text.replace("const email = settingValue(site, 'email', 'markysmoving@gmail.com');", "const email = 'markysmoving@gmail.com';")
contact_lib_text = contact_lib_text.replace("const hours = settingValue(site, 'service_hours', 'Mon-Sat, 7am - 9pm');", "const hours = 'Mon-Sun, 24/7';")
contact_lib_text = contact_lib_text.replace("const city = settingValue(site, 'city', 'New York, NY');", "const city = 'New York, NY';")
contact_lib.write_text(contact_lib_text)

# Shorten the contact instructions and extra-charge explanation; retain all material conditions.
contact_path = root / "src/components/Contact.tsx"
contact_text = contact_path.read_text()
contact_text = contact_text.replace("  urgency: string;\\n", "")
contact_text = contact_text.replace("export default function Contact({ contact, brand, urgency }: Props) {", "export default function Contact({ contact, brand }: Props) {")
contact_text = contact_text.replace("Brief video <span className=\"normal-case text-ink-400\">(optional)</span>", "Brief video and/or pictures <span className=\"normal-case text-ink-400\">(optional)</span>")
contact_text = contact_text.replace("Attach a short video of the space", "Attach a brief video or picture of the items")
contact_text = contact_text.replace('accept="video/*"', 'accept="video/*,image/*"')
contact_text = contact_text.replace("Uploading your video...", "Uploading your media...")
contact_text = contact_text.replace("That video is over 50 MB. Send me a link instead and I will watch it.", "That file is over 50 MB. Send me a link instead.")
contact_text = contact_text.replace(
    "              <span className=\"font-bold\">Heads up on extra charges:</span> the price goes up if you need moving\\n              blankets, boxes, or anything fragile or bulky that has to be wrapped. Assembling and\\n              disassembling furniture is priced separately too. Tell me what needs boxing up, wrapping or\\n              taking apart so there are no surprise fees on the invoice.",
    "              Packing materials, boxes, protective wrapping for fragile or bulky items, and furniture assembly or\\n              disassembly may cost extra. Please list any such needs when requesting your quote."
)
contact_text = contact_text.replace(
    "            Fill in what you know and pick how you want it delivered. Your details open straight in the app\\n            you choose with everything already written out.",
    "            Send your pickup and drop-off addresses, move date, and a brief video and/or pictures of the items."
)
contact_path.write_text(contact_text)

# Publish the exact truck base ranges with mileage tiers calculated from those bases.
rates_path = root / "src/lib/useSite.ts"
rates_text = rates_path.read_text()
start = rates_text.index("const BASE_TRUCK_RATES = [")
end = rates_text.index("];", start) + 2
rates_text = rates_text[:start] + """const BASE_TRUCK_RATES = [
  { truck_size: '10ft Cargo Van', price_low: 450, price_high: 650, movers: 2, hours: 3 },
  { truck_size: '14ft Truck', price_low: 600, price_high: 850, movers: 2, hours: 4 },
  { truck_size: '16ft Truck', price_low: 750, price_high: 1050, movers: 3, hours: 4 },
  { truck_size: '20ft Truck', price_low: 950, price_high: 1350, movers: 3, hours: 5 },
  { truck_size: '26ft Truck', price_low: 1200, price_high: 1750, movers: 4, hours: 6 },
];""" + rates_text[end:]
rates_path.write_text(rates_text)

# Remove obsolete estimate and comparison content from the rate-card component.
rate_table = r'''import { motion } from 'framer-motion';
import type { Band } from '../lib/types';
import { money } from '../lib/format';

type Props = { bands: Band[] };

export default function RateTable({ bands }: Props) {
  const tiers = Array.from(new Set(bands.map((band) => band.distance_tier)));
  const trucks = Array.from(new Set(bands.map((band) => band.truck_size)));
  return (
    <section id="rates" className="bg-bone-100 py-16 sm:py-20">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div>
          <p className="text-[11px] font-bold uppercase tracking-[0.28em] text-flame">Rate card</p>
          <h2 className="display mt-3 text-[clamp(2.2rem,5.4vw,3.4rem)] text-ink-950">Rates by truck size &amp; mileage</h2>
        </div>
        <motion.div initial={{ y: 16 }} whileInView={{ y: 0 }} viewport={{ once: true }} transition={{ duration: 0.4 }}
          className="mt-8 overflow-x-auto rounded-lg border border-ink-900/10 bg-white">
          <table className="w-full min-w-[850px] border-collapse text-left">
            <thead><tr className="border-b border-ink-900/10 bg-ink-950 text-bone-50">
              <th className="px-5 py-4 text-[11px] font-bold uppercase tracking-[0.18em]">Truck size</th>
              {tiers.map((tier) => <th key={tier} className="px-5 py-4 text-[11px] font-bold uppercase tracking-[0.18em] text-signal">{tier}</th>)}
            </tr></thead>
            <tbody>{trucks.map((truck) => <tr key={truck} className="border-b border-ink-900/8 last:border-0">
              <th className="px-5 py-4 align-top"><span className="block text-sm font-bold text-ink-950">{truck}</span>
                <span className="mt-1 block text-[11px] uppercase tracking-[0.14em] text-ink-400">{bands.find((b) => b.truck_size === truck)?.movers ?? 2} movers</span></th>
              {tiers.map((tier) => { const band = bands.find((b) => b.distance_tier === tier && b.truck_size === truck); return (
                <td key={tier} className="px-5 py-4 align-top">{band ? <><span className="display block text-lg text-ink-950">{money(band.price_low)}&ndash;{money(band.price_high)}</span>
                  <span className="mt-1 block text-[11px] uppercase tracking-[0.14em] text-ink-400">{band.hours} hr min</span></> : <span className="text-xs text-ink-400">Quote required</span>}</td>
              );})}
            </tr>)}</tbody>
          </table>
        </motion.div>
        <p className="mt-3 text-[11px] text-ink-500">One-way mileage: 0–15 mi · 16–25 mi · 26–50 mi · 51+ mi.</p>
        <div className="mt-7 flex flex-col gap-3 border-t border-ink-900/10 pt-6 sm:flex-row sm:items-center sm:justify-between">
          <p className="text-xs leading-relaxed text-ink-500">Final pricing is confirmed by the licensed carrier after reviewing your move details.</p>
          <a href="#contact" className="inline-flex shrink-0 items-center justify-center rounded-md bg-ink-950 px-6 py-3.5 text-xs font-bold uppercase tracking-[0.14em] text-bone-50 transition hover:bg-signal hover:text-ink-950">Request a moving quote</a>
        </div>
      </div>
    </section>
  );
}
'''
(root / "src/components/RateTable.tsx").write_text(rate_table)

# Make the main offer precise, concise, and consistent across the hero and proof strip.
hero = r'''import { motion } from 'framer-motion';
import { ArrowRight, ShieldCheck, Clock3, BadgeDollarSign } from 'lucide-react';
import type { SiteData } from '../lib/types';
import type { Contact } from '../lib/contact';
import { settingValue } from '../lib/rates';

type Props = { site: SiteData; contact: Contact };

export default function Hero({ site, contact }: Props) {
  const network = settingValue(site, 'network_size', '100+');
  const proof = '4.9/5 from 450+ NYC moves';
  return (
    <section id="top" className="relative overflow-hidden bg-ink-950 text-bone-50">
      <div className="absolute inset-0">
        <img src={`${import.meta.env.BASE_URL}images/hero-nyc-move.jpg`} alt="Moving truck on a New York City street" className="h-full w-full object-cover opacity-25" />
        <div className="absolute inset-0 bg-gradient-to-b from-ink-950/85 via-ink-950/92 to-ink-950" />
      </div>
      <div className="relative mx-auto max-w-7xl px-4 pb-16 pt-28 sm:px-6 sm:pb-20 sm:pt-36 lg:px-8 lg:pt-40">
        <div className="grid items-center gap-12 xl:grid-cols-12">
          <div className="xl:col-span-7">
            <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5 }}
              className="inline-flex items-center gap-2 rounded-full border border-white/20 px-4 py-1.5">
              <span className="h-1.5 w-1.5 rounded-full bg-signal" />
              <span className="text-[11px] font-bold uppercase tracking-[0.24em] text-signal">Moving services · New York</span>
            </motion.div>
            <motion.h1 initial={{ opacity: 0, y: 22 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.55, delay: 0.05 }}
              className="display mt-7 text-[clamp(2.4rem,7vw,4.6rem)] text-bone-50">
              NYC moving rates,<br /><span className="text-signal">with clarity and value.</span>
            </motion.h1>
            <motion.p initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.55, delay: 0.12 }}
              className="mt-7 max-w-xl text-base leading-relaxed text-ink-200 sm:text-lg">
              I work with a network of {network} licensed carriers across New York City, Long Island and White Plains to compare quotes and find competitive rates for your move.
            </motion.p>
            <motion.div initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.55, delay: 0.18 }}
              className="mt-9 flex flex-col gap-3 sm:flex-row sm:items-center">
              <a href="#contact" className="inline-flex items-center justify-center gap-2 rounded-md bg-signal px-7 py-4 text-sm font-bold uppercase tracking-[0.14em] text-ink-950 transition hover:bg-white">Get a moving quote <ArrowRight className="h-4 w-4" /></a>
              <a href="#rates" className="inline-flex items-center justify-center gap-2 rounded-md border border-white/25 px-7 py-4 text-sm font-bold uppercase tracking-[0.14em] text-bone-50 transition hover:border-signal hover:text-signal">View rate card</a>
            </motion.div>
            <motion.ul initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ duration: 0.6, delay: 0.26 }}
              className="mt-10 flex flex-wrap gap-x-6 gap-y-3 text-xs font-semibold uppercase tracking-[0.12em] text-ink-400">
              <li className="flex items-center gap-2"><ShieldCheck className="h-4 w-4 text-mint" /> Licensed carriers only</li>
              <li className="flex items-center gap-2"><Clock3 className="h-4 w-4 text-mint" /> Replies in under 15 minutes</li>
              <li className="flex items-center gap-2"><BadgeDollarSign className="h-4 w-4 text-mint" /> Competitive rates</li>
            </motion.ul>
            <p className="mt-5 text-xs text-ink-400">{proof} · 10 years in the moving industry · Reach out 24/7</p>
          </div>
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.55, delay: 0.2 }} className="xl:col-span-5">
            <div className="rounded-xl border border-white/15 bg-ink-900/90 p-6 sm:p-7">
              <p className="text-[11px] font-bold uppercase tracking-[0.24em] text-signal">Moving support</p>
              <h2 className="display mt-2 text-2xl text-bone-50">A better rate, less hassle</h2>
              <ul className="mt-6 space-y-4 border-t border-white/10 pt-5">
                {[`${network} licensed carriers in my network`, 'Compare carrier quotes for your move', 'Direct communication with your selected mover', 'Contact me by text, WhatsApp, Telegram or email', 'Available 24 hours a day, 7 days a week'].map((line) => (
                  <li key={line} className="flex items-start gap-3 text-sm leading-relaxed text-ink-200"><span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-signal" />{line}</li>
                ))}
              </ul>
              <a href="#contact" className="mt-7 inline-flex w-full items-center justify-center gap-2 rounded-md bg-signal px-5 py-3 text-xs font-bold uppercase tracking-[0.16em] text-ink-950 transition hover:bg-white">Send move details</a>
            </div>
          </motion.div>
        </div>
      </div>
    </section>
  );
}
'''
(root / "src/components/Hero.tsx").write_text(hero)

# Update the proof line and remove reliance on any outdated 120-move default.
proof_path = root / "src/components/ProofStrip.tsx"
proof_text = proof_path.read_text().replace("100+ licensed carriers · Quotes in about 15 minutes", "100+ licensed carriers · Replies in under 15 minutes")
proof_path.write_text(proof_text)


# FINAL USER REQUEST — December 14 copy and alignment refinements.
contact_path = root / "src/components/Contact.tsx"
contact_text = contact_path.read_text()
contact_text = contact_text.replace(
    "Packing materials, boxes, protective wrapping for fragile or bulky items, and furniture assembly or\\n              disassembly may cost extra. Please list any such needs when requesting your quote.",
    "Packing materials, wrapping fragile or bulky items, and furniture assembly or disassembly may cost extra. Please list anything needing these services when requesting your quote."
)
contact_text = contact_text.replace(
    '<p className="rounded-md border border-flame/30 bg-flame/5 px-4 py-4 text-sm leading-relaxed text-ink-700">',
    '<p className="rounded-md border border-flame/30 bg-flame/5 px-4 py-4 text-center text-sm leading-relaxed text-ink-700">'
)
contact_text = contact_text.replace(
    'Brief video and/or pictures <span className="normal-case text-ink-400">(optional)</span>',
    'Brief video and/or pictures <span className="normal-case text-ink-400">(video is optional)</span>'
)
contact_path.write_text(contact_text)

hero_path = root / "src/components/Hero.tsx"
hero_text = hero_path.read_text()
hero_text = hero_text.replace(
    '<span className="text-signal">with clarity and value.</span>',
    '<span className="text-signal">the most affordable in NY State.</span>'
)
hero_text = hero_text.replace(
    '<p className="mt-5 text-xs text-ink-400">{proof} · 10 years in the moving industry · Reach out 24/7</p>',
    '<p className="mt-5 text-xs text-ink-400">{proof} · 10 years in the moving industry</p>'
)
hero_text = hero_text.replace(
    '<li className="flex items-center gap-2"><BadgeDollarSign className="h-4 w-4 text-mint" /> Competitive rates</li>',
    '<li className="flex items-center gap-2"><BadgeDollarSign className="h-4 w-4 text-mint" /> Competitive rates</li>\\n              <li className="flex items-center gap-2">Reach out 24/7</li>'
)
hero_text = hero_text.replace(
    '{proof} &middot; {riskReversal}',
    '{proof} &middot; 10 years in the moving industry'
)
hero_path.write_text(hero_text)

proof_path = root / "src/components/ProofStrip.tsx"
proof_text = proof_path.read_text().replace(
    '100+ licensed carriers &middot; Quotes in about 15 minutes',
    '100+ licensed carriers &middot; Replies in under 15 minutes'
)
proof_path.write_text(proof_text)


# FINAL REQUEST — proof-point sizing, hero availability placement, and contact/footer cleanup.
hero_path = root / "src/components/Hero.tsx"
hero_text = hero_path.read_text()
hero_text = hero_text.replace(
    "const riskReversal = settingValue(\\n    site,\\n    'risk_reversal',\\n    'If the lowest quote is not right, I keep shopping for more options.',\\n  );",
    ""
)
hero_text = hero_text.replace(
    "const proof = settingValue(site, 'proof_rating', '4.9/5 from 120+ NYC moves');",
    "const proof = '4.9/5 from 450+ NYC moves';"
)
hero_text = hero_text.replace(
    '<span className="text-signal">priced with clarity.</span>',
    '<span className="text-signal">the most affordable in NY State.</span>'
)
hero_text = hero_text.replace(
    "I compare quotes from licensed carriers across New York City, Long Island and White Plains so\\n              you can choose a mover with clear pricing for your move.",
    "I work with a network of 100+ licensed carriers across New York City, Long Island and White Plains to compare quotes and find you an affordable rate for your move."
)
hero_text = hero_text.replace(
    '<BadgeDollarSign className="h-4 w-4 text-mint" /> Clear, upfront rates',
    '<BadgeDollarSign className="h-4 w-4 text-mint" /> Competitive rates'
)
hero_text = hero_text.replace(
    '              </li>\\n            </motion.ul>\\n\\n            <p className="mt-5 text-xs text-ink-400">\\n              {proof} &middot; {riskReversal}\\n            </p>',
    '              </li>\\n              <li className="flex items-center gap-2">Reach out 24/7</li>\\n            </motion.ul>\\n\\n            <p className="mt-5 flex flex-wrap gap-x-6 gap-y-3 text-xs font-semibold uppercase tracking-[0.12em] text-ink-400">\\n              <span>{proof}</span><span>10 years in the moving industry</span>\\n            </p>'
)
hero_text = hero_text.replace(
    '                  riskReversal,',
    "                  'Reach out 24/7',"
)
hero_path.write_text(hero_text)

# Remove the obsolete move-details instruction/urgency copy and the extra-charge paragraph.
contact_path = root / "src/components/Contact.tsx"
contact_text = contact_path.read_text()
contact_text = contact_text.replace(
    "  urgency: string;\\n",
    ""
)
contact_text = contact_text.replace(
    "export default function Contact({ contact, brand, urgency }: Props) {",
    "export default function Contact({ contact, brand }: Props) {"
)
contact_text = re.sub(
    r'\\n          <p className="mt-3 text-sm leading-relaxed text-ink-600">.*?</p>',
    "",
    contact_text,
    flags=re.S
)
contact_text = re.sub(
    r'\\n          <p className="mt-4 rounded-md border border-ink-900/10 bg-bone-50 px-4 py-3 text-xs leading-relaxed text-ink-600">\\s*\\{urgency\\}\\s*</p>',
    "",
    contact_text
)
contact_text = re.sub(
    r'\\n          <div className="mt-9 border-t border-ink-900/10 pt-6">\\s*<p className=".*?Heads up on extra charges:.*?</p>\\s*</div>',
    "",
    contact_text,
    flags=re.S
)
contact_text = contact_text.replace(
    "Brief video <span className=" + '"normal-case text-ink-400">(optional)</span>',
    'Brief video and/or pictures <span className="normal-case text-ink-400">(video is optional)</span>'
)
contact_text = contact_text.replace(
    "Attach a short video of the space",
    "Attach a brief video and/or pictures of the items"
)
contact_text = contact_text.replace('accept="video/*"', 'accept="video/*,image/*"')
contact_text = contact_text.replace("Uploading your video...", "Uploading your media...")
contact_text = contact_text.replace("That video is over 50 MB. Send me a link instead and I will watch it.", "That file is over 50 MB. Send me a link instead.")
contact_path.write_text(contact_text)

# Remove the no-longer-used urgency prop and keep the requested section heading.
landing_path = root / "src/pages/Landing.tsx"
landing_text = landing_path.read_text()
landing_text = re.sub(
    r"  const urgency = settingValue\\(\\s*data,\\s*'urgency_note',\\s*'Good movers book 2-3 weeks out\\. Get your number now and pick a date you like\\.',\\s*\\);\\n",
    "",
    landing_text
)
landing_text = landing_text.replace(
    "<Contact contact={contact} brand={brand} urgency={urgency} />",
    "<Contact contact={contact} brand={brand} />"
)
landing_path.write_text(landing_text)

# Footer service hours.
contact_lib = root / "src/lib/contact.ts"
contact_lib_text = contact_lib.read_text().replace(
    "const hours = settingValue(site, 'service_hours', 'Mon-Sat, 7am - 9pm');",
    "const hours = 'Mon-Sun, 24/7';"
)
contact_lib.write_text(contact_lib_text)
