# paleopresto-site

Source for [paleopresto.com](https://paleopresto.com/): the HTML pages, scripts, styles and icons. The site is static (no build step) and is served from a university server (`/www/paleopresto.com` on dantooine), which pulls the pages from this repo.

**This repo is the source of truth for the pages. Never edit them on the server.** The rendered data (maps, time series, proxy pages) is too large for git and lives only on the server; see [Data](#data).

Most updates add a new version of a reconstruction already on the site: [Update a reconstruction](#update-a-reconstruction) covers that. The other sections are collapsed; open them when you need them.

## Contents

- [Get the site](#get-the-site)
- [Update a reconstruction](#update-a-reconstruction)
- [Keep the repo and server in sync](#keep-the-repo-and-server-in-sync)
- [Add a new reconstruction method](#add-a-new-reconstruction-method)
- [Test locally](#test-locally)
- [Upload data to the server](#upload-data-to-the-server)
- [Reference](#reference): site structure, presto-viz, BayGMST
- [Data](#data)
- [Troubleshooting](#troubleshooting)

## Get the site

```bash
git clone https://github.com/paleopresto/paleopresto-site.git
cd paleopresto-site
```

The clone has every page but no data folders, so the visualizer shows missing images for existing datasets. That is expected: to test a change you only need the data for the dataset you are working on, which comes from presto-viz (see below). To browse other datasets locally, copy their `images/<id>/` folders from the server.

Work on a branch and open a pull request, so changes to the visualizer config get a second look before they go live.

## Update a reconstruction

A new version (new proxy data, a new compilation release, a rerun) keeps the dataset id and adds files beside the old ones. Because the version is in every file name, nothing is overwritten, and readers switch versions from the visualizer's menu.

1. **Run the new version.** presto run repos are per version (`presto-LMR-run-presto2k-0_1_0`), so a new version normally means a new run repo. In its `visualize.yml`, keep `site_dataset_id`, `site_dataset_name` and `reference_period` the same, and set `site_version` to the new version, e.g. `'0_2_0'`.
2. **Download the artifact** ([presto-viz](#generating-visualization-files-with-presto-viz)) and copy `viz/assets/<id>/` into `images/<id>/` in your clone. Every new file should contain `_v0_2_0_`; no existing file should be replaced.
3. **Add the version to `versions_available`** in the dataset's config block in `visualizer.html`. The first entry is the default the visualizer opens with, so put the new version first, e.g. `['0_2_0','0_1_0']`.
4. **Check the time range.** One `time_min`, `time_max` and `time_step` serves every version of a dataset. If the new version covers a different span or step, widen the range; ages missing from one version then show a missing image for that version.
5. **Point the links at the new version:** `dataset_link` in the config block, and the landing-page block's Version, Proxies used (compilation version, record count) and Data/Code buttons in `holocene.html` or `common_era.html`.
6. **[Test locally](#test-locally).**
7. **Commit, open a pull request, merge.**
8. **Upload the new data files** ([Upload data](#upload-data-to-the-server)), then **deploy the pages** ([Deploy](#deploy-a-change)). Data first, so the new version never appears in the menu before its images exist.

### Multi-realization datasets (presto 2k)

presto 2k shows individual seed runs as pseudo-versions `<ver>_r<N>`. The visualizer menu labels them "v0.1.0 (realization 2)", and time-series titles "v.0.1.0, realization 2". The policy: the newest version shows 5 realizations, and every older version keeps only `_r1`.

When 0.2.0 arrives:

1. Render it with `n_realizations: '5'` (the count is adjustable in `visualize.yml`).
2. Set `versions_available = ['0_2_0_r1','0_2_0_r2','0_2_0_r3','0_2_0_r4','0_2_0_r5','0_1_0_r1'];`
3. After deploying, delete the old realizations on the server. Each is about 6,690 files and 0.8 GB:

   ```bash
   cd "$SITE/images/presto2k"
   find . -name '*_v0_1_0_r[2-5]_*' | wc -l    # check the count first
   find . -name '*_v0_1_0_r[2-5]_*' -delete
   ```

4. Update the landing-page block's Version line and links. It already says older versions show one realization.

## Keep the repo and server in sync

The server's web root, `/www/paleopresto.com`, is a git checkout of this repo. Pages change there only through `git pull`; the data folders are ignored by git and never touched by it. The `.git` folder holds a `.htaccess` that makes the web server refuse it (403), so it cannot be downloaded from the site.

Rules:

1. **Never edit a page on the server.** Edit in a clone, commit, merge, deploy.
2. **Check for drift before every deploy** (below). If anything shows as modified, stop and resolve it first.
3. **An emergency fix made on the server is committed back the same day**, using the steps under *Drift found*.
4. **Data is uploaded with tar, never committed.** If a data folder ever shows up in `git status`, fix `.gitignore` rather than adding it.
5. **Never commit on the server.** It only pulls; commits are made in a clone and merged on GitHub.

The server has git 1.8.3, so the commands below avoid newer options such as `git -C`. Start each server session with:

```bash
SITE=/www/paleopresto.com
umask 002          # new files stay group-writable for other maintainers
cd "$SITE"
```

### Check for drift

```bash
git fetch origin
git status --short       # must print nothing
```

Any line printed is a page that differs from the repo: ` M` modified on the server, ` D` deleted on the server, `??` a new file that is neither tracked nor ignored.

### Deploy a change

After the pull request is merged:

```bash
git status --short       # must print nothing
git pull --ff-only origin main
git log -1 --oneline     # the commit now live
```

To roll back, `git reset --hard <previous commit>`, then revert the change in the repo so the two agree again.

### Drift found

Someone edited a page on the server. Keep their change if it is wanted:

1. Copy the file to your clone: `scp <user>@<server>:/www/paleopresto.com/<file> <file>`.
2. Commit it with a message saying it was edited on the server, open a pull request, merge.
3. On the server: `git checkout -- <file>`, then deploy as usual. `status` is clean again.

If the change is not wanted, `git checkout -- <file>` restores the repo's version.

<details>
<summary><b>One-time server setup</b> (already done; for a new server, or if <code>.git</code> is lost)</summary>

This turns the existing web root into a checkout without rewriting any page. Block web access to `.git` before it holds anything:

```bash
cd /www/paleopresto.com
umask 002
git init
cat > .git/.htaccess <<'EOF'
<IfModule mod_authz_core.c>
  Require all denied
</IfModule>
<IfModule !mod_authz_core.c>
  Order allow,deny
  Deny from all
</IfModule>
EOF
chmod a+r .git/.htaccess
git config core.sharedRepository group
git remote add origin https://github.com/paleopresto/paleopresto-site.git
```

From a laptop, `curl -s -o /dev/null -w '%{http_code}\n' https://paleopresto.com/.git/config` must print 403. Do not continue until it does. (curl on the server itself cannot reach the site.)

```bash
git fetch origin
git symbolic-ref HEAD refs/heads/main
git reset origin/main                      # sets the index only; files are not touched
git branch --set-upstream-to=origin/main main
git status --short
```

`status` lists only files that are in the repo but were never on the server (on the first setup: `README.md`, `.gitignore`, `.gitattributes`, `tools/make_icon.py`, shown as ` D`). Restore them with `git checkout -- .`, then `git status --short` prints nothing. Anything else it lists is real drift; resolve it before the first deploy.

`.git/.htaccess` is not tracked, so it survives every pull. If `.git` is ever deleted and recreated, recreate the `.htaccess` first.

</details>

## Add a new reconstruction method

<details>
<summary>A new dataset id, folder, config block, landing-page block and icon</summary>

A new method gets its own dataset id, its own `images/<id>/` folder, a config block and a landing-page block; nothing about existing datasets changes. Use this path for a new method (DAMP-21ka) or for a presto rerun of an existing method shown beside its antecedent (presto-Holocene DA after Holocene Reconstruction).

1. **Choose the id and name.** The id is lowercase with no spaces and appears in every file name (`presto_temp12k`, `damp21ka`). The name is what readers see (`presto-Temperature 12k`). New presto products start at version 0.1.0.
2. **Make sure presto-viz can read it.** A NetCDF layout presto-viz has not seen needs detection in script 1, a variable name and a colour ramp ([presto-viz](#generating-visualization-files-with-presto-viz)). A 1D product (one global series, no map) skips presto-viz; see [BayGMST](#1d-reconstructions-baygmst).
3. **Generate the files** with the site inputs set, and copy `assets/<id>/` into `images/<id>/`.
4. **Register it in `visualizer.html`.** Add the id to `datasets_valid`, then add a config block to the `else if` chain ([config block](#the-config-block)). Read `time_min`, `time_max` and `time_step` off the PNG numbers: `ls images/<id>/map_* | head -1` and `| tail -1`. Set `regional_means` to true only if `ts_*_region_*.csv` files exist.
5. **Add a landing-page block** to `holocene.html` (Holocene and deglacial) or `common_era.html` (past 2,000 years), directly after its antecedent. Copy a neighbouring block:

   ```html
   <div class="container py-5">
     <div class="row">
       <div class="col-md-2">
         <p class="text-left"><img class="rounded-circle img-fluid" style="float:left;padding:20px;width:200px;height:200px" src="img/initials_<id>.jpg" alt=""></p>
       </div>
       <div class="col-md-10">
         <h2 class="h1">Full name</h2>
         <p>Description. <strong>Proxies used:</strong> ... <strong>Version:</strong> v0.1.0.</p>
         <a class="btn btn-primary" href="visualizer.html?dataset=<id>">Visualizer</a>
         <a class="btn btn-secondary" href="..." target="_blank" rel="noopener noreferrer">Data</a>
         <a class="btn btn-secondary" href="..." target="_blank" rel="noopener noreferrer">Code</a>
       </div>
     </div>
   </div>
   ```

   If the page has an introductory paragraph listing its reconstructions (`common_era.html` does), add the new one there too.
6. **Make the icon** `img/initials_<id>.jpg` with [`tools/make_icon.py`](tools/make_icon.py): 400 × 400 px, white background, initials in [Kaushan Script](https://fonts.google.com/specimen/Kaushan+Script) in #44546B, matching the existing icons.

   ```bash
   python tools/make_icon.py KaushanScript-Regular.ttf "DAMP/21ka" img/initials_damp21ka.jpg
   ```

7. **[Test locally](#test-locally), commit, merge, [upload the data](#upload-data-to-the-server), [deploy](#deploy-a-change).**

</details>

## Test locally

<details>
<summary>Serve the clone over HTTP and check each dataset</summary>

Opening the files directly (`file://`) fails because the time-series page fetches its CSVs.

```bash
cd paleopresto-site
python -m http.server 8767
# then open http://localhost:8767/
```

Check each new or updated dataset:

- [ ] The landing-page block shows the icon, text and working buttons.
- [ ] `visualizer.html?dataset=<id>` opens without the "not valid" message.
- [ ] The map changes as the time slider moves, from the first to the last age.
- [ ] Every version (and realization) in the menu loads, with the right label.
- [ ] Clicking the map opens a time series titled with the dataset name, version and location.
- [ ] For `regional_means` datasets, a region's time series loads.
- [ ] For BayGMST, the chart, credible bands and downloads appear.

A missing image or a 404 in the browser's network tab almost always means the config block disagrees with the file names: the version string, the time range or step, or the variable name.

</details>

## Upload data to the server

<details>
<summary>Archive, copy, verify, unpack, count</summary>

Tens of thousands of small files upload far faster as one tar archive than through `scp -r`. Pages are not uploaded this way; they are deployed with `git pull`.

**1. Archive** the new files. For a new version, archive the presto-viz artifact folder, so only new files travel. Leave out the unused `ts_*.html` files; they are a third of the files.

```powershell
# Windows PowerShell, keep it on one line
tar -cvf "$HOME\data_<id>_<ver>.tar" --exclude '*/ts_*.html' -C vizdl\<id>\viz\assets <id>
```

```bash
# macOS / Linux
tar -cvf ~/data_<id>_<ver>.tar --exclude '*/ts_*.html' -C vizdl/<id>/viz/assets <id>
```

In PowerShell a backtick inside a path starts an escape sequence (`` `v `` is a vertical tab), so avoid line continuations in tar commands.

On Windows, expect it to be slow: Defender scans every file as tar opens it. In October 2026 the 4 GB presto 2k archive took 15–20 minutes. To see a progress bar, pipe the output through a counter, with `$total` set to the expected file count:

```powershell
$total = 33431
tar -cvf "$HOME\data_presto2k.tar" --exclude '*/ts_*.html' -C vizdl\presto2k\viz\assets presto2k 2>&1 | ForEach-Object -Begin { $n = 0 } -Process { $n++; if ($n % 250 -eq 0) { Write-Progress -Activity "Archiving" -Status "$n / $total files" -PercentComplete ([math]::Min(100, $n * 100 / $total)) } } -End { Write-Progress -Activity "Archiving" -Completed; "$n entries archived" }
```

**2. Copy and verify.**

```powershell
Get-FileHash "$HOME\data_<id>_<ver>.tar" -Algorithm SHA256
scp "$HOME\data_<id>_<ver>.tar" <user>@<server>:~/
```

On the server, `sha256sum ~/data_<id>_<ver>.tar` must print the same hash (case aside).

**3. Unpack** inside `images/` (the archive's paths start with `<id>/`):

```bash
cd "$SITE/images"
tar -xf ~/data_<id>_<ver>.tar --checkpoint=10000 --checkpoint-action=dot; echo
chmod -R g+rwX,a+rX <id>
find <id> -type f | wc -l          # compare with the local count, minus ts_*.html
rm ~/data_<id>_<ver>.tar
```

Server file counts after the October 2026 update, for reference:

| Folder | Files | Note |
| --- | --- | --- |
| `presto2k` | 33,430 | 5 realizations, `ts_*.html` excluded |
| `presto_daholocene` | 8,662 | `ts_*.html` included |
| `damp21ka` | 6,346 | `ts_*.html` included |
| `presto_temp12k` | 5,428 | `ts_*.html` included |
| `baygmst` | 4 | |

</details>

## Reference

<details>
<summary><b>Site structure</b>: pages, file names, the config block</summary>

A gridded dataset is fully described by one config block in `visualizer.html` plus a folder of pre-rendered files in `images/<id>/`. The visualizer builds every file name from the config, so the two must agree exactly.

| File | Role |
| --- | --- |
| `holocene.html`, `common_era.html` | Landing pages: one block per dataset (icon, description, Visualizer and Data/Code buttons) |
| `visualizer.html` | Map viewer, opened as `visualizer.html?dataset=<id>`; one config block per dataset |
| `plot_ts_from_csv.html` | Time-series chart, loads `<name>.csv` passed as `?filename=` |
| `visualizer_1d.html` | Interactive viewer for 1D (global mean) products such as BayGMST |
| `img/initials_<id>.jpg` | Round icon on the landing page |
| `images/<id>/` | All rendered files for a dataset (data, not in git) |
| `vendor/` | Local copies of Bootstrap, Leaflet, Plotly and other libraries |

### Files in images/&lt;id&gt;/

Versions use underscores (`0_1_0`), and ages use five digits (`00250`). `<ver>` is the version, `<var>` the variable (`tas`, `lakestatus`) and `<q>` the quantity (`annual`).

| Pattern | One per |
| --- | --- |
| `map_<id>_v<ver>_<var>_<q>_NNNNN.png` | time step |
| `info_<id>_v<ver>_<var>_<q>_NNNNN.png` | time step |
| `colorbar_<id>_v<ver>_<var>_<q>.png` | version and variable |
| `latlonfiles_<id>_v<ver>_<var>_<q>.csv` | version and variable |
| `ts_<id>_v<ver>_<var>_<q>_lat_<lat>_lon_<lon>.csv` | grid point |
| `ts_<id>_v<ver>_<var>_<q>_region_<code>.csv` | region (only when `regional_means` is true) |

presto-viz also writes a `ts_*.html` beside every CSV. The site never uses them, so they can be left out of uploads.

Each time-series CSV starts with a 12-line header that `plot_ts_from_csv.html` parses by line number, so keep presto-viz's format: dataset name, details (`<id> v.<ver> <var> <q>`), method, location, source URL, reference period, notes, time units and data units, separated by `---` lines.

### The config block

One `else if` branch per dataset, in the chain near line 300 of `visualizer.html`:

```javascript
} else if (dataset == 'presto_daholocene') {
    var dataset_name         = 'presto-Holocene DA';
    var dataset_link         = 'https://github.com/paleopresto/presto-HoloceneDA-run-presto12k-0_1_0';
    var versions_available   = ['0_1_0'];
    var variables_available  = ['tas'];
    var quantities_available = ['annual'];
    var time_min             = -11995;   // ages BP are negative
    var time_max             = -5;
    var time_step            = 10;
    var time_units           = 'yr BP';  // or 'CE'
    var regional_means       = true;     // are there region_*.csv files?
```

The id must also be listed in the `datasets_valid` array just above the chain (around line 292); otherwise the page shows the "dataset not valid" message. `time_min`, `time_max` and `time_step` must match the NNNNN numbers on the PNGs, and the first entry of `versions_available` is the one shown by default.

</details>

<details>
<summary><b>Generating visualization files with presto-viz</b>: CI inputs, artifacts, local runs</summary>

### Generating visualization files with presto-viz

[presto-viz](https://github.com/paleopresto/presto-viz) turns a reconstruction's NetCDF output into the files in `images/<id>/`, already named for the site when its site inputs are set. It runs three scripts: `1_format_data_daholocene_graphem.py` (detects the dataset and writes a standard NetCDF), `2_make_maps_and_ts.py` (PNGs and CSVs) and `3_make_html_file.py` (a standalone viewer page).

#### In CI (presto run repos)

Each run repo calls the reusable workflow from `.github/workflows/visualize.yml`. These `with:` inputs name the output for paleopresto.com:

| Input | Example | Effect |
| --- | --- | --- |
| `site_dataset_id` | `presto2k` | `<id>` in every file name |
| `site_dataset_name` | `'presto 2k'` | Name printed on maps and time-series headers |
| `site_version` | `'0_1_0'` | `<ver>` in file names (underscores) |
| `reference_period` | `'0, 1000'` | Anomaly baseline in yr BP; overrides the run's `configs.yml` |
| `n_realizations` | `'5'` | Seed runs to render for multi-run products (default 3) |

The October 2026 settings:

```yaml
# presto-LMR-run-presto2k-0_1_0/.github/workflows/visualize.yml
uses: paleopresto/presto-viz/.github/workflows/presto-viz-reusable.yml@main
with:
  site_dataset_id: presto2k
  site_dataset_name: 'presto 2k'
  site_version: '0_1_0'
  n_realizations: '5'

# presto-HoloceneDA-run-presto12k-0_1_0: presto_daholocene, 'presto-Holocene DA', '0_1_0', reference_period: '0, 1000'
# presto-Temp12k-run-presto12k-0_1_0:    presto_temp12k,    'presto-Temperature 12k', '0_1_0'
```

All Holocene products on the site use a 0–1 ka baseline. Pin the workflow to `@main`, not a feature branch.

To get the files, run the repo's visualize workflow, then download the `presto-viz-output-<reconstruction_id>` artifact. It is kept for 30 days.

```bash
gh run list -R paleopresto/presto-LMR-run-presto2k-0_1_0 -w visualize.yml
gh run download <run-id> -R paleopresto/presto-LMR-run-presto2k-0_1_0 -p 'presto-viz-output-*' -D vizdl/presto2k
```

The site files are in `viz/assets/<id>/` inside the artifact. Copy that folder's contents to `images/<id>/` unchanged. Ignore the artifact's own `index.html` and `visualizer.html`; they are a standalone viewer for GitHub Pages.

#### Locally (products without a run repo)

DAMP-21ka was rendered this way from its published NetCDF ([Zenodo 13874018](https://doi.org/10.5281/zenodo.13874018), `DAMP21ka.nc`, 3.8 GB, md5 `adf3f6d058c4dca98210c6fc83958f61`). The site inputs become environment variables:

```bash
# conda env from presto-viz/presto_env.yml
export PRESTO_SITE_DATASET=damp21ka
export PRESTO_SITE_NAME='DAMP-21ka'
export PRESTO_SITE_VERSION=1_0_0
export PRESTO_REFERENCE_PERIOD='0, 1000'
# PRESTO_N_REALIZATIONS for multi-run products

DATA=/path/to/DAMP21ka_v1_0_0/   # folder holding DAMP21ka.nc
OUT=/path/to/damp_out/
cd presto-viz
python 1_format_data_daholocene_graphem.py "$DATA"
python 2_make_maps_and_ts.py "$DATA" "$OUT"
python 3_make_html_file.py "$DATA" "$OUT" web_assets/
```

The site files land in `$OUT/viz/assets/damp21ka/`.

A dataset presto-viz does not know yet needs code first. DAMP-21ka needed detection in script 1 (`_is_damp21ka_nc`), the `lakestatus` variable and a colour ramp; it reuses the Holocene Hydroclimate ramp. Script 1 detects datasets from the file it writes (`detect_dataset` in `functions_presto.py`), not from the directory name.

</details>

<details>
<summary><b>1D reconstructions: BayGMST</b></summary>

### 1D reconstructions: BayGMST

Global-mean products have no map, so they skip `visualizer.html` and open in `visualizer_1d.html`, an interactive Plotly page that reads a folder of CSVs named in its URL. BayGMST is the only one so far, linked from `common_era.html` as `visualizer_1d.html?data=images/baygmst/v0_1_0/gmst_reconstruction_data.csv`.

The viewer looks for these files in the folder named by `?data=`:

| File | Needed | Contents |
| --- | --- | --- |
| `gmst_reconstruction_data.csv` | yes | `year`, `T.obs`, `T.mean`, 68% and 95% credible bounds, `type` |
| `run_config.json` | no | Run settings shown under the chart (reduced-proxy method, chains, draws) |
| `fit_post_summaries.csv` | no | Posterior summary table, offered as a download |
| `posterior_draws.csv` | no | Draws of the model parameters; enables the posterior density panels |
| `gmst_reconstruction.nc` | no | NetCDF of the series, for download |

These come from the BayGMST run repo's outputs (`paleopresto/presto-BayGMST-run-presto2k-0_1_0`), the same files its GitHub Pages viewer loads. Plotly is served from `vendor/plotly/plotly-basic.min.js` rather than a CDN.

**New version:** upload the outputs to `images/baygmst/v<ver>/` and update the Visualizer link and Version text in the BayGMST block of `common_era.html`. Old version folders can stay for anyone who has the link.

**Another 1D product:** the viewer's labels and columns are written for BayGMST. A Temperature 12k global mean, for example, would need the viewer generalized first.

</details>

## Data

<details>
<summary>What lives only on the server, and where it comes from</summary>

These folders are ignored by git. The server is the live copy; nothing here is regenerated automatically.

| Folder | Size (Oct 2026) | Source |
| --- | --- | --- |
| `images/<id>/` | 99 GB in total | presto-viz output. presto products (`presto_*`, `damp21ka`, `baygmst`) can be regenerated from their run repos; older datasets came from earlier processing |
| `proxies/` | 2.9 GB | Generated proxy pages for the proxy browser |
| `proxy_images/` | 1.6 GB | Generated proxy plots |
| `education/` | 88 MB | Lesson PDFs linked from `education.html` |
| `testing/` | 571 MB | Test data |

`images/overview/` and `images/ipcc_ar6_region_coords.txt` are small shared assets and are tracked in git.

</details>

## Troubleshooting

<details>
<summary>Symptoms, causes and fixes</summary>

| Symptom | Cause | Fix |
| --- | --- | --- |
| "Dataset not valid" message | id missing from `datasets_valid` | Add it ([config block](#the-config-block)) |
| Blank map at some ages | `time_min`/`time_max`/`time_step` disagree with the PNG numbers | Read them off the first and last `map_*` file |
| Maps or titles name the wrong dataset (e.g. Holocene DA labelled LMR) | Old presto-viz guessed the dataset from the directory name | Use presto-viz `@main`, which detects from the formatted file |
| Anomalies relative to the wrong period | `reference_period` not set, so the run's `configs.yml` applies | Set `reference_period: '0, 1000'` for Holocene products |
| Time-series chart blank | CSV header not in presto-viz's 12-line format | Regenerate with presto-viz rather than editing CSVs |
| `gh run download` finds nothing | Artifacts expire after 30 days | Re-run the repo's visualize workflow |
| `git status` on the server lists a page | Someone edited it on the server | [Drift found](#drift-found) |
| `git status` on the server lists a data folder | A new data folder is not in `.gitignore` | Add it to `.gitignore` in the repo, deploy |
| `git pull --ff-only` refuses | The server has a local commit or edit | Check `status`; never commit on the server |
| tar in PowerShell fails on a path | A stray backtick inside the command | Put the command on one line |
| tar takes 10+ minutes on Windows | Defender scans each file | Exclude `ts_*.html`, run one archive at a time |
| Every line of a page shows as changed | Line endings converted | `.gitattributes` stores files byte for byte; check your editor keeps LF |

</details>

## Open items

- [ ] BayGMST posterior draws: `images/baygmst/v0_1_0/` has no `posterior_draws.csv`, so the posterior panels are hidden. The export is in PR #1 on the official run repo; after it merges, re-dispatch the run and upload the file.
- [ ] presto 2k 0.2.0: trim 0.1.0 to `_r1` when it comes ([Multi-realization datasets](#multi-realization-datasets-presto-2k)).
- [ ] Citations: the presto blocks have no paper citations yet; add a Paper button when they exist.
