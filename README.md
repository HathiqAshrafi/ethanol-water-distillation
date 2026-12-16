# Ethanol-Water Distillation: McCabe-Thiele Design and Reflux Optimization

A Python model of a binary distillation column that separates a dilute ethanol-water feed. It uses the McCabe-Thiele method to find the number of theoretical stages, then trades off column size against reboiler energy to find the cost-optimal reflux ratio.

![McCabe-Thiele diagram](mccabe_thiele.png)

## Problem

| Spec | Value |
|---|---|
| Feed | 100 kmol/h, 10 mol% ethanol, saturated liquid |
| Distillate (top) | 80 mol% ethanol |
| Bottoms | 2 mol% ethanol |
| Pressure | 1 atm |

The distillate target is kept below the ethanol-water azeotrope (~89.4 mol%).

## Method

1. **Vapor-liquid equilibrium:** experimental ethanol-water x–y data at 1 atm (Perry's Chemical Engineers' Handbook), with linear interpolation between points.
2. **Minimum reflux:** The rectifying line touches the equilibrium curve near the top of the column before it reaches the feed line. R_min is found as the steepest line from (x_D, x_D) that still touches the curve between x_F and x_D.
3. **Operating lines:** rectifying and stripping lines from component mass balances, meeting on a vertical feed (q) line.
4. **Stage stepping:** stages are stepped off from the top of the column down to the bottoms spec.
5. **Energy:** distillate flow comes from the overall mass balance. Vapor flow is V = (R + 1)D, and reboiler duty = V × heat of vaporization.
6. **Optimization:** annualized column cost (per stage) plus energy cost (per kW) is summed over a sweep of R from 1.1× to 4× R_min. The minimum total cost gives the design R.

## Results

At the base-case prices ($5,000 per stage per year, $240 per kW per year):

| Result | Value |
|---|---|
| Minimum reflux ratio, R_min | 1.05 |
| Cost-optimal reflux ratio | 1.99 (1.9 × R_min) |
| Theoretical stages | 12 |
| Distillate flow | 10.3 kmol/h |
| Reboiler duty | 341 kW |
| Total annual cost | ~$142,000 per year |

**The optimum depends on prices:**

| Stage cost ($/yr) | Energy cost ($/kW/yr) | Optimal R | × R_min | Stages |
|---|---|---|---|---|
| 5,000 (base case) | 240 | 1.99 | 1.9 | 12 |
| 5,000 | 480 (expensive energy) | 1.47 | 1.4 | 17 |
| 10,000 (expensive column) | 240 | 2.62 | 2.5 | 10 |

When energy gets more expensive, the optimum moves toward R_min: less reflux, more trays. When equipment gets more expensive, it moves toward higher reflux and a shorter column.

![Stages and energy vs reflux](stages_energy.png)
![Cost optimization](cost_optimization.png)

## Key takeaways

- With the feed and both product purities fixed, the product flows are fixed by the mass balance. Reflux only decides *how* the separation is achieved: more trays (low R) or more reboiling (high R).
- Stage count falls steeply just above R_min and then levels off, while energy rises linearly with R. That makes the total-cost curve a lopsided U.
- Most stages are spent in the top section, where the equilibrium curve flattens toward the azeotrope.

## Assumptions and limitations

- Constant molar overflow (reasonable for ethanol-water, whose heats of vaporization are similar)
- Theoretical (100% efficient) stages
- Saturated-liquid feed only
- Linear interpolation between 16 VLE data points, so R_min is an estimate
- A single average heat of vaporization (40 kJ/mol)
- Rough, illustrative cost figures. Cost per stage is constant and doesn't depend on column diameter.

## Future improvements

- **Column diameter:** vapor load rises with R, so the column must get wider. Scale cost per stage with diameter (∝ √V).
- **Tray efficiency:** convert theoretical stages to actual trays (typically 50–70% efficiency).
- **Condenser cooling water** and reboiler/condenser heat-exchanger capital costs, both of which scale with R + 1
- **Bottoms purity as a variable:** maximize profit (ethanol revenue − column cost − energy cost) over both R and x_B
- Support for other feed conditions (subcooled, partially vaporized)
- **Column temperature profile** from T–x–y data

## How to run

```
pip install numpy matplotlib
python McCabe-Thiele.py
```

The script prints a summary and shows three plots. All inputs (specs, feed rate, prices) are at the top of the file.

## References

- Perry's Chemical Engineers' Handbook: ethanol-water vapor-liquid equilibrium data at 1 atm
- McCabe, Smith & Harriott, *Unit Operations of Chemical Engineering*: McCabe-Thiele method