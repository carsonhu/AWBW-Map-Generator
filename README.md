# AWBW Map Generator

A GAN-based map generator for Advance Wars by Web (AWBW) competitive 1v1 maps.

## Overview

This project uses Generative Adversarial Networks (GANs) to generate playable AWBW maps by learning from ~7,600 user-created maps. The generator enforces 180° rotational symmetry (Rotate 2Q) to ensure balanced gameplay.

## Features

- **Data Scraping**: Automated scraper for AWBW maps (S/A/B rank, 1v1)
- **Tile Normalization**: Canonicalizes rotational variants and army-specific terrain
- **Symmetry Enforcement**: Generates symmetric maps by design
- **WGAN-GP Architecture**: Stable training with Wasserstein loss

## Project Structure

```
awbw-map-generator/
├── data/
│   ├── raw/              # Downloaded map files
│   └── processed/        # Preprocessed tensors
├── src/
│   ├── scraper.py        # AWBW map scraper
│   ├── preprocessing.py  # Tile mapping and normalization
│   ├── dataset.py        # PyTorch dataset
│   ├── models/
│   │   ├── generator.py
│   │   └── discriminator.py
│   └── train.py
├── notebooks/            # Jupyter notebooks for exploration
└── checkpoints/          # Saved model weights
```

## Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

### 1. Scrape Maps
```bash
python src/scraper.py --ranks S A B --max-maps 7600
```

### 2. Train Model
```bash
python src/train.py --epochs 1000 --batch-size 64
```

### 3. Generate Maps
```bash
python src/generate.py --num-maps 10 --output generated/
```

## References

- [MarioGAN](https://arxiv.org/abs/1805.00728)
- [DoomGAN](https://arxiv.org/abs/1804.09154)
- [AWBW Terrain Map](https://awbw.amarriner.com/terrain_map.php)
