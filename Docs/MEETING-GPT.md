# Wrong Caliber | Let me steal from my own shipment

My vote is to put the mixed pile on deck. I want to see a fortune in 7.62 sailing past my empty machine gun, reach across the belt, throw a lever and hear the first handful hit tin.

## What's missing, in order

1. **I never design the sorter.** In CityCrawler, Sort takes the same fraction of every caliber. Feed picks the nearest automatic's caliber for an empty hopper, Lay finds a path, and stock transfers at up to 26 rounds/s regardless of travel time. In clk/k_build_opens I can place the gun, hopper and wall. The most interesting machine builds itself.
2. **My first improvement barely changes the view.** Compare city4/08 and 12. Same mountain, same prompt. In the supplied run the tray stays effectively full from about 40 seconds until stopping. Above 97% the shoes lift and Scoop shoves stock aside. Holding E adds 160/s to the base 115/s. Let me build my way out of that job and watch the road behind me get cleaner.
3. **The best gun skips the payoff.** CityPlayer lets an unconnected, empty 1917 pull up to 150 rounds straight from depot bins with R. CityMode's pump awards the win after five seconds on the hose. The 5½-minute run bought nothing. Keep the easy finish. Give me a reason to replay the breach with a better line.

## One minute at the bank

- **00–10** I nudge the beacon left to put the shoe over the deeper shoulder. Through the rail I see a strip of bare asphalt widen. Long brass starts appearing among red shells and stubby pistol rounds.
- **10–22** At LAST BITE the city brakes. My rear automatic keeps ticking. The 1917's feed window is empty. I follow the long rounds to a skip stencilled THANK YOU FOR YOUR SERVICE.
- **22–35** I call the skiff, snap my spare picker onto the mixed run, dial 7.62 and drag a short branch round the wall to the heavy hopper. The first handful rattles round the bend. The gun counter moves when it lands.
- **35–45** The skiff lifts. I spend the proceeds on a second picking head. Two alternating clacks. The hopper needle climbs twice as fast.
- **45–60** I take the grips, release the last bite and hold the trigger down the newly opened street. The feed window stays busy through the burst. Behind me the little gun is still working.

## Three ways to get there

**A · Central press.** Fit caliber dies to two powered slots. Draw dedicated output belts to hoppers. A full bin parks its die. Buy another slot or swap dies between cuts. Easy to read, economical on deck, most of the sorting stays behind a cover.

**B · Mixed belt with side pickers. My pick.** Fixed shoes and trunks tip into the tray. It meters mixed handfuls onto a belt I draw. I place caliber pickers along it, branch to freely placed hoppers and clip a visible feed hose to each matching gun within 6.5 m. Fit a two-beat trigger to stretch a thin supply. Each weapon shows only its own rounds. What's left travels to the skiff skip for bulk sale.

Each picking head plucks one matching round per passing pocket. Full branch? Let them pass. Two guns competing for one caliber? The first picker gets first refusal. Full skip? The queue visibly backs up to the shoes. Call the skiff, fit a larger skip or carry a sorted bucket to a dry gun. No random breakdowns. A twin head lifts peak delivery from 4 to 8 rounds/s. The 1917 draws 8.5/s. A parallel tray outlet clears twice the ground at the same speed if both lines can empty. Costs deck space. That's why I'd pick it.

**C · Batch workshop.** Shunt mixed tubs to benches, choose a sorting recipe per batch, belt labelled boxes to hopper racks and sell leftovers. A missing empty tub stalls dispatch. Add a return conveyor or a second bench. Satisfying big payouts, longer gaps between seeing the pile and hearing the gun.

## Belt shop drawing

In city4/07 the intake looks like a fence. In 16 the feet bunch up. Feed sets BeltTile X scale to L / (100 × tile count), squeezes Y to 0.62 and stretches intake Z to 2.2. Draw puts intake round centres 116 cm up over a 96.8 cm tread. Straight runs meet at kinks.

Use the 4A family. All dimensions in cm, unit scale throughout.

- **Straight** 100 × 84, tread 70 wide at Z44, ports X±50. Add a true 50 half. Gate and splitter occupy 100 × 100 cells with side ports at Y±50. Give the gate a removable picker head.
- **Corners** separately export left and right 90° turns, radius 50, entry (−50,0,44), exit (0,±50,44). Drag to preview whole pieces. Finish arbitrary placements with a swivelling telescopic chute, two overlapping rigid 50 sections spanning 50–90. Flag impossible fits.
- **Rise** new cleated ramp, 200 run, 100 rise, Z44 to 144, reverse for descent. Discharge above the hopper's 135 lip. The old BeltIncline starts at 75. Keep it separate. Use 56 cm leg extensions for a Z100 intake tread and seat the load there.
- **Motion** map U by cumulative centreline cm / 100, V across tread. Subtract travelled cm / 100, repeat through joins. Use actual lengths including 78.54 turns and 223.61 ramps. At 100 cm/s send one shallow pocket of up to 30 real rounds every 25 cm. Seat loads on the tread, follow tangent and pitch, stop occupied sections together. Debit on departure, credit on arrival.

## Smallest bet

Replay one bank twice with the same mixed stock, one working 9 mm branch, an empty 1917, one spare picker, short flat belts, side-loading hoppers, one courier and the twin head. Start each firing trial with 12 rounds and a flowing line. Compare seconds to first dry click or heat stop. Keep the bucket. Cut remote R reload, extra roads, new enemies, ramp art and the wider shop from this test.

Pass if three of five players spot escaping 7.62 unaided, change the line and sustain a longer second burst. Then leave the pump available. Do they stay to improve it again?

## For you

- Which moment would you replay first, clearing a whole street or holding the trigger through an entire breach?
- Should I be allowed to sell the last useful round by mistake?
