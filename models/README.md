# 3D models for the car showrooms

Each in-stock car gets a 3D showroom section on its page once `models/<slug>.glb` exists.
Run `python build-cars.py` after adding a file. Cars with no file have no showroom section.

## How to add one
1. Download the model from Sketchfab (sign in, Download, choose **glTF Binary (.glb)**).
2. Shrink it, since most of these are 20 to 150 MB raw:
   `npx @gltf-transform/cli optimize in.glb models/<slug>.glb --compress draco --texture-compress webp --texture-size 2048`
3. Rebuild, open the car page and press **Front**. If the car faces away, set its turn in
   `MODEL_YAW` in build-cars.py (for example `'nissan-gt-r': 180`) and rebuild.
4. Add the model's credit (title, author, licence, link) to credits.html. CC Attribution requires it.

## Candidates found (Sketchfab, downloadable)
NC = non-commercial only. Fine for a portfolio piece, not for a real dealer.

| Car (slug) | Model | Licence |
|---|---|---|
| bmw-m4-competition | 2024 BMW M4 Coupe Competition, sketchfab.com/3d-models/a1ddd0f09bce44dbae1b1c9e0e18dda5 | Free Standard |
| porsche-911-964 | 1989 Porsche 911 (964) Carrera 4, sketchfab.com/3d-models/22edb81d9ccf46c09a1add7a9ebda2c0 | CC BY |
| nissan-gt-r | Nissan Aimgain GT R35 Type 2, sketchfab.com/3d-models/77456704dc1b4d299a23fecdf341003c (body kit) | CC BY |
| mercedes-amg-gt-r | 2017 Mercedes-Benz AMG GT R, sketchfab.com/3d-models/0906f147cd7d4b8d89fabe18cf478f89 | CC BY-NC-SA |
| bmw-m3-competition | 2015 BMW M3 (F80), sketchfab.com/3d-models/54b1070f2cda4dd4bd241d50bf9b2f6c | CC BY |
| toyota-gr-supra | Toyota GR Supra, sketchfab.com/3d-models/9231f2d5e71a43dd87603dc0b339d99d (1.4M faces, compress) | CC BY |
| porsche-911-gt3 | 2022 Porsche 911 GT3 (992), sketchfab.com/3d-models/ba01afbaf32846e598db315be3507db3 (992, not 991.2) | CC BY-NC-SA |
| lamborghini-huracan-evo-spyder | 2019 Lamborghini Huracán EVO Spyder, sketchfab.com/3d-models/12956518b5084ee693c028d49d3eed0e | CC BY |
| honda-nsx | 1991 Honda Acura NSX, sketchfab.com/3d-models/3e57e3ba552c46369f3f7b9f2717e6c5 | CC BY |
| volkswagen-golf-gti | Volkswagen Golf MK5 GTI, sketchfab.com/3d-models/af0ea301317744d882020d00cb471745 | CC BY |
| porsche-taycan-turbo | 2020 Porsche Taycan Turbo S, sketchfab.com/3d-models/3657f54c69c242f09fae93104bb20120 | CC BY-NC-SA |
| ford-mustang-1967 | No 1967 coupe found. Nearest: 1965 Ford Mustang Convertible, sketchfab.com/3d-models/05f2a294087541ab82f681136d134344 | CC BY |

No-login alternative (low-poly, stylised): Nissan GTR by David Sirera on poly.pizza/m/a_HKCtYAv2W (CC BY).
