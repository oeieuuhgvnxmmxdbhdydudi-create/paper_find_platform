from services.summarize import summarize

sample = '''We propose a novel copula-based method for solar forecasting. The method uses a hierarchical vine copula to model dependencies and a nonparametric estimator to capture marginal distributions. Experiments on 10 years of solar irradiance data show improvements over baseline approaches in RMSE and MAE. In conclusion, the copula-based approach provides better uncertainty quantification and improved point forecasts.'''

print(summarize(sample))
