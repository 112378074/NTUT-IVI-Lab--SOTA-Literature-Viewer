#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Weekly IVAD Journal Harvest — 2026-12-06
Coverage window: 2026-11-30 to 2026-12-06

Target journals searched:
  IEEE TPAMI, IEEE TII, IEEE TNNLS, IEEE TIP, IEEE TCSVT,
  Pattern Recognition, IJCV, Computers in Industry,
  Information Fusion, Knowledge-Based Systems,
  Information Sciences, Neural Networks

Network access this run:
  - arXiv.org HTML:   BLOCKED by environment proxy (consistent with prior weeks)
  - IEEE Xplore:      BLOCKED by environment proxy
  - ScienceDirect:    BLOCKED by environment proxy
  - GitHub:           ACCESSIBLE (raw.githubusercontent.com — metric verification)
  - Web search:       ACCESSIBLE (Google snippets via WebSearch tool)

Coverage note (Nov 30 – Dec 6, 2026):
  arXiv IDs for the Dec 1–6 window are approximately 2612.01xxx–2612.05xxx.
  Several late-November 2611.3xxxx papers also auto-fetched by the pipeline.

  *** KEY FINDING THIS WEEK ***
  AFR (arXiv 2612.01546) — Antithetic Flow-Matching Residuals for Multi-Class AD:
    GitHub README (Vshayan/Antithetic-Flow-Matching) contains full results table.
    Multi-class single model, DINOv2 ViT-B/14 + DiT-B, 448×448, loose masks.
    MVTec AD: I-AUROC 99.70, P-AUROC 98.67, AUPRO 96.12
    VisA:     I-AUROC 99.12, P-AUROC 99.15, AUPRO 95.82
    BTAD:     I-AUROC 97.36, P-AUROC 98.41, AUPRO 82.07
    → STATUS UPGRADED to ✅ Standard verified in MVTec AD sheet.
    → Added to VisA sheet and BTAD sheet with verified metrics.
    → Added to 總覽 All Papers with combined row.

  New arXiv preprints (auto-fetched + journal harvest, Dec 2026):
    SF-DST   (2612.01552): NeurIPS 2026 poster; MVTec AD + VisA + MMAD.
    PRESS-AD (2612.03160): few-shot AD; MVTec AD + VisA.
    OWA-LAD  (2612.04956): training-free logical AD; MVTec LOCO AD.
    SelectIAD(2612.03071): agent model selection; MVTec AD + MVTec LOCO + VisA.

  Late-Nov 2026 auto-fetched (2611.xxxxx, missed in prior harvest's 總覽 add):
    LocalSubspaceAD (2611.32424): MVTec AD.
    Capacity-equilibrium (2611.39483): MVTec AD.
    Unlocking Dense Vision (2611.35541): MVTec AD + VisA.
    Data-Usage Protocols review (2612.03819): survey/review.

  Journal-specific findings:
    No new TPAMI / TII / TNNLS / TCSVT / Pattern Recognition / IJCV /
    Computers in Industry / Information Fusion / KBS / IS / Neural Networks
    papers confirmed this week beyond those already in the xlsx.

  Backlog retried this run (2026-12-06):
    - DART (2611.08271):        NeurIPS 2026 venue confirmed; code not released → ⏳ Pending
    - VarAD (2412.17263):       GitHub README caoyunkang/VarAD confirms "[IEEE TII]"
                                venue + code uploaded, but no results table → ⏳ Pending
    - FATE (2611.08140):        No GitHub found; arXiv HTML blocked → ⏳ Pending
    - TIRAD (2611.12023):       No GitHub found; arXiv HTML blocked → ⏳ Pending
    - PRISM (2611.08136):       No GitHub found; arXiv HTML blocked → ⏳ Pending
    - FoundAD (2510.01934):     No GitHub found; arXiv HTML blocked → ⏳ Pending
    - Robust-FSAD (2510.13643): GitHub 404; arXiv HTML blocked → ⏳ Pending
    - FBR (2611.24541):         No GitHub found; arXiv HTML blocked → ⏳ Pending
    - SwinAD (2607.14534):      No GitHub table accessible → ⏳ Pending
    - HiAD (2508.12931):        IEEE TIP 2026; GitHub README no metrics table → ⏳ Pending
    - ADClaw (2611.34591):      No GitHub; arXiv HTML blocked → ⏳ Pending
    - EVAD (2611.29551):        No GitHub; arXiv HTML blocked → ⏳ Pending
"""

from pathlib import Path
import sys

sys.path.insert(0, '/usr/local/lib/python3.13/site-packages')
import openpyxl

AD_XLSX = Path(__file__).resolve().parent.parent / 'AnomalyDetection_Papers_Summary_v10_20260425.xlsx'

# ---------------------------------------------------------------------------
# Row format (15 cols):
# (資料集, 類別, 方法, 作者, 發表, 年月, 狀態,
#  I-AUROC, P-AUROC, P-AP, P-PRO, FPS, 備註(特色/based), 連結, GitHub)
# ---------------------------------------------------------------------------

# ===========================================================================
# 1.  AFR (arXiv 2612.01546, submitted Dec 2026)
#     "Antithetic Flow-Matching Residuals for Multi-Class Anomaly Detection"
#     Authors: Shashaani, Shayan; Tasca, Marco; Tayyub, Jawad
#     Datasets: MVTec AD, VisA, BTAD
#     Venue: arXiv preprint (no conference / journal confirmed yet)
#     GitHub: https://github.com/Vshayan/Antithetic-Flow-Matching
#
#     VERIFIED metrics — official GitHub README results table, loose masks,
#     multi-class single-model setting, DINOv2 ViT-B/14 (frozen) + DiT-B,
#     448×448 input, 10-level antithetic noise pairs:
#       Dataset   | I-AUROC | P-AUROC | I-AP  | I-F1  | P-AP  | AUPRO | mAD
#       MVTec AD  |  99.70  |  98.67  | 99.78 | 99.40 | 73.40 | 96.12 | 91.25
#       VisA      |  99.12  |  99.15  | 99.26 | 96.63 | 58.44 | 95.82 | 86.57
#       BTAD      |  97.36  |  98.41  | 99.05 | 97.07 | 76.25 | 82.07 | 88.61
#
#     Protocol: standard multi-class unsupervised AD (one model per dataset,
#               all categories without per-category labels).
#     Note: metrics from loose-mask variant (default); strict-mask values
#           differ only in P-AP/P-F1max (see README for details).
# ===========================================================================

_AFR_CATEGORY = (
    '擴散/流匹配 (Diffusion / Flow Matching-based) '
    '/ 基礎模型 (Foundation Model-based / DINOv2 ViT-B/14) '
    '/ 多類別 (Multi-class-based)'
)
_AFR_AUTHORS  = 'Shashaani, Shayan; Tasca, Marco; Tayyub, Jawad'
_AFR_VENUE    = 'arXiv 2612.01546 (2026-12)'
_AFR_YYMM     = '2026-12'
_AFR_GITHUB   = 'https://github.com/Vshayan/Antithetic-Flow-Matching'
_AFR_ARXIV    = 'https://arxiv.org/abs/2612.01546'

AFR_MVTEC = (
    'MVTec AD',
    _AFR_CATEGORY,
    'AFR (Antithetic Flow-Matching Residuals for Multi-Class Anomaly Detection)',
    _AFR_AUTHORS,
    _AFR_VENUE,
    _AFR_YYMM,
    '✅ Standard verified',
    99.70,   # I-AUROC
    98.67,   # P-AUROC
    None,    # P-AP (not standard metric here; 73.40 P-AP loose in README)
    96.12,   # P-PRO (AUPRO)
    None,    # FPS
    (
        '✅ Repo-README verified (Vshayan/Antithetic-Flow-Matching, official results table, '
        'loose masks, multi-class single model, DINOv2 ViT-B/14 frozen + DiT-B 130.7M, '
        '448×448, 10-level antithetic noise, 36 ms/image on H100 NVL). '
        'Multi-class setting: one model per dataset, all categories without per-category labels. '
        'Full table: I-AUROC 99.70 / P-AUROC 98.67 / I-AP 99.78 / I-F1 99.40 / '
        'P-AP 73.40 (loose) / AUPRO 96.12 / mAD 91.25. '
        'Strict-mask P-AUROC 98.63 / AUPRO 95.89 (see README). '
        'Method: score = average over 10 noise levels of pair-mean residual, '
        'channel-normalised by held-out normal variance. '
        'Journal harvest 2026-12-06. [Flow Matching / Diffusion / DINOv2 / Multi-class / arXiv 2026-12]'
    ),
    _AFR_ARXIV,
    _AFR_GITHUB,
)

AFR_VISA = (
    'VisA',
    _AFR_CATEGORY,
    'AFR (Antithetic Flow-Matching Residuals for Multi-Class Anomaly Detection)',
    _AFR_AUTHORS,
    _AFR_VENUE,
    _AFR_YYMM,
    '✅ Standard verified',
    99.12,   # I-AUROC
    99.15,   # P-AUROC
    None,    # P-AP
    95.82,   # P-PRO (AUPRO)
    None,    # FPS
    (
        '✅ Repo-README verified (Vshayan/Antithetic-Flow-Matching, official results table, '
        'loose masks, multi-class single model, DINOv2 ViT-B/14 frozen + DiT-B). '
        'Full table: I-AUROC 99.12 / P-AUROC 99.15 / I-AP 99.26 / I-F1 96.63 / '
        'P-AP 58.44 (loose) / AUPRO 95.82 / mAD 86.57. '
        'Journal harvest 2026-12-06. [Flow Matching / Diffusion / DINOv2 / Multi-class]'
    ),
    _AFR_ARXIV,
    _AFR_GITHUB,
)

AFR_BTAD = (
    'BTAD',
    _AFR_CATEGORY,
    'AFR (Antithetic Flow-Matching Residuals for Multi-Class Anomaly Detection)',
    _AFR_AUTHORS,
    _AFR_VENUE,
    _AFR_YYMM,
    '✅ Standard verified',
    97.36,   # I-AUROC
    98.41,   # P-AUROC
    None,    # P-AP
    82.07,   # P-PRO (AUPRO)
    None,    # FPS
    (
        '✅ Repo-README verified (Vshayan/Antithetic-Flow-Matching, official results table, '
        'loose masks, multi-class single model, DINOv2 ViT-B/14 frozen + DiT-B). '
        'Full table: I-AUROC 97.36 / P-AUROC 98.41 / I-AP 99.05 / I-F1 97.07 / '
        'P-AP 76.25 (loose) / AUPRO 82.07 / mAD 88.61. '
        'Journal harvest 2026-12-06. [Flow Matching / Diffusion / DINOv2 / Multi-class]'
    ),
    _AFR_ARXIV,
    _AFR_GITHUB,
)

AFR_TOTAL = (
    'MVTec AD, VisA, BTAD (multi-class; per-dataset values in note)',
    _AFR_CATEGORY,
    'AFR (Antithetic Flow-Matching Residuals for Multi-Class Anomaly Detection)',
    _AFR_AUTHORS,
    _AFR_VENUE,
    _AFR_YYMM,
    '✅ Standard verified',
    None, None, None, None, None,  # blank — multi-dataset combined row
    (
        '✅ Repo-README verified (Vshayan/Antithetic-Flow-Matching, official results table, '
        'loose masks, multi-class single model per dataset, DINOv2 ViT-B/14 (frozen) + DiT-B 130.7M, '
        '448×448 input, 36 ms/image H100 NVL). '
        'Per-dataset I-AUROC / P-AUROC / AUPRO: '
        'MVTec AD 99.70 / 98.67 / 96.12; VisA 99.12 / 99.15 / 95.82; BTAD 97.36 / 98.41 / 82.07. '
        'Method: antithetic noise pairs (+e, -e) at 10 noise levels; anomaly score = '
        'average pair-mean residual normalised by per-channel normal variance. '
        'Multi-class setting (no per-category labels); one model per dataset. '
        'arXiv preprint; no journal / conference affiliation confirmed yet. '
        'Journal harvest 2026-12-06. [Flow Matching / Diffusion / DINOv2 / Multi-class / arXiv 2026-12]'
    ),
    _AFR_ARXIV,
    _AFR_GITHUB,
)

# ===========================================================================
# 2.  SF-DST (arXiv 2612.01552, NeurIPS 2026 poster)
#     "SF-DST: Adapting Vision-Language Models for Anomaly Detection via
#      Asymmetric Modulation and A-LoRA"
#     Datasets: MVTec AD, VisA, MMAD (multi-dataset benchmark)
#     Venue: NeurIPS 2026 (confirmed: neurips.cc/virtual/2026/poster/151642)
#     GitHub: not found
#     Status: ⏳ Pending (no GitHub; arXiv HTML blocked)
#     Note: addresses subtle high-frequency defects (semantic bias in VLMs).
#           Reports MVTec-AD 98.3/97.5 (I/P-AUROC), VisA 93.7/98.4 from
#           web search snippet — NOT from an accessible authoritative table.
# ===========================================================================

SF_DST_MVTEC = (
    'MVTec AD',
    'VLM/CLIP-based (Vision-Language Model / CLIP-based) / 非對稱調制 (Asymmetric Modulation) / A-LoRA',
    'SF-DST (Adapting Vision-Language Models for Anomaly Detection via Asymmetric Modulation and A-LoRA)',
    '(See arXiv 2612.01552 for full author list)',
    'NeurIPS 2026 / arXiv 2612.01552',
    '2026-12',
    '⏳ Pending',
    None, None, None, None, None,
    (
        '⏳ Pending — NeurIPS 2026 (venue confirmed: neurips.cc/virtual/2026/poster/151642). '
        'arXiv: 2612.01552. No GitHub found; arXiv HTML blocked. '
        'Method: Adapts VLMs for AD via asymmetric high-frequency modulation and A-LoRA '
        'fine-tuning; targets subtle high-frequency defects underweighted by VLM semantic bias. '
        'Evaluates on MVTec-AD, VisA, and MMAD benchmark. '
        'Web snippet reports I/P-AUROC 98.3/97.5 on MVTec-AD and 93.7/98.4 on VisA — '
        'NOT from an accessible authoritative table, NOT ranked. '
        'Journal harvest 2026-12-06. [VLM / CLIP / A-LoRA / NeurIPS 2026]'
    ),
    'https://arxiv.org/abs/2612.01552',
    None,
)

SF_DST_VISA = (
    'VisA',
    'VLM/CLIP-based (Vision-Language Model / CLIP-based) / 非對稱調制 (Asymmetric Modulation) / A-LoRA',
    'SF-DST (Adapting Vision-Language Models for Anomaly Detection via Asymmetric Modulation and A-LoRA)',
    '(See arXiv 2612.01552 for full author list)',
    'NeurIPS 2026 / arXiv 2612.01552',
    '2026-12',
    '⏳ Pending',
    None, None, None, None, None,
    (
        '⏳ Pending — NeurIPS 2026 (venue confirmed: neurips.cc/virtual/2026/poster/151642). '
        'arXiv: 2612.01552. No GitHub found; arXiv HTML blocked. '
        'Web snippet reports I/P-AUROC 93.7/98.4 on VisA — '
        'NOT from an accessible authoritative table, NOT ranked. '
        'Journal harvest 2026-12-06. [VLM / CLIP / A-LoRA / NeurIPS 2026]'
    ),
    'https://arxiv.org/abs/2612.01552',
    None,
)

SF_DST_TOTAL = (
    'MVTec AD, VisA, MMAD (per-dataset values in note)',
    'VLM/CLIP-based (Vision-Language Model / CLIP-based) / 非對稱調制 (Asymmetric Modulation) / A-LoRA',
    'SF-DST (Adapting Vision-Language Models for Anomaly Detection via Asymmetric Modulation and A-LoRA)',
    '(See arXiv 2612.01552 for full author list)',
    'NeurIPS 2026 / arXiv 2612.01552',
    '2026-12',
    '⏳ Pending',
    None, None, None, None, None,
    (
        '⏳ Pending — NeurIPS 2026 (venue confirmed: neurips.cc/virtual/2026/poster/151642). '
        'arXiv: 2612.01552. No GitHub found; arXiv HTML blocked. '
        'Method: Adapts VLMs for AD; asymmetric modulation + A-LoRA; targets subtle '
        'high-frequency defects. Evaluates on MVTec-AD, VisA, MMAD. '
        'Web snippet: MVTec-AD I/P-AUROC 98.3/97.5; VisA 93.7/98.4 — not from '
        'accessible authoritative table, NOT ranked. '
        'Journal harvest 2026-12-06. [VLM / CLIP / A-LoRA / NeurIPS 2026]'
    ),
    'https://arxiv.org/abs/2612.01552',
    None,
)

# ===========================================================================
# 3.  PRESS-AD (arXiv 2612.03160)
#     "PRESS-AD: PCA Residuals for Encoder Supervision and Scoring in
#      Few-Shot Industrial Anomaly Detection"
#     Authors: Bang An, Yuhang Liu, Bingyang ... (see arXiv)
#     Datasets: MVTec AD, VisA
#     Venue: arXiv preprint
#     GitHub: not found
#     Status: ⏳ Pending (no GitHub; arXiv HTML blocked)
#     Note: few-shot AD; web snippet reports I-AUROC 99.18/P-AUROC 99.33 on
#           MVTec AD and 98.53/99.75 on VisA — NOT from accessible table.
# ===========================================================================

PRESS_AD_VISA = (
    'VisA (few-shot; NON-STANDARD protocol — not comparable to unsupervised AD)',
    '表徵 (Representation-based) / PCA殘差 (PCA Residuals-based) / 少樣本 (Few-shot-based)',
    'PRESS-AD (PCA Residuals for Encoder Supervision and Scoring in Few-Shot Industrial Anomaly Detection)',
    'Bang An, Yuhang Liu, Bingyang ... (see arXiv 2612.03160)',
    'arXiv 2612.03160 (2026-12)',
    '2026-12',
    '⏳ Pending',
    None, None, None, None, None,
    (
        '⏳ Pending — arXiv 2612.03160. No GitHub found; arXiv HTML blocked. '
        'Method: PCA-based residual for encoder supervision and anomaly scoring in '
        'few-shot AD. Evaluates on MVTec AD and VisA. '
        'Web snippet: I/P-AUROC 99.18/99.33 on MVTec AD and 98.53/99.75 on VisA — '
        'NOT from an accessible authoritative table, NOT ranked. '
        'Protocol: few-shot AD (NON-STANDARD). '
        'Journal harvest 2026-12-06. [Representation / PCA / Few-shot / arXiv 2026-12]'
    ),
    'https://arxiv.org/abs/2612.03160',
    None,
)

PRESS_AD_TOTAL = (
    'MVTec AD, VisA (few-shot; NON-STANDARD)',
    '表徵 (Representation-based) / PCA殘差 (PCA Residuals-based) / 少樣本 (Few-shot-based)',
    'PRESS-AD (PCA Residuals for Encoder Supervision and Scoring in Few-Shot Industrial Anomaly Detection)',
    'Bang An, Yuhang Liu, Bingyang ... (see arXiv 2612.03160)',
    'arXiv 2612.03160 (2026-12)',
    '2026-12',
    '⏳ Pending',
    None, None, None, None, None,
    (
        '⏳ Pending — arXiv 2612.03160. No GitHub found; arXiv HTML blocked. '
        'Method: PCA residuals for encoder supervision and scoring; few-shot setting. '
        'Evaluates on MVTec AD and VisA. '
        'Web snippet I/P-AUROC: MVTec AD 99.18/99.33; VisA 98.53/99.75 — '
        'not from accessible authoritative table, NOT ranked. '
        'Protocol: few-shot AD. '
        'Journal harvest 2026-12-06. [Representation / PCA / Few-shot / arXiv 2026-12]'
    ),
    'https://arxiv.org/abs/2612.03160',
    None,
)

# ===========================================================================
# 4.  OWA-LAD (arXiv 2612.04956) — already in MVTec LOCO sheet; add to 總覽
#     "OWA-LAD: Open-World Agentic Component Modeling for Training-Free
#      Logical Anomaly Detection"
#     Datasets: MVTec LOCO AD (also competitive on MVTec AD / VisA structural)
#     Venue: arXiv preprint
#     GitHub: not found
#     Status: ⏳ Pending
# ===========================================================================

OWA_LAD_TOTAL = (
    'MVTec LOCO AD (training-free logical AD; also MVTec AD / VisA structural)',
    'VLM/MLLM-based (Training-Free) / 邏輯異常 (Logical Anomaly-based) '
    '/ 開放世界 (Open-World) / 元件建模 (Component Modeling)',
    'OWA-LAD (Open-World Agentic Component Modeling for Training-Free Logical Anomaly Detection)',
    '(See arXiv 2612.04956 for full author list)',
    'arXiv 2612.04956 (2026-12)',
    '2026-12',
    '⏳ Pending',
    None, None, None, None, None,
    (
        '⏳ Pending — arXiv 2612.04956 (submitted 2026-12). No GitHub found; arXiv HTML blocked. '
        'Method: Training-free open-world agentic framework for logical anomaly detection; '
        'models component structure without training data. '
        'Outperforms state-of-the-art training-free methods on MVTec LOCO AD; '
        'competitive on MVTec AD and VisA structural anomalies. '
        'Protocol: training-free logical AD (NON-STANDARD for MVTec AD/VisA rows). '
        'Journal harvest 2026-12-06. [VLM / Training-Free / Logical Anomaly / Open-World / arXiv 2026-12]'
    ),
    'https://arxiv.org/abs/2612.04956',
    None,
)

# ===========================================================================
# 5.  SelectIAD (arXiv 2612.03071)
#     "SelectIAD: An Expert-Inspired Agent for Task-Adaptive Model Selection
#      in Industrial Anomaly Detection"
#     Datasets: MVTec AD (3 categories), MVTec LOCO AD (5 categories), VisA (4)
#     Venue: arXiv preprint
#     GitHub: not found
#     Status: ⏳ Pending
# ===========================================================================

SELECT_IAD_MVTEC = (
    'MVTec AD (3-category subset; task-adaptive agent; NON-STANDARD)',
    '智能代理 (Agentic) / 任務適應 (Task-Adaptive) / 模型選擇 (Model Selection-based)',
    'SelectIAD (An Expert-Inspired Agent for Task-Adaptive Model Selection in Industrial Anomaly Detection)',
    '(See arXiv 2612.03071 for full author list)',
    'arXiv 2612.03071 (2026-12)',
    '2026-12',
    '⏳ Pending',
    None, None, None, None, None,
    (
        '⏳ Pending — arXiv 2612.03071. No GitHub found; arXiv HTML blocked. '
        'Method: Expert-inspired agent that selects the best AD model per task. '
        'Evaluated on 12 category-level tasks: 3 from MVTec AD, 5 from MVTec LOCO AD, '
        '4 from VisA. Protocol: task-adaptive model selection — NON-STANDARD. '
        'NOT comparable to standard per-category or multi-class AD results. '
        'Journal harvest 2026-12-06. [Agentic / Task-Adaptive / Model Selection / arXiv 2026-12]'
    ),
    'https://arxiv.org/abs/2612.03071',
    None,
)

SELECT_IAD_LOCO = (
    'MVTec LOCO AD (5-category subset; task-adaptive agent; NON-STANDARD)',
    '智能代理 (Agentic) / 任務適應 (Task-Adaptive) / 模型選擇 (Model Selection-based)',
    'SelectIAD (An Expert-Inspired Agent for Task-Adaptive Model Selection in Industrial Anomaly Detection)',
    '(See arXiv 2612.03071 for full author list)',
    'arXiv 2612.03071 (2026-12)',
    '2026-12',
    '⏳ Pending',
    None, None, None, None, None,
    (
        '⏳ Pending — arXiv 2612.03071. No GitHub found; arXiv HTML blocked. '
        'Task-adaptive agent; MVTec LOCO AD portion of 12-task evaluation. '
        'Protocol: task-adaptive model selection — NON-STANDARD. NOT ranked. '
        'Journal harvest 2026-12-06. [Agentic / Task-Adaptive / Model Selection / arXiv 2026-12]'
    ),
    'https://arxiv.org/abs/2612.03071',
    None,
)

SELECT_IAD_VISA = (
    'VisA (4-category subset; task-adaptive agent; NON-STANDARD)',
    '智能代理 (Agentic) / 任務適應 (Task-Adaptive) / 模型選擇 (Model Selection-based)',
    'SelectIAD (An Expert-Inspired Agent for Task-Adaptive Model Selection in Industrial Anomaly Detection)',
    '(See arXiv 2612.03071 for full author list)',
    'arXiv 2612.03071 (2026-12)',
    '2026-12',
    '⏳ Pending',
    None, None, None, None, None,
    (
        '⏳ Pending — arXiv 2612.03071. No GitHub found; arXiv HTML blocked. '
        'Task-adaptive agent; VisA portion of 12-task evaluation. '
        'Protocol: task-adaptive model selection — NON-STANDARD. NOT ranked. '
        'Journal harvest 2026-12-06. [Agentic / Task-Adaptive / Model Selection / arXiv 2026-12]'
    ),
    'https://arxiv.org/abs/2612.03071',
    None,
)

SELECT_IAD_TOTAL = (
    'MVTec AD (3cat) + MVTec LOCO AD (5cat) + VisA (4cat) (task-adaptive agent; NON-STANDARD)',
    '智能代理 (Agentic) / 任務適應 (Task-Adaptive) / 模型選擇 (Model Selection-based)',
    'SelectIAD (An Expert-Inspired Agent for Task-Adaptive Model Selection in Industrial Anomaly Detection)',
    '(See arXiv 2612.03071 for full author list)',
    'arXiv 2612.03071 (2026-12)',
    '2026-12',
    '⏳ Pending',
    None, None, None, None, None,
    (
        '⏳ Pending — arXiv 2612.03071. No GitHub found; arXiv HTML blocked. '
        'Method: Expert-inspired agent that dynamically selects the best existing AD model '
        'for each task (category). End-to-end evaluation covers 12 category-level tasks: '
        '3 from MVTec AD, 5 from MVTec LOCO AD, 4 from VisA. '
        'Protocol: task-adaptive model selection — NON-STANDARD; not directly comparable '
        'to any single-method result. NOT ranked. '
        'Journal harvest 2026-12-06. [Agentic / Task-Adaptive / Model Selection / arXiv 2026-12]'
    ),
    'https://arxiv.org/abs/2612.03071',
    None,
)

# ===========================================================================
# 6.  LocalSubspaceAD (arXiv 2611.32424) — auto-fetched to MVTec AD; add to 總覽
#     "One Subspace Is Not Enough: LocalSubspaceAD for Training-Free
#      Anomaly Detection"
#     Datasets: MVTec AD (at minimum; details unknown)
#     Venue: arXiv preprint (late-Nov 2026)
#     Status: ⏳ Pending
# ===========================================================================

LOCAL_SUBSPACE_TOTAL = (
    'MVTec AD (details TBC)',
    '表徵 (Representation-based) / 子空間 (Subspace-based) / 訓練免費 (Training-Free)',
    'LocalSubspaceAD (One Subspace Is Not Enough: LocalSubspaceAD for Training-Free Anomaly Detection)',
    '(See arXiv 2611.32424 for full author list)',
    'arXiv 2611.32424 (2026-11)',
    '2026-11',
    '⏳ Pending',
    None, None, None, None, None,
    (
        '⏳ Pending — arXiv 2611.32424 (late-Nov 2026). '
        'Auto-fetched to MVTec AD sheet by pipeline; added to 總覽 All Papers in journal harvest 2026-12-06. '
        'No GitHub found; arXiv HTML blocked. '
        'Method: local subspace decomposition for training-free AD. '
        'Datasets evaluated: MVTec AD (at minimum). '
        'Journal harvest 2026-12-06. [Representation / Subspace / Training-Free / arXiv 2026-11]'
    ),
    'https://arxiv.org/abs/2611.32424',
    None,
)

# ===========================================================================
# 7.  Capacity-equilibrium (arXiv 2611.39483) — auto-fetched to MVTec AD; add to 總覽
#     "Capacity-equilibrium reconstruction for multi-class anomaly detection"
#     Datasets: MVTec AD (at minimum)
#     Venue: arXiv preprint (late-Nov 2026)
#     Status: ⏳ Pending
# ===========================================================================

CAPACITY_EQ_TOTAL = (
    'MVTec AD (details TBC)',
    '基於重構 (Reconstruction-based) / 容量均衡 (Capacity-Equilibrium) / 多類別 (Multi-class-based)',
    'Capacity-equilibrium reconstruction for multi-class anomaly detection',
    '(See arXiv 2611.39483 for full author list)',
    'arXiv 2611.39483 (2026-11)',
    '2026-11',
    '⏳ Pending',
    None, None, None, None, None,
    (
        '⏳ Pending — arXiv 2611.39483 (late-Nov 2026). '
        'Auto-fetched to MVTec AD sheet by pipeline; added to 總覽 All Papers in journal harvest 2026-12-06. '
        'No GitHub found; arXiv HTML blocked. '
        'Method: capacity-equilibrium reconstruction for multi-class AD. '
        'Journal harvest 2026-12-06. [Reconstruction / Capacity-Equilibrium / Multi-class / arXiv 2026-11]'
    ),
    'https://arxiv.org/abs/2611.39483',
    None,
)

# ===========================================================================
# 8.  Unlocking Dense Vision (arXiv 2611.35541) — auto-fetched to MVTec AD; add to 總覽
#     "Unlocking Dense Vision Foundation Models for Training-Free
#      [Anomaly Detection / Universal Industrial Inspection]"
#     Datasets: MVTec AD, VisA (and possibly others)
#     Venue: arXiv preprint (late-Nov 2026)
#     Status: ⏳ Pending
# ===========================================================================

UNLOCK_DENSE_TOTAL = (
    'MVTec AD, VisA (details TBC)',
    '基礎模型 (Foundation Model-based) / 密集視覺 (Dense Vision) / 訓練免費 (Training-Free)',
    'Unlocking Dense Vision Foundation Models for Training-Free Industrial Anomaly Detection',
    '(See arXiv 2611.35541 for full author list)',
    'arXiv 2611.35541 (2026-11)',
    '2026-11',
    '⏳ Pending',
    None, None, None, None, None,
    (
        '⏳ Pending — arXiv 2611.35541 (late-Nov 2026). '
        'Auto-fetched to MVTec AD sheet by pipeline; added to 總覽 All Papers in journal harvest 2026-12-06. '
        'No GitHub found; arXiv HTML blocked. '
        'Method: unlocking dense vision foundation models (DINOv2 or similar) for '
        'training-free anomaly detection. Evaluates on MVTec AD and VisA (at minimum). '
        'Journal harvest 2026-12-06. [Foundation Model / Dense Vision / Training-Free / arXiv 2026-11]'
    ),
    'https://arxiv.org/abs/2611.35541',
    None,
)

# ===========================================================================
# 9.  Data-Usage Protocols review (arXiv 2612.03819) — auto-fetched; add to 總覽
#     "Data-Usage Protocols in Industrial Anomaly Detection: A Critical
#      Review of Comparison Boundaries and Deployment Requirements"
#     Type: survey / review
#     Venue: arXiv preprint (2026-12)
#     Status: ⏳ Pending (review article — no metrics; added for completeness)
# ===========================================================================

DATA_USAGE_REVIEW_TOTAL = (
    'MVTec AD, VisA (review; analyzes 236 papers)',
    '回顧/分析 (Survey / Review / Critical Analysis)',
    'Data-Usage Protocols in Industrial Anomaly Detection: A Critical Review of Comparison Boundaries and Deployment Requirements',
    '(See arXiv 2612.03819 for full author list)',
    'arXiv 2612.03819 (2026-12)',
    '2026-12',
    '⏳ Pending',
    None, None, None, None, None,
    (
        '⏳ Pending — arXiv 2612.03819 (2026-12). '
        'Survey / critical review article; not a primary research method. '
        'Analyzes 236 papers (158 on MVTec AD and VisA); reviews comparison boundaries '
        'and deployment-readiness of evaluation protocols in IVAD. '
        'No primary metrics (review article). Added for survey completeness. '
        'Journal harvest 2026-12-06. [Survey / Review / Protocol Analysis / arXiv 2026-12]'
    ),
    'https://arxiv.org/abs/2612.03819',
    None,
)


# ---------------------------------------------------------------------------
# Update helpers
# ---------------------------------------------------------------------------

def find_row_by_link(ws, link, dataset_col0=None):
    """Find row index (1-based) by arXiv/DOI link in col 14 (index 13).
    If dataset_col0 given, also match col 1 (index 0) to distinguish
    per-dataset entries of the same paper.
    """
    link_lower = link.lower()
    for i, row in enumerate(ws.iter_rows(values_only=True), start=1):
        if len(row) > 13 and row[13] and str(row[13]).lower() == link_lower:
            if dataset_col0 is None:
                return i
            if str(row[0]).lower() == dataset_col0.lower():
                return i
    return None


def sheet_has_link(ws, link):
    return find_row_by_link(ws, link) is not None


def safe_append(ws, row_tuple):
    """Append row if link+dataset combo not already present."""
    link    = row_tuple[13] or ''
    dataset = str(row_tuple[0])
    method  = str(row_tuple[2])
    if link:
        for row in ws.iter_rows(values_only=True):
            if (len(row) > 13 and row[13]
                    and str(row[13]).lower() == link.lower()
                    and str(row[0]).lower() == dataset.lower()):
                print(f'  SKIP (dupe): {method[:55]} → {ws.title}')
                return False
    ws.append(row_tuple)
    print(f'  ADD: {method[:55]} → {ws.title}')
    return True


def update_mvtec_afr_status(ws, arxiv_link):
    """Upgrade the auto-fetched AFR row in MVTec AD sheet to verified."""
    link_lower = arxiv_link.lower()
    for row_obj in ws.iter_rows():
        if (len(row_obj) > 13
                and row_obj[13].value
                and str(row_obj[13].value).lower() == link_lower):
            # col index 7=I-AUROC, 8=P-AUROC, 9=P-AP, 10=P-PRO, 12=note, 6=status
            row_obj[6].value  = '✅ Standard verified'
            row_obj[7].value  = 99.70
            row_obj[8].value  = 98.67
            row_obj[9].value  = None   # P-AP — not standard metric here
            row_obj[10].value = 96.12  # AUPRO
            row_obj[12].value = (
                '✅ Repo-README verified (Vshayan/Antithetic-Flow-Matching, official results table, '
                'loose masks, multi-class single model, DINOv2 ViT-B/14 frozen + DiT-B 130.7M, '
                '448×448, 36 ms/image on H100 NVL). '
                'Multi-class setting: one model per dataset, all categories without per-category labels. '
                'Full table: I-AUROC 99.70 / P-AUROC 98.67 / I-AP 99.78 / I-F1 99.40 / '
                'P-AP 73.40 (loose) / AUPRO 96.12 / mAD 91.25. '
                'Journal harvest 2026-12-06. [Flow Matching / Diffusion / DINOv2 / Multi-class / arXiv 2026-12]'
            )
            row_obj[14].value = 'https://github.com/Vshayan/Antithetic-Flow-Matching'
            print(f'  UPDATE: AFR status → ✅ Standard verified in {ws.title}')
            return True
    print(f'  WARNING: AFR row not found in {ws.title}')
    return False


def main():
    wb = openpyxl.load_workbook(str(AD_XLSX))

    ws_all  = None
    ws_mvtec = wb['MVTec AD']
    ws_visa  = wb['VisA']
    ws_btad  = wb['BTAD']
    ws_loco  = wb['MVTec LOCO']

    for name in wb.sheetnames:
        if 'All' in name or '總' in name:
            ws_all = wb[name]
            break
    if ws_all is None:
        ws_all = wb.active

    added = 0
    updated = 0

    # -----------------------------------------------------------------------
    # 1. AFR — upgrade existing MVTec AD entry, add to VisA, BTAD, 總覽
    # -----------------------------------------------------------------------
    print('=== AFR (arXiv 2612.01546) — verified metrics, upgrade + multi-sheet add ===')
    if update_mvtec_afr_status(ws_mvtec, 'https://arxiv.org/abs/2612.01546'):
        updated += 1
    added += safe_append(ws_visa,  AFR_VISA)
    added += safe_append(ws_btad,  AFR_BTAD)
    added += safe_append(ws_all,   AFR_TOTAL)

    # -----------------------------------------------------------------------
    # 2. SF-DST — add to VisA sheet and 總覽 (MVTec AD already auto-fetched)
    # -----------------------------------------------------------------------
    print('=== SF-DST (arXiv 2612.01552) — NeurIPS 2026, ⏳ Pending ===')
    added += safe_append(ws_visa, SF_DST_VISA)
    added += safe_append(ws_all,  SF_DST_TOTAL)

    # -----------------------------------------------------------------------
    # 3. PRESS-AD — add to VisA sheet and 總覽 (MVTec AD already auto-fetched)
    # -----------------------------------------------------------------------
    print('=== PRESS-AD (arXiv 2612.03160) — few-shot, ⏳ Pending ===')
    added += safe_append(ws_visa, PRESS_AD_VISA)
    added += safe_append(ws_all,  PRESS_AD_TOTAL)

    # -----------------------------------------------------------------------
    # 4. OWA-LAD — add to 總覽 (MVTec LOCO already auto-fetched)
    # -----------------------------------------------------------------------
    print('=== OWA-LAD (arXiv 2612.04956) — logical AD, ⏳ Pending ===')
    added += safe_append(ws_all, OWA_LAD_TOTAL)

    # -----------------------------------------------------------------------
    # 5. SelectIAD — add to MVTec AD, MVTec LOCO, VisA, 總覽
    # -----------------------------------------------------------------------
    print('=== SelectIAD (arXiv 2612.03071) — task-adaptive agent, ⏳ Pending ===')
    added += safe_append(ws_mvtec, SELECT_IAD_MVTEC)
    added += safe_append(ws_loco,  SELECT_IAD_LOCO)
    added += safe_append(ws_visa,  SELECT_IAD_VISA)
    added += safe_append(ws_all,   SELECT_IAD_TOTAL)

    # -----------------------------------------------------------------------
    # 6. LocalSubspaceAD — add to 總覽 (MVTec AD already auto-fetched)
    # -----------------------------------------------------------------------
    print('=== LocalSubspaceAD (arXiv 2611.32424) — ⏳ Pending ===')
    added += safe_append(ws_all, LOCAL_SUBSPACE_TOTAL)

    # -----------------------------------------------------------------------
    # 7. Capacity-equilibrium — add to 總覽 (MVTec AD already auto-fetched)
    # -----------------------------------------------------------------------
    print('=== Capacity-equilibrium (arXiv 2611.39483) — ⏳ Pending ===')
    added += safe_append(ws_all, CAPACITY_EQ_TOTAL)

    # -----------------------------------------------------------------------
    # 8. Unlocking Dense Vision — add to VisA sheet and 總覽
    #    (MVTec AD already auto-fetched; also evaluates on VisA)
    # -----------------------------------------------------------------------
    print('=== Unlocking Dense Vision (arXiv 2611.35541) — ⏳ Pending ===')
    added += safe_append(ws_visa, UNLOCK_DENSE_TOTAL)
    added += safe_append(ws_all,  UNLOCK_DENSE_TOTAL)

    # -----------------------------------------------------------------------
    # 9. Data-Usage Protocols review — add to 總覽 (MVTec AD already auto-fetched)
    # -----------------------------------------------------------------------
    print('=== Data-Usage Protocols review (arXiv 2612.03819) — survey ===')
    added += safe_append(ws_all, DATA_USAGE_REVIEW_TOTAL)

    wb.save(str(AD_XLSX))
    print(f'\n✅ Saved: {AD_XLSX}')
    print(f'New entries added: {added} sheet rows')
    print(f'Rows upgraded: {updated} (AFR MVTec AD → ✅ Standard verified)')
    print()
    print('=== SUMMARY — Journal Harvest 2026-12-06 ===')
    print()
    print('=== VERIFIED ===')
    print()
    print('  AFR (arXiv 2612.01546) *** VERIFIED METRICS ***')
    print('    Protocol: standard multi-class unsupervised AD (one model/dataset, no category labels)')
    print('    Backbone: DINOv2 ViT-B/14 (frozen) + DiT-B; 448×448; 36 ms/image H100 NVL')
    print('    Source: GitHub README Vshayan/Antithetic-Flow-Matching, official results table (loose masks)')
    print('    MVTec AD: I-AUROC 99.70 / P-AUROC 98.67 / AUPRO 96.12')
    print('    VisA:     I-AUROC 99.12 / P-AUROC 99.15 / AUPRO 95.82')
    print('    BTAD:     I-AUROC 97.36 / P-AUROC 98.41 / AUPRO 82.07')
    print('    → MVTec AD sheet: status upgraded ✅ Standard verified')
    print('    → VisA sheet:     ✅ Standard verified (new entry)')
    print('    → BTAD sheet:     ✅ Standard verified (new entry)')
    print('    → 總覽 All Papers: combined row (blank metrics per multi-dataset rule)')
    print()
    print('=== NEW PENDING ===')
    print()
    print('  SF-DST (arXiv 2612.01552, NeurIPS 2026):')
    print('    → VisA sheet:        ⏳ Pending (MVTec AD auto-fetched)')
    print('    → 總覽 All Papers:    ⏳ Pending')
    print()
    print('  PRESS-AD (arXiv 2612.03160):')
    print('    → VisA sheet:        ⏳ Pending (MVTec AD auto-fetched)')
    print('    → 總覽 All Papers:    ⏳ Pending')
    print()
    print('  OWA-LAD (arXiv 2612.04956):')
    print('    → 總覽 All Papers:    ⏳ Pending (MVTec LOCO auto-fetched)')
    print()
    print('  SelectIAD (arXiv 2612.03071):')
    print('    → MVTec AD sheet:    ⏳ Pending (new)')
    print('    → MVTec LOCO sheet:  ⏳ Pending (new)')
    print('    → VisA sheet:        ⏳ Pending (new)')
    print('    → 總覽 All Papers:    ⏳ Pending (new)')
    print()
    print('  LocalSubspaceAD (arXiv 2611.32424):')
    print('    → 總覽 All Papers:    ⏳ Pending (MVTec AD auto-fetched)')
    print()
    print('  Capacity-equilibrium (arXiv 2611.39483):')
    print('    → 總覽 All Papers:    ⏳ Pending (MVTec AD auto-fetched)')
    print()
    print('  Unlocking Dense Vision (arXiv 2611.35541):')
    print('    → VisA sheet:        ⏳ Pending (MVTec AD auto-fetched)')
    print('    → 總覽 All Papers:    ⏳ Pending')
    print()
    print('  Data-Usage Protocols review (arXiv 2612.03819):')
    print('    → 總覽 All Papers:    ⏳ Pending (MVTec AD auto-fetched)')
    print()
    print('=== PENDING BACKLOG (retried, no new sources found) ===')
    print('  DART (2611.08271):        ⏳ Pending — NeurIPS 2026; code not released yet')
    print('  VarAD (2412.17263):       ⏳ Pending — IEEE TII confirmed from GitHub README;')
    print('                                          no metrics table in README')
    print('  HiAD (2508.12931):        ⏳ Pending — IEEE TIP 2026 confirmed; no metrics table')
    print('  ADClaw (2611.34591):      ⏳ Pending — no GitHub; arXiv HTML blocked')
    print('  EVAD (2611.29551):        ⏳ Pending — no GitHub; arXiv HTML blocked')
    print('  FATE (2611.08140):        ⏳ Pending — no GitHub; arXiv HTML blocked')
    print('  TIRAD (2611.12023):       ⏳ Pending — no GitHub; arXiv HTML blocked')
    print('  PRISM (2611.08136):       ⏳ Pending — no GitHub; arXiv HTML blocked')
    print('  FoundAD (2510.01934):     ⏳ Pending — no GitHub; arXiv HTML blocked')
    print('  Robust-FSAD (2510.13643): ⏳ Pending — GitHub 404; arXiv HTML blocked')
    print('  FBR (2611.24541):         ⏳ Pending — no GitHub; arXiv HTML blocked')
    print('  SwinAD (2607.14534):      ⏳ Pending — no GitHub table accessible')
    print()
    print('=== OD PAPERS ===')
    print('  No new confirmed journal OD papers found in target journals this week.')


if __name__ == '__main__':
    main()
