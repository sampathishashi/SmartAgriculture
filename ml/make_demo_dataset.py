"""Generates a SYNTHETIC demo dataset (ml/datasets/demo_crop_data.csv) so the project runs offline.
Ranges are rough approximations of typical crop conditions. It is NOT real measured data.
For your report/viva, download the real 'Crop Recommendation Dataset' (Kaggle) and save it as
ml/datasets/Crop_recommendation.csv (columns: N,P,K,temperature,humidity,ph,rainfall,label). train_model.py prefers it."""
import numpy as np, pandas as pd
rng = np.random.default_rng(42)
# crop: (N, P, K, temp, humidity, ph, rainfall) as (mean, std)
P = {"rice": [(80,12),(48,10),(40,6),(23,2),(82,4),(6.4,.5),(230,40)], "maize": [(78,12),(48,10),(20,5),(22,3),(65,6),(6.3,.5),(85,20)],
     "chickpea": [(40,10),(68,10),(80,6),(18,2),(17,4),(7.3,.5),(80,15)], "cotton": [(120,12),(46,8),(20,4),(24,2),(80,5),(6.9,.5),(80,15)],
     "banana": [(100,12),(80,8),(50,5),(27,2),(80,4),(6.0,.5),(105,15)], "mango": [(20,8),(28,8),(30,6),(31,3),(50,5),(5.8,.5),(95,20)],
     "lentil": [(18,8),(68,10),(20,4),(25,4),(65,6),(6.9,.5),(46,10)], "coffee": [(100,12),(28,8),(30,5),(25,2),(58,5),(6.8,.4),(158,25)]}
rows = []
for crop, spec in P.items():
    d = np.column_stack([rng.normal(m, s, 100) for m, s in spec]); d[:, 5] = np.clip(d[:, 5], 4, 9); d[:, 3:5] = d[:, 3:5].clip(5, 100)
    rows.append(pd.DataFrame(d.clip(0), columns=["N","P","K","temperature","humidity","ph","rainfall"]).assign(label=crop))
pd.concat(rows).round(2).to_csv("datasets/demo_crop_data.csv", index=False); print("wrote datasets/demo_crop_data.csv")
