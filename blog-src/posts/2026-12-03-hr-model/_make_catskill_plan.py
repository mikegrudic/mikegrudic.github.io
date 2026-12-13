"""Write catskill_plan.csv: a pacing plan for the Catskill 100 at an average TAP of 15:00/mile, with descents limited to
3000 ft/h, and the heart rate it predicts, under Mike's App's fit "Catskills + road, 90 days": my road runs and
Catskills trail runs of the last 90 days, with a grade curve for each surface.

The plan:

1. Mike's App's even-TAP plan whose time is that of 15:00/mile TAP held throughout: each stretch on its surface's
   grade curve, and trail slowed to the road pace of the same steady heart rate.
2. Descents steeper than the limit capped at 3000 ft/h of descent.
3. The rest sped up, still at one even TAP, to finish in the same time.

Heart rate is the app's prediction along that plan: the model at every bootstrap draw of the fit, with the baseline
forecast from the fit's road runs. Needs mikes_app; the leading underscore keeps Quarto from rendering this file.

    python _make_catskill_plan.py path/to/mikes-app-data
"""

import dataclasses
import datetime as dt
import sys
from pathlib import Path

import numpy as np
from mikes_app.core import predict as pr
from mikes_app.core.pacing import M_TO_MI
from mikes_app.server.routes_plan import Ctx, PlanSettingsIn
from mikes_app.server.routes_predict import BaselineIn, FitCtx, forecast_hr

ROUTE, FIT = "20261211-184559-881132", "20261212-235300-255846"  # Catskill 100 - 2027; Catskills + road, 90 days
TAP_MIN_PER_MILE = 15.0
DESCENT_LIMIT_M_PER_S = 3000 * 0.3048 / 3600  # 3000 ft/h
GRID_M = 100.0  # output spacing along the route

root, pid = Path(sys.argv[1]), "me"
settings = PlanSettingsIn(target={"field": "tap", "text": "15:00"}, hold="tap", fit=FIT, surface="route")
c = Ctx(root, pid, ROUTE, settings)
plan, tap = c.plan, c.tap
dist, ele = plan.profile.distance, plan.profile.elevation
length, rise = np.diff(dist), np.diff(ele)
trail = tap.trail_mask(plan.profile)
factor = 0.5 * (plan.factor[:-1] + plan.factor[1:])  # each segment's grade factor, on its surface's curve


def segment_times(u):
    """Seconds per segment holding TAP speed u (m/s): road at GAP speed u, trail at the GAP speed whose steady heart
    rate with the trail offset is that of flat road at u."""
    gap_speed = np.where(trail, tap.trail_speed(u), u)
    return length * factor / gap_speed


u0 = 1609.344 / (60 * TAP_MIN_PER_MILE)
even = segment_times(u0)
assert np.allclose(np.cumsum(even), plan.elapsed_s[1:] - plan.elapsed_s[0], rtol=1e-6), "does not reproduce the app's plan"
total_s = even.sum()

# the limiter: no segment descends faster than the limit
floor = np.where(rise < 0, -rise / DESCENT_LIMIT_M_PER_S, 0.0)


def limited_times(u):
    return np.maximum(segment_times(u), floor)


lo, hi = u0, 3 * u0  # the time falls as u rises: bisect for the even TAP that keeps the total
for _ in range(60):
    mid = 0.5 * (lo + hi)
    lo, hi = (mid, hi) if limited_times(mid).sum() > total_s else (lo, mid)
u1 = 0.5 * (lo + hi)
times = limited_times(u1)
limited = times > segment_times(u1)
elapsed = np.r_[0.0, np.cumsum(times)]

# heart rate along the limited plan, as the app predicts it for a route with road and trail
limited_plan = dataclasses.replace(plan, elapsed_s=elapsed)
session, _ = pr.plan_from_route(limited_plan, trail=trail)
fc = FitCtx(root, pid, "run", FIT, surface="road")
assert tap.fitted, "the fit's own trail offset is in its model; otherwise it would be passed as extra"
_, pred = forecast_hr(fc, session, dt.date.today(), BaselineIn())
hr_lo, hr_mid, hr_hi = np.percentile(pred.draws, [16, 50, 84], axis=0)

# per segment, then onto an even grid in distance (time-weighted means over each grid step)
speed = length / times
gap_speed = speed * factor
tap_speed = np.where(trail, tap.tap_speed(gap_speed), gap_speed)
grid = np.arange(0.0, dist[-1], GRID_M)
t_grid = np.interp(grid, dist, elapsed)
dt_grid = np.diff(np.r_[t_grid, elapsed[-1]])
cum = lambda per_seg: np.interp(np.r_[grid, dist[-1]], dist, np.r_[0.0, np.cumsum(per_seg * times)])
mean_rate = lambda per_seg: np.diff(cum(per_seg)) / dt_grid  # time-weighted mean over each grid step

rows = np.column_stack([
    grid * M_TO_MI,
    np.interp(grid, dist, ele) / 0.3048,
    t_grid / 3600,
    mean_rate(speed),
    mean_rate(gap_speed),
    mean_rate(tap_speed),
    mean_rate(rise / times) * 3600 / 0.3048,
    np.interp(t_grid, pred.t, hr_mid),
    np.interp(t_grid, pred.t, hr_lo),
    np.interp(t_grid, pred.t, hr_hi),
    np.interp(grid, np.r_[0.0, 0.5 * (dist[:-1] + dist[1:])], np.r_[trail[0], trail]) > 0.5,
])
np.savetxt(
    "catskill_plan.csv", rows, delimiter=",",
    fmt=["%.3f", "%.0f", "%.4f", "%.3f", "%.3f", "%.3f", "%.0f", "%.1f", "%.1f", "%.1f", "%d"],
    header="distance_mi,elevation_ft,elapsed_h,speed_m_per_s,gap_m_per_s,tap_m_per_s,vertical_ft_per_h,"
           "hr_bpm,hr_lo_bpm,hr_hi_bpm,trail",
    comments="",
)
print(f"even TAP 15:00 -> {total_s / 3600:.2f} h; limited: even TAP elsewhere {1609.344 / u1 / 60:.2f} min/mi, "
      f"{limited.mean():.1%} of segments ({length[limited].sum() * M_TO_MI:.1f} mi) at the limit; "
      f"trail {length[trail].sum() / dist[-1]:.0%}; HR median {np.median(hr_mid):.0f}, "
      f"range {hr_mid.min():.0f}-{hr_mid.max():.0f} bpm")
