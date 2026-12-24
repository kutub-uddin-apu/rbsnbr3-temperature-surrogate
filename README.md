# Temperature sensitivity and surrogate modeling of lead-free RbSnBr₃ solar cells

This repository is the first step of a research project on machine learning–based stability prediction for lead-free perovskite solar cells. It uses the public SCAPS-1D simulation data from our published RbSnBr₃ study to answer three questions:

1. How fast does simulated efficiency drop as the cell heats up, and does the electron transport layer change that rate?
2. Can common machine learning models predict performance at temperatures they never saw during training?
3. Which device parameters move efficiency the most when each one is changed on its own?

All results come from **device simulations, not measured cells**. The models here are simulation-based surrogate models.

## Data

The raw files in `data/raw/` come from this public dataset, used under its CC BY 4.0 license:

> Ghosh, A. (2025). *All Data for RbSnBr3* [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.17045881

The dataset supports this paper:

> Reza, M. S., Moumita, M., Ghosh, A., Bappy, M. A., Rahman, A., Reza, M. S., Apu, K. U., Chaudhry, A. R., Imran, M. A., & Alam, K. (2025). Enhancing RbSnBr₃ perovskite solar cells performances: Machine learning-driven optimization of active layers and electron transport materials using SCAPS-1D. *The European Physical Journal Plus, 140*, 990. https://doi.org/10.1140/epjp/s13360-025-06937-2

Files used:

| File | Contents |
|---|---|
| `Figure 15.xlsx` | V_OC, J_SC, FF and PCE from 270 to 360 K for four electron transport layers (Devices I–IV) |
| `Figure 17,18.xlsx` | One-at-a-time sweeps of ten parameters (100 points each) for the optimized ITO/WS₂/RbSnBr₃ device, including temperature from 275 to 500 K |

| Device | Structure |
|---|---|
| I | ITO/SnS₂/RbSnBr₃ |
| II | ITO/CdS/RbSnBr₃ |
| III | ITO/C₆₀/RbSnBr₃ |
| IV | ITO/WS₂/RbSnBr₃ (optimized) |

## How to run

```bash
pip install -r requirements.txt
cd src
python analysis.py
```

The script writes `results/metrics.json` and three figures to `results/figures/`.

## Results

### 1. Temperature coefficients

Linear fits of simulated PCE against temperature:

| Set | PCE at 300 K (%) | dPCE/dT (points per K) | Relative change (% per K) | dV_OC/dT (mV per K) |
|---|---|---|---|---|
| Device I (270–360 K) | 29.67 | −0.029 | −0.097 | −0.22 |
| Device II (270–360 K) | 30.93 | −0.035 | −0.113 | −0.35 |
| Device III (270–360 K) | 31.45 | −0.046 | −0.146 | −0.69 |
| Device IV (270–360 K) | 33.25 | −0.050 | −0.149 | −0.67 |
| Device IV (275–500 K) | 33.25 | −0.049 | −0.149 | −0.75 |

The most efficient device (WS₂) also loses efficiency fastest with heat. In this simulation, choosing the transport layer is a trade-off between peak efficiency and thermal sensitivity.

![PCE vs temperature](results/figures/pce_vs_temperature_devices.png)

### 2. Can the models predict hotter conditions they never saw?

Each model was trained on Device IV data at or below 425 K and tested on 425–500 K:

| Model | Random 80/20 split R² | Held-out hot range R² | Held-out hot range MAE (points) |
|---|---|---|---|
| Linear | 1.000 | 0.999 | 0.03 |
| Quadratic | 1.000 | 0.999 | 0.02 |
| Random forest | 0.999 | **−3.39** | 1.94 |

On a random split every model looks almost perfect. On the unseen hot range, the random forest fails: tree models cannot predict values outside the range they were trained on, so its prediction stays flat while true efficiency keeps falling. Random forest is the model family used in our published study. For stability and degradation prediction, where the goal is to forecast conditions not yet tested, this points to models that can extrapolate, such as physics-informed or parametric models, and to testing them on held-out conditions rather than random splits.

![Extrapolation test](results/figures/extrapolation_test.png)

### 3. One-at-a-time sensitivity

Range of simulated PCE across each parameter sweep, with all other parameters held at their optimized values:

| Parameter | PCE range (points) |
|---|---|
| Bulk defect density | 28.4 |
| Interface defect density | 14.7 |
| Left contact work function | 11.9 |
| Temperature | 11.1 |
| Bandgap | 8.5 |
| Doping | 8.4 |
| Absorber thickness | 3.6 |
| Hole mobility | < 0.01 |
| Electron mobility | < 0.01 |
| Dielectric permittivity | < 0.01 |

Defect densities dominate. Mobility and dielectric permittivity barely change PCE when varied one at a time near the optimized design. Our published random forest ranked dielectric permittivity as highly important, so the two methods disagree on that parameter. One-at-a-time sweeps cannot capture interactions between parameters, so the gap is worth testing with a joint, multi-parameter design of experiments.

![One-at-a-time sensitivity](results/figures/oat_sensitivity.png)

## Limitations

- All data are SCAPS-1D simulations. Real cells also degrade through humidity, light soaking, ion migration and other effects that this dataset does not model.
- Temperature is the only stress variable, and the sweeps change one parameter at a time.
- The Device I–IV comparison covers only 270–360 K.

## Next steps

1. Generate a joint multi-parameter simulation dataset so models can learn interactions.
2. Add public experimental stability data for lead-free perovskites.
3. Compare random forest, gradient boosting, Gaussian processes and physics-informed models on held-out temperature and stress conditions.

## Author

Kutub Uddin Apu, co-author of the RbSnBr₃ study (software, validation, formal analysis).

## License

Code: MIT License (see `LICENSE`). Data in `data/raw/`: CC BY 4.0, © Avijit Ghosh, redistributed unchanged with attribution.
