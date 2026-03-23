# ⚡ Regenerative Braking Energy Estimator

> **Portfolio project** — developed as part of a Siemens Mobility Fit4Rail internship application.  
> Demonstrates physics-based modelling, data analysis, and sustainability thinking applied to rail transport.

---

## 📌 Overview

A Python simulation that models how much energy a metro train recovers through **regenerative braking** across a full route. The system calculates kinetic energy at each braking event, applies a configurable recovery efficiency, and visualises cumulative savings and environmental impact — all on a Cairo Metro Line 3 reference route.

---

## 🎯 Relevance to Siemens Mobility

| Siemens Pillar | How This Project Addresses It |
|---|---|
| Electrification | Models energy flow in electric traction systems |
| Sustainability | Quantifies CO₂ avoided through energy recovery |
| Digitalization | Data-driven simulation and dashboard visualisation |
| Rail systems | Physics grounded in real metro operating parameters |

---

## 📊 What the Simulation Produces

### Energy Report (console output)
```
═══════════════════════════════════════════════════════════════════
  REGENERATIVE BRAKING ENERGY ESTIMATOR
  Siemens Mobility — Fit4Rail Project | Roaa Sameh Mohamed
═══════════════════════════════════════════════════════════════════
  Segment                             Peak km/h  Recovered kWh  Cumul. kWh
─────────────────────────────────────────────────────────────────────
  Attaba → Nasser                          87.3         21.440      21.440
  Nasser → Maspero                         84.6         20.134      41.574
  Maspero → Kit Kat                        90.0         22.786      64.360
  ...
─────────────────────────────────────────────────────────────────────
  Total energy recovered (one trip):    167.9 kWh
  Estimated daily savings (300 trains): 50,359 kWh
  CO₂ avoided per day:                  23,669 kg
  Regeneration efficiency assumed:       75%
═══════════════════════════════════════════════════════════════════
```

### 4-Panel Dashboard (`regen_braking_report.png`)

| Panel | What it shows |
|---|---|
| Top-left | Energy recovered per braking event (bar chart) |
| Top-right | Cumulative energy saved across the full trip (line chart) |
| Bottom-left | Speed profile for one inter-station segment with braking zone highlighted |
| Bottom-right | Sensitivity analysis — total savings vs. regeneration efficiency |

---

## 🔬 Physics Model

```
Kinetic Energy:        KE = ½ × m × v²
Energy Recovered:      E_regen = (KE_entry - KE_exit) × η
Units converted:       J → kWh  (÷ 3,600,000)
```

**Train parameters (Cairo Metro Line 3 reference):**

| Parameter | Value |
|---|---|
| Train mass | 350,000 kg (fully loaded 6-car set) |
| Max speed | 90 km/h |
| Regeneration efficiency (η) | 75% (adjustable) |
| Route | Attaba → Omar ibn al-Khattab (8 segments) |
| Egyptian grid CO₂ factor | 0.47 kg CO₂ / kWh |

---

## 🚀 Running the Simulation

```bash
# Clone the repo
git clone https://github.com/roaa-sameh/regen-braking-estimator.git
cd regen-braking-estimator

# Install dependencies
pip install numpy matplotlib

# Run
python regen_braking.py
```

The script prints the energy report and saves `regen_braking_report.png` in the current folder.

---

## 🔧 Customise It

Open `regen_braking.py` and change these constants at the top:

```python
TRAIN_MASS_KG    = 350_000   # change for different train types
MAX_SPEED_KMH    = 90        # change for different line speeds
REGEN_EFFICIENCY = 0.75      # try 0.50 to 0.95 to see sensitivity
STATIONS         = [...]     # replace with any metro route
```

---

## 📁 Repository Structure

```
regen-braking-estimator/
├── regen_braking.py           # Main simulation script
├── regen_braking_report.png   # Generated 4-panel dashboard
├── docs/
│   └── project_report.pdf     # Full technical write-up
└── README.md
```

---

## 👤 Author

**Roaa Sameh Mohamed**  
Mechatronics Engineering — Menoufia University, Year 2  
Built for Siemens Mobility Fit4Rail Internship 2026

---

## 📄 License

MIT — free to use, study, and build upon.
