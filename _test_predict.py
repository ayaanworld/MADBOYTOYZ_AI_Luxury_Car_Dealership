import sys, os, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '.')

from ml.predict import predict_price

tests = [
    dict(brand='BMW', model_name='5 Series', year=2019, kms=35000, fuel_type='Petrol', city='Mumbai'),
    dict(brand='Mercedes-Benz', model_name='E-Class', year=2020, kms=20000, fuel_type='Diesel', city='Delhi'),
    dict(brand='Audi', model_name='A6', year=2018, kms=50000, fuel_type='Petrol', city='Bangalore'),
    dict(brand='Ferrari', model_name='488 GTB', year=2021, kms=5000, fuel_type='Petrol', city='Mumbai'),
    dict(brand='Rolls-Royce', model_name='Ghost', year=2022, kms=1000, fuel_type='Petrol', city='Delhi'),
    dict(brand='Lamborghini', model_name='Huracan', year=2020, kms=8000, fuel_type='Petrol', city='Chennai'),
    dict(brand='Porsche', model_name='911', year=2021, kms=10000, fuel_type='Petrol', city='Pune'),
]

print("=" * 60)
print("ML INFERENCE TEST")
print("=" * 60)
for t in tests:
    try:
        result = predict_price(**t)
        raw = result.get('price')
        price = f"Rs {raw/100000:.2f}L" if raw else result.get('error', 'N/A')
        model = result.get('model_used', 'N/A')
        r2 = result.get('metrics', {}).get('R2', 0) or 0
        print(f"  {t['brand']:15s} {t['model_name']:15s} → {price}  (model={model}, R²={r2:.4f})")
        for w in result.get('warnings', []):
            print(f"    ⚠  {w}")
    except Exception as e:
        import traceback
        print(f"  FAIL {t['brand']}: {e}")
        traceback.print_exc()

print("=" * 60)
print("DONE")
