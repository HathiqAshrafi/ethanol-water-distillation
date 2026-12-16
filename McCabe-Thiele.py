import numpy as np
import matplotlib.pyplot as plt

# ============================================================
# 1. DATA, SPECS AND PRICES (edit here for experiments)
# ============================================================
# Ethanol-water equilibrium data at 1 atm (Perry's Handbook)
# x = mole fraction ethanol in LIQUID
# y = mole fraction ethanol in VAPOR
x_eq = np.array([0.0, 0.019, 0.0721, 0.0966, 0.1238, 0.1661, 0.2337, 0.2608,
                 0.3273, 0.3965, 0.5079, 0.5198, 0.5732, 0.6763, 0.7472, 0.8943])
y_eq = np.array([0.0, 0.170, 0.3891, 0.4375, 0.4704, 0.5089, 0.5445, 0.5580,
                 0.5826, 0.6122, 0.6564, 0.6599, 0.6841, 0.7385, 0.7815, 0.8943])

# --- What the column needs to do (mole fraction ethanol) ---
xF = 0.10   # feed: 10% ethanol going in
xD = 0.80   # distillate: 80% ethanol out the top
xB = 0.02   # bottoms: only 2% ethanol left in the water out the bottom

# --- Energy inputs ---
F = 100.0        # feed rate, kmol/h
LAMBDA = 40.0    # heat of vaporization, kJ/mol (average of ethanol and water)

# --- Cost inputs ---
STAGE_COST = 5000     # $ per stage per year
ENERGY_COST = 240     # $ per kW per year


# ============================================================
# 2. READ THE EQUILIBRIUM CURVE BOTH WAYS
# ============================================================
def y_from_x(x):
    return np.interp(x, x_eq, y_eq)

def x_from_y(y):
    return np.interp(y, y_eq, x_eq)


# ============================================================
# 3. MINIMUM REFLUX
# ============================================================
x_check = np.linspace(xF, xD - 0.0001, 2000)         # 2000 points between xF and xD
slopes = (xD - y_from_x(x_check)) / (xD - x_check)   # slope from (xD, xD) to each point
s_max = slopes.max()                                 # the line that just touches the curve
R_min = s_max / (1 - s_max)                          # solve s = R/(R+1) for R


# ============================================================
# 4. STAGES FOR ANY R, AND SWEEP R
# ============================================================
def count_stages(R):

    y_int = R / (R + 1) * xF + xD / (R + 1)   # where top line meets feed line
    x, y = xD, xD
    stages = 0
    while x > xB:
        x = x_from_y(y)                        # across to the curve
        stages += 1
        if x > xF:
            y = R / (R + 1) * x + xD / (R + 1)            # top line
        else:
            y = xB + (y_int - xB) / (xF - xB) * (x - xB)  # bottom line
        if stages > 100:
            return None                        # R too close to R_min
    return stages

# --- Sweep R from 1.1x to 4x R_min ---
R_values = np.linspace(1.1 * R_min, 4 * R_min, 30)
stage_counts = [count_stages(r) for r in R_values]


# ============================================================
# 5. ENERGY: REBOILER DUTY
# ============================================================
D = F * (xF - xB) / (xD - xB)     # product flow out the top, kmol/h

def reboiler_duty(R):

    V = (R + 1) * D                       # vapor flow, kmol/h
    return V * 1000 / 3600 * LAMBDA       # kmol/h -> mol/s, x kJ/mol = kW

duties = [reboiler_duty(r) for r in R_values]


# ============================================================
# 6. COST OPTIMIZATION -> PICK R
# ============================================================
column_costs = [STAGE_COST * n for n in stage_counts]
energy_costs = [ENERGY_COST * q for q in duties]
total_costs = [c + e for c, e in zip(column_costs, energy_costs)]

best = np.argmin(total_costs)          # position of the lowest total
R = R_values[best]                     # design R = cost-optimal R


