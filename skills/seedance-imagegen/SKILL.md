---
name: seedance-imagegen
description: Generate images via Seedance/Jimeng using Volcengine Visual Service API. Use when the user wants to create AI-generated images with ByteDance Seedance models. Triggered by "seedance", "jimeng", "volcengine image", or image generation requests when Volcengine credentials are configured.
---

# Seedance Image Generation

Generate images using Seedance models via Volcengine Visual Service API. Cloud-only, no local GPU needed.

## Prerequisites

- Volcengine account with Visual Service enabled
- Access Key and Secret Key from IAM Key Management
- Python package: volcengine-python-sdk

## Setup

```powershell
$env:VOLC_ACCESS_KEY = "your-ak"
$env:VOLC_SECRET_KEY = "your-sk"
pip install volcengine-python-sdk
```

## Usage

Run scripts/seedance_gen.py:

```powershell
python scripts/seedance_gen.py --prompt "PROMPT" --width 1024 --height 1024
```

### Options

| Flag | Default | Description |
|------|---------|-------------|
| --prompt | (required) | Image description |
| --negative-prompt | none | What to avoid |
| --req-key | high_aes_general_v20_L | Model selection |
| --width | 1024 | Image width |
| --height | 1024 | Image height |
| --seed | -1 | Random seed |
| --steps | 20 | Sampling steps |
| --scale | 7.0 | CFG scale |
| --n | 1 | Number of images (1-4) |
| --out | output/seedance/output.png | Save path |
| --no-save | false | Print URLs only |

### List models

```powershell
python scripts/seedance_gen.py --list-models
```

## Troubleshooting

If credentials are missing, guide user to set VOLC_ACCESS_KEY and VOLC_SECRET_KEY.
If SDK is missing, run: pip install volcengine-python-sdk