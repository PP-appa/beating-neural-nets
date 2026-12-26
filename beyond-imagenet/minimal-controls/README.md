# Minimal Fashion-MNIST baseline controls

A small ladder of non-neural controls for Fashion-MNIST, included as a sanity check on how far fixed features plus a linear readout can go before any representation learning is involved. Every rung uses the same closed-form ridge regression readout (one-hot targets, solved directly rather than by gradient descent); only the input features change.

## Setup

- Data: Fashion-MNIST, first 20,000 training images and first 5,000 test images (20k/5k).
- Readout: ridge regression in closed form, `(X^T X + alpha I)^-1 X^T Y`, with an unregularized bias term.
- No data augmentation, no learned features, and no iterative training anywhere in the ladder.

## Results

| Rung | Features | Readout | Test accuracy (20k/5k) |
| --- | --- | --- | ---: |
| 1 | Raw pixels (28x28, scaled to [0, 1]) | Ridge regression | 80.94% |
| 2 | Hand-crafted features (downsampled image, row/column projections, quadrant means, gradient statistics, and HOG) | Ridge regression | 82.46% |
| 3 | Random features (fixed random projection with a ReLU nonlinearity) | Ridge regression | 85.98% |

## Reading the ladder

- Raw pixels already clear 80%, so a linear model on the image itself is a non-trivial floor.
- Hand-crafted features buy about 1.5 points over raw pixels, showing that simple spatial summaries help a linear readout.
- Fixed random features buy another ~3.5 points with no learning in the feature layer at all, which is the control any learned representation should be compared against before claiming the learning itself is doing the work.

## Running

```bash
python baselines.py
```

The script downloads Fashion-MNIST on first run (cached under `data/`), builds each feature set, fits the ridge readout in closed form, and prints the test accuracy for every rung. It depends only on NumPy.
