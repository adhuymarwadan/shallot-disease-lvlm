"""
Path terpusat proyek. Di-anchor ke root lewat __file__ (bukan cwd), supaya
skrip bisa dijalankan dari folder mana pun tanpa path relatif yang pecah.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]   # .../shallot-disease-lvlm
DATA_DIR = ROOT / "data"
SAMPLES_DIR = DATA_DIR / "samples"
RESULTS_DIR = ROOT / "results"
METRICS_DIR = RESULTS_DIR / "metrics"
FIGURES_DIR = RESULTS_DIR / "figures"
