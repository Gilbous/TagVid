# ModiPix

Application **100 % locale** (aucun serveur, aucune donnée envoyée sur le réseau) pour recadrer une image à des dimensions exactes :

1. Saisissez la **largeur** et la **hauteur** cibles (en pixels).
2. **Importez une image** (PNG ou JPEG).
3. L'image est redimensionnée **sans changer ses proportions** pour couvrir au moins les dimensions cibles.
4. Un **cadre aux dimensions cibles** est proposé (centré) : déplacez-le **à la souris** pour choisir la zone à conserver.
5. **Enregistrez** le résultat via la boîte de dialogue d'enregistrement native de Windows (PNG ou JPEG).

L'image enregistrée a exactement les dimensions saisies, sans déformation.

## Prérequis

- Python 3.10+ avec tkinter (inclus dans les installations standard de Python sur Windows)
- Windows, macOS ou Linux

## Installation

```bash
pip install -r requirements.txt
```

## Lancement

```bash
python modipix.py
```

## Tests

```bash
python -m unittest test_core -v
```

## Fichiers

- `modipix.py` : interface graphique (tkinter) — saisie des dimensions, import, cadre déplaçable à la souris, enregistrement
- `core.py` : logique de redimensionnement / recadrage (testable sans écran)
- `test_core.py` : tests unitaires
- `requirements.txt` : unique dépendance (Pillow)

## Exécutable Windows autonome (optionnel)

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name ModiPix modipix.py
```

L'exécutable `ModiPix.exe` est généré dans `dist/`.
