import requests

payload = {
    'abstract': (
        'We propose a novel copula-based method for solar forecasting. '
        'The method uses a hierarchical vine copula to model dependencies and a nonparametric '
        'estimator to capture marginal distributions. Experiments on 10 years of solar irradiance '
        'data show improvements over baseline approaches in RMSE and MAE. In conclusion, the '
        'copula-based approach provides better uncertainty quantification and improved point forecasts.'
    )
}

try:
    r = requests.post('http://127.0.0.1:8000/api/summarize', json=payload, timeout=5)
    print(r.status_code)
    print(r.text)
except Exception as e:
    print('Request failed:', e)
