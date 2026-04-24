# AF Storm Model Calibration Improvement Plan

## Current Status (Critical)

| Metric | Simulated | Observed | Gap |
|--------|-----------|----------|-----|
| Peak Q (2.5–2.16) | **3.71 m³/s** | **10.45 m³/s** | −64% |
| Total Volume (2.5–2.16) | **2.73×10⁶ m³** | **4.90×10⁶ m³** | −44% |
| NSE | **−1.12** | — | Strong negative |
| PBIAS | **−43.4%** | — | Severe under-prediction |
| Baseflow at t₀ | **~0.2 m³/s** | **2.44 m³/s** | −92% |

---

## Root-Cause Analysis

### 1. MANNING Parameter NOT Applied (Primary Cause of Low Peak)
- `param.cali` contains `MANNING,0.05`, but the C++ executable reads calibration values from MongoDB collection `PARAMETERS_SPEC`, **not** from the text file directly.
- Current `PARAMETERS_SPEC` is **empty** — the file was never imported.
- The model therefore falls back to the **spatial raster MANNING** data stored in GridFS (`0_MANNING`).
- Spatial MANNING statistics:
  - Median = **1.70**
  - Mean = **1.67**
  - Min = 0.00, Max = 1.70
- A Manning’s n of ~1.7 is **physically unrealistic** for overland flow and causes extreme flow retardation, flattening the hydrograph peak and delaying its arrival.

### 2. Groundwater Initial Storage Too Low (Primary Cause of Low Baseflow & Volume)
- Groundwater module (`GW_RSVR`) parameters:
  - `gw0` = 100 mm (initial groundwater depth)
  - `Kg` = 0.005 (recession coefficient)
  - `gwmax` = 300 mm
- Theoretical baseflow produced by these defaults:
  ```
  qg = gw0 × (1 − exp(−Kg·dt_days)) × nCells × cellWidth² / (1000 × dt)
     ≈ 100 × 1.73×10⁻⁵ × 68406 × 900 / (1000 × 300)
     ≈ 0.36 m³/s
  ```
- Observed baseflow at simulation start is **2.44 m³/s** — the model starts with **~85% less** groundwater discharge.
- Low initial storage means early-storm rainfall that percolates past the soil layer is absorbed into the groundwater reservoir rather than contributing to streamflow, artificially depressing total volume.

### 3. Soil Moisture Initialization Leaves Room for Excess Infiltration
- `MOIST_IN` (initial soil-water ratio) spatial median = **0.66**.
- After the earlier fix (`m_soilWtrSto` initialized from `m_soilPor` instead of `m_soilFC`), the soil starts at 66% of porosity.
- For a wet pre-storm condition (observed baseflow is high), the soil should be closer to saturation. A higher ratio (0.85–0.95) would reduce infiltration capacity and increase surface runoff during the storm.

### 4. Rainfall Data Appears Reasonable
- HydroClimate DB contains 5-min precipitation (`TYPE='P'`) for the storm period.
- Peak intensity ≈ 12.96 mm/h, total ≈ 136 mm over 4 days (Station 1).
- This is sufficient to generate the observed peak of 10.45 m³/s on a 61.6 km² basin, so rainfall magnitude is **not** the limiting factor.

### 5. Conductivity Distribution
- Spatial `0_CONDUCTIVITY` positive median ≈ **3.76 mm/h**.
- 46% of records are zero (likely no-data for deeper layers), but the active surface-layer values are in the 2.6–4.7 mm/h range.
- This is moderately high for a forested mountainous basin; lowering it would reduce infiltration and boost surface runoff (QS).

---

## Proposed Improvement Steps

### Phase A — Fix Calibration Infrastructure (Must-Do)
**Goal:** Ensure `param.cali` values actually reach the C++ model at runtime.

1. **Import `param.cali` into MongoDB `PARAMETERS_SPEC`**
   - Use SEIMS Python API (`run_seims.py::ImportCalibratedParameters`) or a standalone script.
   - Verify the collection is populated with at least `MANNING`.
   - Alternatively, write a small Python script that reads `param.cali` and inserts documents into `PARAMETERS_SPEC` with the correct `CHANGE` code (`VC` = value change, `RC` = relative change, `AC` = additive change).

