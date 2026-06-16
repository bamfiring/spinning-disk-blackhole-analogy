"""
Spinning Disk -> Black Hole Analogy: signal analysis.

Loads phyphox .xls exports (columns: 't (s)', 'a (m/s2)'), removes button-click
spikes, detects the critical time t_c from the RMS envelope, extracts the
precession angular velocity Omega(t) via sliding-window FFT, and fits the
power-law exponent beta in  Omega ~ (1 - t/t_c)^(-beta).

Usage:
    python analyze.py
"""
import glob
import numpy as np
import pandas as pd


def get_omega_sliding(t, a, dt, window_sec=0.5, step_sec=0.1, fmin=10, fmax=60):
    """Extract Omega(t) by taking the dominant FFT frequency in sliding windows."""
    win_n = int(window_sec / dt)
    step_n = int(step_sec / dt)
    t_out, om_out = [], []
    i = 0
    while i + win_n < len(a):
        seg = a[i:i + win_n]
        freqs = np.fft.rfftfreq(win_n, d=dt)
        mag = np.abs(np.fft.rfft(seg))
        mask = (freqs >= fmin) & (freqs <= fmax)
        if mask.any():
            peak_f = freqs[mask][np.argmax(mag[mask])]
            t_out.append(t[i + win_n // 2])
            om_out.append(2 * np.pi * peak_f)
        i += step_n
    return np.array(t_out), np.array(om_out)


def analyze_run(filepath):
    df = pd.read_excel(filepath, engine="xlrd")
    t = df["t (s)"].values
    a = df["a (m/s\u00b2)"].values
    dt = np.mean(np.diff(t))
    gmax = np.max(np.abs(a))

    # remove start-button spike
    front = int(len(t) * 0.15)
    fs = np.where(np.abs(a[:front]) > gmax * 0.30)[0]
    cut = (fs[-1] + int(0.3 / dt)) if len(fs) else int(0.5 / dt)
    cut = min(cut, len(t) - 1)

    # remove stop-button spike
    tail = int(len(t) * 0.93)
    ts = np.where(np.abs(a[tail:]) > gmax * 0.6)[0]
    end = (tail + ts[0] - int(0.15 / dt)) if len(ts) else len(t) - 1
    end = max(cut + 40, min(end, len(t) - 1))

    seg_t, seg_a = t[cut:end], a[cut:end]
    if len(seg_t) < 80:
        return None

    # RMS envelope -> t_c (last point above 50% of max RMS)
    win = int(0.3 / dt)
    rms = np.array([np.sqrt(np.mean(seg_a[max(0, i - win):i + win] ** 2))
                    for i in range(len(seg_a))])
    active = np.where(rms > np.max(rms) * 0.5)[0]
    if len(active) < 5:
        return None
    tc = seg_t[active[-1]]

    t_pre, a_pre = seg_t[:active[-1]], seg_a[:active[-1]]
    if len(t_pre) < 60:
        return None

    t_om, om = get_omega_sliding(t_pre, a_pre, dt)
    if len(t_om) < 5:
        return None
    med = np.median(om)
    keep = (om > med * 0.6) & (om < med * 1.6)
    t_om, om = t_om[keep], om[keep]
    if len(t_om) < 5:
        return None

    x = np.log(np.clip(1 - t_om / tc, 1e-6, None))
    y = np.log(om)
    slope, intercept = np.polyfit(x, y, 1)
    beta = slope
    yp = np.polyval([slope, intercept], x)
    r2 = 1 - np.sum((y - yp) ** 2) / np.sum((y - np.mean(y)) ** 2)
    gamma = 1 / (2 * beta) - 1 if beta != 0 else np.nan
    return dict(tc=tc, beta=beta, gamma=gamma, r2=r2, n=len(t_om))


def main():
    files = sorted(glob.glob("data/trials/*.xls"))
    betas = []
    print(f"{'file':<40} {'beta':>9} {'R2':>7} {'tc':>6}")
    for f in files:
        res = analyze_run(f)
        if res:
            betas.append(res["beta"])
            print(f"{f:<40} {res['beta']:>+9.4f} {res['r2']:>7.3f} {res['tc']:>6.2f}")
    betas = np.array(betas)
    n = len(betas)
    if n:
        ci = 1.96 * np.std(betas, ddof=1) / np.sqrt(n)
        print(f"\nn = {n}")
        print(f"beta = {np.mean(betas):.4f} +/- {ci:.4f} (95% CI)")
        print(f"beta > 0: {np.sum(betas > 0)}/{n}")


if __name__ == "__main__":
    main()