# ============================================================
# 7. OPERATING LINES AT THE OPTIMAL R
# ============================================================
# --- Top operating line (rectifying section) ---
def rectifying_y(x):

    return R / (R + 1) * x + xD / (R + 1)

# --- Where the top line meets the feed line ---
x_int = xF                    # saturated liquid feed -> vertical feed line at xF
y_int = rectifying_y(xF)      # height of the top line at that x

# --- Bottom operating line (stripping section) ---
def stripping_y(x):

    slope = (y_int - xB) / (x_int - xB)
    return xB + slope * (x - xB)


# ============================================================
# 8. STEP OFF THE STAGES AT THE OPTIMAL R
# ============================================================
x, y = xD, xD            # start where the top product leaves
points = [(x, y)]        # save every corner so we can draw the staircase
stages = 0

while x > xB:            # keep going until the liquid is pure enough
    # 1. Across to the equilibrium curve: liquid on this tray
    x = x_from_y(y)
    points.append((x, y))
    stages += 1

    # 2. Down to the operating line: vapor coming up from the tray below
    if x > xF:
        y = rectifying_y(x)     # still above the feed -> green line
    else:
        y = stripping_y(x)      # below the feed -> red line
    points.append((x, y))

    if stages > 100:            # safety stop in case something is wrong
        print("Too many stages -- something is off")
        break


# ============================================================
# 9. SUMMARY
# ============================================================
print("=== Ethanol-water column summary ===")
print(f"Feed: {xF:.2f}  ->  Distillate: {xD:.2f}, Bottoms: {xB:.2f}")
print(f"Minimum reflux ratio R_min:  {R_min:.2f}")
print(f"Cost-optimal R:              {R:.2f} ({R / R_min:.1f} x R_min)")
print(f"Theoretical stages:          {stages}")
print(f"Distillate flow D:           {D:.1f} kmol/h")
print(f"Reboiler duty:               {reboiler_duty(R):.0f} kW")
print(f"Total cost:                  ${total_costs[best]:,.0f} per year")


# ============================================================
# 10. PLOTS
# ============================================================
# McCabe-Thiele diagram at the optimal R
plt.figure()
plt.plot(x_eq, y_eq, "b-o", label="Equilibrium curve")
plt.plot([0, 1], [0, 1], "k--", label="y = x")
plt.plot([xF, xD], [rectifying_y(xF), rectifying_y(xD)], "g-", label="Top operating line")
plt.plot([xB, x_int], [xB, y_int], "r-", label="Bottom operating line")
plt.plot([xF, xF], [xF, y_int], "m-", label="Feed line")
px, py = zip(*points)        # split the list of (x, y) corners into two lists
plt.plot(px, py, "k-", lw=1, label=f"{stages} stages")
plt.xlabel("x (ethanol in liquid)")
plt.ylabel("y (ethanol in vapor)")
plt.title(f"McCabe-Thiele at optimal R = {R:.2f}")
plt.legend()

# Stages and energy vs R
fig, ax1 = plt.subplots()
ax1.plot(R_values, stage_counts, "o-", color="tab:blue")
ax1.set_xlabel("Reflux ratio R")
ax1.set_ylabel("Number of stages", color="tab:blue")

ax2 = ax1.twinx()                         # second y-axis on the right
ax2.plot(R_values, duties, "s-", color="tab:red")
ax2.set_ylabel("Reboiler duty (kW)", color="tab:red")
ax2.axvline(R, color="gray", ls="--")

plt.title("Reflux vs Stages and Energy")

# Cost curves
plt.figure()
plt.plot(R_values, column_costs, label="Column (trays)")
plt.plot(R_values, energy_costs, label="Energy")
plt.plot(R_values, total_costs, "k-", lw=2, label="Total")
plt.axvline(R, color="gray", ls="--")
plt.xlabel("Reflux ratio R")
plt.ylabel("Cost ($/year)")
plt.title("Finding the optimal reflux ratio")
plt.legend()

plt.show()