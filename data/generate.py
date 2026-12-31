"""Builds the SIMULATED dataset. These are not health-centre records."""
import csv
from pathlib import Path
import numpy as np

SEASONS = ["Long dry", "Short rainy", "Short dry", "Long rainy"]
DISEASES = ["Malaria", "Typhoid fever", "Diarrhoea", "Respiratory infection", "Skin infection"]
# Chosen by the author: weight of each disease (column) in each season (row).
WEIGHTS = [[22, 12, 15, 33, 18], [33, 16, 21, 17, 13], [25, 18, 18, 23, 16], [39, 20, 19, 14, 8]]

def main():
    rng = np.random.default_rng(26)
    with Path(__file__).with_name("dataset.csv").open("w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["observation_id", "season", "disease"])
        i = 0
        for season, w in zip(SEASONS, WEIGHTS):
            for d in rng.choice(DISEASES, 150, p=np.array(w) / sum(w)):
                i += 1
                out.writerow([i, season, d])

if __name__ == "__main__":
    main()
