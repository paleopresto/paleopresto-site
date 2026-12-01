"""Overview figures for the Presto reconstructions, in the style of
michaelerb/paleopresto 2_make_webpages/3_make_overview_figs.py:
zonal-mean dT (colors) with the global mean and its 2.5-97.5% range, relative to 0-1 ka."""
import sys, glob, numpy as np, xarray as xr
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm

runs, outdir = sys.argv[1], sys.argv[2]

def figure(name, version, age, lat, zonal, gm_members, x_range, y_range, maxval, lw, kind, lat_bounds=None):
    year = 1950 - age
    ref = (age >= 0) & (age < 1000)
    zonal = zonal - np.nanmean(zonal[ref], axis=0)
    gm_members = gm_members - np.nanmean(np.nanmean(gm_members, axis=1)[ref])
    gmt = np.nanmean(gm_members, axis=1)
    lo, hi = np.nanpercentile(gm_members, 2.5, axis=1), np.nanpercentile(gm_members, 97.5, axis=1)
    if year.min() > -2000: t, tlab = year, 'Year (CE)'
    else: t, tlab = age, 'Age (yr BP)'
    levels = np.arange(-maxval, maxval + .1, maxval / 10); cmap = plt.colormaps['bwr']
    plt.figure(figsize=(20, 14)); ax1 = plt.subplot2grid((1, 1), (0, 0))
    if kind == 'contourf':
        h = ax1.contourf(t, lat, zonal.T, cmap=cmap, levels=levels, extend='both')
    else:
        tb = np.concatenate([[t[0] - (t[1]-t[0])/2], (t[:-1]+t[1:])/2, [t[-1] + (t[-1]-t[-2])/2]])
        h = ax1.pcolormesh(tb, lat_bounds, zonal.T, cmap=cmap, norm=BoundaryNorm(levels, ncolors=cmap.N, clip=True))
    cb = plt.colorbar(h, orientation='horizontal', ax=ax1, fraction=0.08, pad=0.09)
    ax1.set_xlim(x_range); ax1.set_ylim(-90, 90)
    ax1.set_xlabel(tlab, fontsize=20); ax1.set_ylabel(r'Latitude ($^\circ$)', fontsize=20)
    ax1.tick_params(axis='both', which='major', labelsize=20); cb.ax.tick_params(labelsize=20)
    cb.set_label(r'Zonal mean $\Delta$T ($^\circ$C)', fontsize=20)
    ax1.set_title(r'$\Delta$T in ' + name + ' v' + version.replace('_', '.'), fontsize=32)
    ax2 = ax1.twinx()
    ax2.plot(t, gmt, color='k', linewidth=lw); ax2.fill_between(t, lo, hi, facecolor='k', alpha=0.15)
    ax2.axhline(0, color='k', linewidth=1, linestyle='dashed', alpha=.5); ax2.set_ylim(y_range)
    ax2.set_ylabel(r'Global mean $\Delta$T ($^\circ$C) and 2.5 - 97.5th percentile range', fontsize=20)
    ax2.tick_params(axis='both', which='major', labelsize=20)
    ax1.yaxis.tick_right(); ax1.yaxis.set_label_position('right')
    ax2.yaxis.tick_left(); ax2.yaxis.set_label_position('left')
    out = f'{outdir}/overview_{name.lower().replace("-", "_")}_v{version}_tas_annual.png'
    plt.savefig(out, dpi=150, bbox_inches='tight', pad_inches=0.0); plt.close(); print(out)

# Presto12k-DA (Holocene DA output, split by age into parts)
parts = sorted(glob.glob(f'{runs}/presto-HoloceneDA-run-presto12k-0_2_0/parts/*.nc'))
ds = xr.concat([xr.open_dataset(p)[['recon_tas_mean', 'recon_tas_global_mean']] for p in parts], dim='ages').sortby('ages')
figure('Presto12k-DA', '0_2_0', ds.ages.values.astype(float), ds.lat.values,
       ds.recon_tas_mean.mean('lon').values, ds.recon_tas_global_mean.values,
       [12000, 0], [-3, 1.25], 5, 3, 'contourf')

# Presto12k-MultiMethod (30-degree bands on a 5-degree grid)
ds = xr.open_dataset(f'{runs}/presto-Temp12k-run-presto12k-0_2_0/reconstruction-44211333975/reconstruction.nc').sortby('time', ascending=False)
age = 1950 - ds.time.values.astype(float)
z = ds.tas.mean('lon').values
band_edges = np.arange(-90, 91, 30)
zb = np.stack([np.nanmean(z[:, (ds.lat.values > a) & (ds.lat.values < b)], axis=1) for a, b in zip(band_edges[:-1], band_edges[1:])], axis=1)
figure('Presto12k-MultiMethod', '0_2_0', age, None, zb, ds.tas_gm.values,
       [12000, 0], [-3, 1.25], 5, 3, 'pcolormesh', lat_bounds=band_edges)

# Presto2k-DA (cfr/LMR, mean over seeds for the field)
ds = xr.open_dataset(f'{runs}/presto-LMR-run-presto2k-0_2_0/combined_recon.nc')
figure('Presto2k-DA', '0_2_0', 1950 - ds.time.values.astype(float), ds.lat.values,
       ds.tas.mean(['seed', 'lon']).values, ds.tas_gm.values,
       [0, 2000], [-.5, .85], 2, 1, 'contourf')