2. **Confirm C++ Reads the Override**
   - Run the model with `-cali 0` (or whichever ID corresponds to the first entry in `CALI_VALUES`).
   - Check `DataCenterMongoDB.cpp` logs for parameter-overwrite messages.
   - Add temporary debug prints in `ImplicitKinematicWave.cpp` to print the min/max Manning used if needed.

3. **Add Additional Parameters to `param.cali`**
   The current file only has one line. Expand it to control the key storm-response knobs:
   ```csv
   MANNING,0.05,VC
   GW0,500,VC
   Kg,0.02,VC
   MOIST_IN,0.90,RC
   ```
   (Use `RC` for `MOIST_IN` because the spatial raster should be scaled up by 0.90/0.66 ≈ 1.36×; verify SEIMS `CHANGE` semantics first.)

### Phase B — Adjust Physical Parameters
**Goal:** Match baseflow first, then peak, then shape.

| Parameter | Current | Proposed | Rationale |
|-----------|---------|----------|-----------|
| **MANNING** | ~1.70 (spatial) | **0.05** | Realistic overland roughness; drastically speeds up hillslope routing and raises peak. |
| **GW0** | 100 mm | **400–600 mm** | Brings initial baseflow from ~0.4 m³/s toward observed 2.4 m³/s. |
| **Kg** | 0.005 | **0.02–0.05** | Increases groundwater release rate so stored water contributes to Q rather than staying in aquifer. |
| **MOIST_IN** | 0.66 | **0.85–0.95** | Pre-storm soil closer to saturation → less infiltration excess → more surface runoff (QS) and interflow (QI). |
| **Conductivity** | 3.76 mm/h (spatial) | **1.0–2.0 mm/h** (global or scaled) | Reduces Green-Ampt infiltration, forcing more water to remain on the surface or in shallow interflow. |

**Implementation order (iterative):**
1. Apply MANNING + GW0 + Kg → check baseflow and total volume.
2. If volume is still low, raise MOIST_IN.
3. If peak is still low (after MANNING fix), lower Conductivity.

### Phase C — Validation & Iteration
**Goal:** Quantify each change and avoid compensating errors.

1. **Automated Evaluation Script**
   - Re-use the existing Python script that merges `observed_Q_storm.csv` (StationID=1) with the last section of `Q.txt` (outlet).
   - Compute NSE, PBIAS, RMSE, peak error, volume error, and lag time.
   - Run after every parameter change.

2. **Component-wise Diagnosis**
   - Track `QS.txt`, `QI.txt`, `SBQG.txt`.
   - Target ratio after calibration (approximate):
     - QS (surface) should carry the storm pulse → peak should be dominated by QS.
     - QI (interflow) should provide the recession limb.
     - SBQG (groundwater) should provide the stable baseflow (~2+ m³/s).

3. **Stop Criteria**
   - NSE > 0.5 (acceptable)
   - NSE > 0.7 (good)
   - |PBIAS| < 15%
   - Peak error < 20%

---

## Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| `PARAMETERS_SPEC` import overwrites or conflicts with spatial data | Use `VC` (value change) for global overrides; keep backups of the DB before import. |
| Raising `gw0` too high causes `m_storage` to hit `gwmax` (300 mm) and crash or truncate | Either raise `gwmax` simultaneously, or verify that `GW_RSVR.cpp` actually enforces the cap (code inspection suggests it may not). |
| Lowering Conductivity too much makes soil impermeable and creates unphysical flash peaks | Step down gradually (3.76 → 2.0 → 1.0) and inspect QS vs QI split. |
| MANNING=0.05 may be too low for forest litter | 0.05 is a common literature value for grass/forest overland flow; if peaks overshoot, nudge to 0.08. |

---

## Expected Outcome

After implementing Phases A & B:
- **Baseflow** should rise from ~0.2 to **>1.5 m³/s** immediately at t₀, approaching 2.4 m³/s.
- **Peak flow** should rise from 3.7 to **>7 m³/s** simply from MANNING=0.05 (faster hillslope delivery).
- **Total volume** should increase toward **>4.0×10⁶ m³** as groundwater contributes more and less water is trapped in subsurface storage.
- **NSE** should move from strongly negative toward **0.3–0.6** in the first iteration, with further tuning targeting >0.5.
