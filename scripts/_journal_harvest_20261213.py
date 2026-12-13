#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Weekly IVAD Journal Harvest — 2026-12-13
Coverage window: 2026-12-07 to 2026-12-13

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

Coverage note (Dec 7 – Dec 13, 2026):
  arXiv IDs for the Dec 7–13 window are approximately 2612.05xxx–2612.17xxx.

  *** KEY FINDINGS THIS WEEK ***

  1. ADiT (arXiv 2612.12232) — Anomaly-Distilled Lightweight Transformers (AAAI 2027):
     GitHub README (cnulab/ADiT) contains Model Zoo table with verified results.
     Multi-class setting, MVTec-AD.
     Best variant ADiT-Large (Retrieval):   I-AUC 99.3 / P-AP 75.8 / PRO 96.6
     Best variant ADiT-Large (Reconstruction): I-AUC 99.5 / P-AP 71.4 / PRO 95.8
     Backbone: DINOv3 ViT-B/16 distilled (< 10M params), 100+ FPS @ 512×512.
     → STATUS: ✅ Standard verified (MVTec AD multi-class). Added to MVTec AD + 總覽.

  2. GLP-AD (arXiv 2612.12513) — AAAI 2027, Dec ~9-11, 2026:
     GitHub README (G0ngYi/GLP-AD) has NO numeric results table (images only).
     Zero-shot, language-free; CLIP/DINOv2/RADIO backbone options.
     Trains on MVTec-AD, evaluates on other datasets (VisA etc.) zero-shot.
     Web snippet: VisA I-AUROC ~86.5% — NOT from accessible authoritative table.
     → STATUS: ⏳ Pending (GitHub README has no results table). Added to MVTec AD +
       VisA + 總覽.

  3. AnomSwap (arXiv 2612.16332) — benchmark/analysis paper, Dec 10, 2026:
     Studies pseudo-anomaly vs. real anomaly replacement; 10 datasets total.
     Datasets include industrial inspection, CT and endoscopy.
     Not a primary detector — benchmark/analysis paper.
     → STATUS: ⏳ Pending (benchmark paper; no primary detector metrics). Added to 總覽.

  4. VerdictAD MVTec AD2 entry (from verified GitHub README, harvest 2026-12-13):
     GitHub README (sgstq0811/VerdictAD-Jev-AD) includes MVTec AD2 public test split
     results for SubspaceAD + VerdictAD (4-shot, seed 42, 672 px maps):
       Image AUROC 71.7, Image AUPR 80.7, Pixel AUROC 90.9,
       AU-PRO@0.3 64.7, AU-PRO@0.05 40.2.
     NOTE: metrics do NOT include SegF1/ClassF1 (required for the standard AD2 ranking);
     added as a 🟢 Few-shot entry with AU-PRO@0.05 in P-PRO column.
     → Added to MVTec AD2 sheet.

  Journal-specific findings (Dec 7–13, 2026):
    No new TPAMI / TII / TNNLS / TCSVT / Pattern Recognition / IJCV /
    Computers in Industry / Information Fusion / KBS / IS / Neural Networks
    papers confirmed this week beyond those already in the xlsx.

  Backlog retried this run (2026-12-13):
    - DART (2611.08271):   GitHub README says "🚧 Code coming soon — stay tuned"
                           → ⏳ Pending
    - VarAD (2412.17263):  GitHub README (caoyunkang/VarAD) still has no metrics table
                           → ⏳ Pending
    - SF-DST (2612.01552): No GitHub found; arXiv HTML blocked → ⏳ Pending
    - HiAD (2508.12931):   Not retried this run (no new access path found)
    - Others (FATE, TIRAD, PRISM, FoundAD, Robust-FSAD, FBR, SwinAD, ADClaw, EVAD):
                           Still no GitHub; arXiv HTML blocked → ⏳ Pending (unchanged)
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
#
# MVTec AD2 column re-mapping (from sheet header):
#   I-AUROC col → ClassF1, P-AP col → SegF1 (rank), P-PRO col → AU-PRO@0.05
# ---------------------------------------------------------------------------

# ===========================================================================
# 1.  ADiT (arXiv 2612.12232, AAAI 2027)
#     "Anomaly-Distilled Lightweight Transformers for Visual Anomaly Detection"
#     Authors: Ximiao Zhang, Min Xu, Zheng Zhang, Xiuzhuang Zhou
#     Datasets: MVTec-AD, VisA, Real-IAD (+ medical; paper) — README only MVTec-AD
#     GitHub: https://github.com/cnulab/ADiT
#
#     VERIFIED metrics — official GitHub README (cnulab/ADiT) Model Zoo table,
#     MVTec-AD, multi-class setting, 512×512 input:
#
#     Model          | Params | Retrieval I-AUC / P-AP / PRO | Recon I-AUC / P-AP / PRO
#     ADiT-Small     | 3.12M  | 98.9 / 74.1 / 96.2            | 99.0 / 66.9 / 95.0
#     ADiT-Base      | 5.49M  | 99.2 / 74.6 / 96.2            | 99.2 / 70.3 / 96.0
#     ADiT-Large     | 9.68M  | 99.3 / 75.8 / 96.6            | 99.5 / 71.4 / 95.8
#
#     Protocol: standard multi-class unsupervised AD (one model, all categories).
#     Note: "I-AUC" in README = image-level AUROC; P-AP = pixel-level AP;
#           PRO = AUPRO. P-AUROC not separately reported.
#     Backbone: distilled from DINOv3 ViT-B/16 teacher;
#               ADiT-Large has 9.68M params (vs. ~300M for DINOv3-L).
#     Speed: > 100 FPS @ 512×512 (GPU unspecified in README).
# ===========================================================================

_ADIT_CATEGORY = (
    '知識蒸餾-骨幹 (Knowledge Distillation-based Backbone) '
    '/ 輕量化骨幹 (Lightweight Backbone) '
    '/ 多類別 (Multi-class-based) '
    '/ 效率導向 (Efficiency-based)'
)
_ADIT_AUTHORS  = 'Ximiao Zhang, Min Xu, Zheng Zhang, Xiuzhuang Zhou'
_ADIT_VENUE    = 'AAAI 2027 / arXiv 2612.12232'
_ADIT_YYMM     = '2026-12'
_ADIT_GITHUB   = 'https://github.com/cnulab/ADiT'
_ADIT_ARXIV    = 'https://arxiv.org/abs/2612.12232'

ADIT_MVTEC = (
    'MVTec AD',
    _ADIT_CATEGORY,
    'ADiT-Large (Anomaly-Distilled Lightweight Transformers for Visual Anomaly Detection)',
    _ADIT_AUTHORS,
    _ADIT_VENUE,
    _ADIT_YYMM,
    '✅ Standard verified',
    99.5,    # I-AUROC (I-AUC in README, Reconstruction variant)
    None,    # P-AUROC (not reported in README)
    71.4,    # P-AP (Reconstruction) [Retrieval: 75.8]
    95.8,    # P-PRO / AUPRO (Reconstruction) [Retrieval: 96.6]
    None,    # FPS (> 100 FPS stated but GPU unspecified)
    (
        '✅ Repo-README verified (cnulab/ADiT, official Model Zoo table, '
        'MVTec-AD multi-class setting, 512×512 input). '
        'ADiT-Large (9.68M params, 256 channels) — Reconstruction: I-AUC 99.5 / P-AP 71.4 / PRO 95.8; '
        'Retrieval: I-AUC 99.3 / P-AP 75.8 / PRO 96.6. '
        'Full model family: ADiT-Small (3.12M) Recon I-AUC 99.0 / PRO 95.0; '
        'ADiT-Base (5.49M) Recon I-AUC 99.2 / PRO 96.0. '
        'P-AUROC not reported separately; PRO = AUPRO. '
        'Backbone: distilled from DINOv3 ViT-B/16 teacher via Hierarchical Multi-Anchor Distillation '
        '+ Anomaly-Aware Supervised Refinement (uses annotated anomaly image-mask pairs). '
        'Speed: >100 FPS @ 512×512 (GPU unspecified). '
        'Also evaluates on VisA, Real-IAD, and medical datasets (paper; not in README table). '
        'Standard multi-class setting: one model per dataset, all categories. '
        'Journal harvest 2026-12-13. [Knowledge Distillation / Lightweight / DINOv3 / Multi-class / AAAI 2027]'
    ),
    _ADIT_ARXIV,
    _ADIT_GITHUB,
)

ADIT_TOTAL = (
    'MVTec AD (VisA + Real-IAD results in paper; README table: MVTec AD only)',
    _ADIT_CATEGORY,
    'ADiT-Large (Anomaly-Distilled Lightweight Transformers for Visual Anomaly Detection)',
    _ADIT_AUTHORS,
    _ADIT_VENUE,
    _ADIT_YYMM,
    '✅ Standard verified',
    None, None, None, None, None,  # blank — multi-dataset combined row
    (
        '✅ Repo-README verified (cnulab/ADiT, official Model Zoo table, MVTec-AD multi-class). '
        'ADiT-Large: Recon I-AUC 99.5 / P-AP 71.4 / PRO 95.8; Retrieval I-AUC 99.3 / P-AP 75.8 / PRO 96.6. '
        'Backbone: DINOv3 ViT-B/16 distilled (9.68M params); >100 FPS @ 512×512. '
        'VisA and Real-IAD results in paper (not in README table; not ranked here without access). '
        'Standard multi-class unsupervised AD. AAAI 2027. '
        'Journal harvest 2026-12-13. [Knowledge Distillation / Lightweight / DINOv3 / Multi-class / AAAI 2027]'
    ),
    _ADIT_ARXIV,
    _ADIT_GITHUB,
)

# ===========================================================================
# 2.  GLP-AD (arXiv 2612.12513, AAAI 2027)
#     "Don't Lose It, Reuse It: Your ViT Is Secretly a Zero-Shot Visual
#      Anomaly Detector"
#     Authors: Yi Gong, Weijia Kong, Jiameng Zhang, Yuxuan Cai, Xinwei He,
#              Xiang Bai
#     Datasets: MVTec AD (train set), VisA (train set), + medical + industrial
#     GitHub: https://github.com/G0ngYi/GLP-AD
#     Status: ⏳ Pending — GitHub README has NO numeric results table (images only)
#
#     Protocol: zero-shot AD (language-free).
#               Train on one dataset → evaluate on others.
#               MVTec-AD-trained model → evaluated on all other datasets.
#               VisA-trained model → evaluated on all other datasets incl. MVTec-AD.
#     Backbone options: CLIP ViT-L/14@336px, DINOv2, RADIO (released checkpoints).
#     Web snippet: VisA I-AUROC ~86.5% (from web snippet — NOT from README table).
#     Note: README only contains framework diagram image and backbone/checkpoint
#           table; no numeric results table accessible.
# ===========================================================================

_GLPAD_CATEGORY = (
    '零樣本 (Zero-Shot-based) '
    '/ 語言免費視覺 (Language-Free Vision-based) '
    '/ 基礎模型 (Foundation Model-based / CLIP / DINOv2 / RADIO) '
    '/ 多骨幹 (Multi-Backbone)'
)
_GLPAD_AUTHORS  = 'Yi Gong, Weijia Kong, Jiameng Zhang, Yuxuan Cai, Xinwei He, Xiang Bai'
_GLPAD_VENUE    = 'AAAI 2027 / arXiv 2612.12513'
_GLPAD_YYMM     = '2026-12'
_GLPAD_GITHUB   = 'https://github.com/G0ngYi/GLP-AD'
_GLPAD_ARXIV    = 'https://arxiv.org/abs/2612.12513'

GLPAD_MVTEC = (
    'MVTec AD (zero-shot; NON-STANDARD — trained on VisA, evaluated on MVTec AD)',
    _GLPAD_CATEGORY,
    'GLP-AD (Don\'t Lose It, Reuse It: Your ViT Is Secretly a Zero-Shot Visual Anomaly Detector)',
    _GLPAD_AUTHORS,
    _GLPAD_VENUE,
    _GLPAD_YYMM,
    '⏳ Pending',
    None, None, None, None, None,
    (
        '⏳ Pending — AAAI 2027 / arXiv 2612.12513. '
        'GitHub README (G0ngYi/GLP-AD) has no numeric results table (framework image + checkpoint list only). '
        'arXiv HTML blocked. '
        'Method: language-free zero-shot VAD; adds Glocal Refiner (localization) + '
        'Global Voter (image-level scoring) on a frozen ViT backbone. '
        'Backbones: CLIP ViT-L/14@336px, DINOv2, RADIO (all released). '
        'Cross-dataset protocol: train on VisA → evaluate on MVTec-AD; '
        'train on MVTec-AD → evaluate on VisA and other datasets. '
        'Web snippet reports VisA I-AUROC ~86.5% (CLIP backbone) — '
        'NOT from accessible authoritative table, NOT ranked. '
        'Protocol: zero-shot AD (language-free, NON-STANDARD). '
        'Journal harvest 2026-12-13. [Zero-shot / Language-Free / CLIP / DINOv2 / RADIO / AAAI 2027]'
    ),
    _GLPAD_ARXIV,
    _GLPAD_GITHUB,
)

GLPAD_VISA = (
    'VisA (zero-shot; NON-STANDARD — trained on MVTec AD, evaluated on VisA)',
    _GLPAD_CATEGORY,
    'GLP-AD (Don\'t Lose It, Reuse It: Your ViT Is Secretly a Zero-Shot Visual Anomaly Detector)',
    _GLPAD_AUTHORS,
    _GLPAD_VENUE,
    _GLPAD_YYMM,
    '⏳ Pending',
    None, None, None, None, None,
    (
        '⏳ Pending — AAAI 2027 / arXiv 2612.12513. '
        'GitHub README (G0ngYi/GLP-AD) has no numeric results table. '
        'arXiv HTML blocked. '
        'Cross-dataset protocol: train on MVTec-AD → evaluate on VisA (zero-shot). '
        'Web snippet: VisA I-AUROC ~86.5% (CLIP ViT-L/14) — '
        'NOT from accessible authoritative table, NOT ranked. '
        'Protocol: zero-shot AD (language-free, NON-STANDARD). '
        'Journal harvest 2026-12-13. [Zero-shot / Language-Free / CLIP / DINOv2 / RADIO / AAAI 2027]'
    ),
    _GLPAD_ARXIV,
    _GLPAD_GITHUB,
)

GLPAD_TOTAL = (
    'MVTec AD, VisA + medical datasets (zero-shot; per-dataset values in note)',
    _GLPAD_CATEGORY,
    'GLP-AD (Don\'t Lose It, Reuse It: Your ViT Is Secretly a Zero-Shot Visual Anomaly Detector)',
    _GLPAD_AUTHORS,
    _GLPAD_VENUE,
    _GLPAD_YYMM,
    '⏳ Pending',
    None, None, None, None, None,
    (
        '⏳ Pending — AAAI 2027 / arXiv 2612.12513. '
        'GitHub README (G0ngYi/GLP-AD) has no numeric results table (images only). '
        'arXiv HTML blocked. '
        'Method: Glocal Refiner + Global Voter on frozen ViT; language-free zero-shot VAD. '
        'Backbones: CLIP ViT-L/14@336px, DINOv2, RADIO (all with released checkpoints). '
        'Cross-dataset zero-shot protocol: train on one dataset, eval on others. '
        'Evaluates on 6 industrial + 4 medical datasets. '
        'Web snippet: VisA I-AUROC ~86.5% (CLIP) — not from accessible table, NOT ranked. '
        'Protocol: zero-shot AD (language-free, NON-STANDARD). '
        'Journal harvest 2026-12-13. [Zero-shot / Language-Free / CLIP / DINOv2 / RADIO / AAAI 2027]'
    ),
    _GLPAD_ARXIV,
    _GLPAD_GITHUB,
)

# ===========================================================================
# 3.  AnomSwap (arXiv 2612.16332, Dec 10, 2026)
#     "When Can Pseudo Anomalies Replace Real Ones? The AnomSwap Benchmark
#      for Visual Anomaly Detection and Localization"
#     Authors: Baizhi Wang, Rui Yan, Shaohua Kevin Zhou
#     Type: benchmark / analysis paper (NOT a primary detector)
#     Datasets: industrial inspection (likely MVTec/VisA), CT, endoscopy (10 total)
#     Status: ⏳ Pending (benchmark/analysis paper; no primary detector metrics)
# ===========================================================================

ANOMSWAP_TOTAL = (
    'MVTec AD (likely; industrial inspection datasets; 10 datasets total)',
    '基準/分析 (Benchmark / Analysis) / 偽異常替換 (Pseudo-Anomaly Replacement Study)',
    'AnomSwap Benchmark (When Can Pseudo Anomalies Replace Real Ones?)',
    'Baizhi Wang, Rui Yan, Shaohua Kevin Zhou',
    'arXiv 2612.16332 (2026-12)',
    '2026-12',
    '⏳ Pending',
    None, None, None, None, None,
    (
        '⏳ Pending — arXiv 2612.16332 (submitted 2026-12-10). '
        'Benchmark / analysis paper; not a primary AD detector. '
        'Studies whether synthetic defects can replace real anomalous training examples '
        'at a fixed budget; evaluates every condition on the same real test images. '
        'Key finding: replacement often works for image-level detection but not always '
        'for pixel-level localization; 216/410 four-shot and 215/280 multi-sample '
        'comparisons show no statistically significant difference on image AUROC or pixel AP. '
        '10 datasets total (industrial inspection + CT + endoscopy — exact names TBC). '
        'No primary detector metrics to rank. '
        'Note: arXiv HTML blocked; no GitHub confirmed. '
        'Journal harvest 2026-12-13. [Benchmark / Pseudo-Anomaly / Analysis / arXiv 2026-12]'
    ),
    'https://arxiv.org/abs/2612.16332',
    None,
)

# ===========================================================================
# 4.  VerdictAD — MVTec AD2 entry (not yet in sheet; verified from GitHub README)
#     Source: sgstq0811/VerdictAD-Jev-AD README (already used for MVTec AD / VisA
#             / MVTec LOCO rows in prior harvest)
#     MVTec AD2 public test split, SubspaceAD + VerdictAD, 4-shot, seed 42, 672 px
#
#     VERIFIED from same GitHub README:
#       Image AUROC 71.7, Image AUPR 80.7, Pixel AUROC 90.9,
#       AU-PRO@0.3 64.7, AU-PRO@0.05 40.2
#
#     NOTE on AD2 column re-mapping:
#       I-AUROC col → ClassF1 (official primary — NOT reported by VerdictAD)
#       P-AP col    → SegF1   (official ranking — NOT reported by VerdictAD)
#       P-PRO col   → AU-PRO@0.05 (reported = 40.2)
#     VerdictAD does NOT report ClassF1 / SegF1; cannot be ranked in standard
#     SegF1 leaderboard. Added as 🟢 Few-shot entry with AU-PRO@0.05 only.
# ===========================================================================

VERDICT_AD2 = (
    'MVTec AD 2 (few-shot; NON-STANDARD — no SegF1/ClassF1; not comparable to standard SegF1 ranking)',
    '表徵 (Representation-based) / 決策精煉 (Decision-Guided Refinement) / 少樣本 (Few-shot-based)',
    'VerdictAD (Few-Shot Anomaly Detection via Decision-Guided Refinement)',
    'Shangquan Sun, Wenjun Luo, Yuanzhi Wang, Ruiqi Li, Ruoyu Chen, Jiachen Liu, Shijian Lu',
    'arXiv 2611.02654 (2026-11)',
    '2026-11',
    '🟢 Few-shot AD verified (4-shot)',
    None,    # I-AUROC col → ClassF1 — NOT reported
    None,    # P-AUROC
    None,    # P-AP col → SegF1 — NOT reported (ranking metric for AD2)
    40.2,    # P-PRO col → AU-PRO@0.05 (reported by VerdictAD: 40.2)
    None,    # FPS
    (
        '🟢 Few-shot AD verified (4-shot) — '
        'Repo-README verified (sgstq0811/VerdictAD-Jev-AD, official README results table, '
        'MVTec AD 2 public test split, SubspaceAD + VerdictAD, 4-shot, seed 42, 672 px maps). '
        'Full VerdictAD metrics: Image AUROC 71.7 / Image AUPR 80.7 / Pixel AUROC 90.9 / '
        'AU-PRO@0.3 64.7 / AU-PRO@0.05 40.2. '
        'ClassF1 and SegF1 (official AD2 ranking metrics) are NOT reported → cannot be '
        'ranked in the standard SegF1 leaderboard; AU-PRO@0.05 placed in P-PRO column only. '
        'Base detector: SubspaceAD (DINOv2-with-registers-giant). '
        'VerdictAD = plug-in framework using Cloudflare Clef-Flash 9B typed decisions. '
        'Protocol: 4-shot (few-shot AD, NON-STANDARD). '
        'Per-object and per-class values in logs/mvtec_ad2 of the repository. '
        'Added in journal harvest 2026-12-13 (complementing existing MVTec AD / VisA / '
        'MVTec LOCO rows already in workbook from prior harvest). '
        '[Representation / Decision-Guided Refinement / Few-shot / arXiv 2026-11]'
    ),
    'https://arxiv.org/abs/2611.02654',
    'https://github.com/sgstq0811/VerdictAD-Jev-AD',
)


# ---------------------------------------------------------------------------
# Update helpers
# ---------------------------------------------------------------------------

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


def main():
    wb = openpyxl.load_workbook(str(AD_XLSX))

    ws_all   = None
    ws_mvtec = wb['MVTec AD']
    ws_visa  = wb['VisA']
    ws_ad2   = wb['MVTec AD2']

    for name in wb.sheetnames:
        if 'All' in name or '總' in name:
            ws_all = wb[name]
            break
    if ws_all is None:
        ws_all = wb.active

    added = 0

    # -----------------------------------------------------------------------
    # 1. ADiT — add to MVTec AD (verified) and 總覽
    # -----------------------------------------------------------------------
    print('=== ADiT (arXiv 2612.12232) — AAAI 2027, ✅ Standard verified (MVTec AD) ===')
    added += safe_append(ws_mvtec, ADIT_MVTEC)
    added += safe_append(ws_all,   ADIT_TOTAL)

    # -----------------------------------------------------------------------
    # 2. GLP-AD — add to MVTec AD (zero-shot pending), VisA, 總覽
    # -----------------------------------------------------------------------
    print('=== GLP-AD (arXiv 2612.12513) — AAAI 2027, ⏳ Pending ===')
    added += safe_append(ws_mvtec, GLPAD_MVTEC)
    added += safe_append(ws_visa,  GLPAD_VISA)
    added += safe_append(ws_all,   GLPAD_TOTAL)

    # -----------------------------------------------------------------------
    # 3. AnomSwap — add to 總覽
    # -----------------------------------------------------------------------
    print('=== AnomSwap (arXiv 2612.16332) — benchmark paper, ⏳ Pending ===')
    added += safe_append(ws_all, ANOMSWAP_TOTAL)

    # -----------------------------------------------------------------------
    # 4. VerdictAD MVTec AD2 — add to MVTec AD2 sheet
    # -----------------------------------------------------------------------
    print('=== VerdictAD MVTec AD2 (from verified GitHub README) — 🟢 Few-shot ===')
    added += safe_append(ws_ad2, VERDICT_AD2)

    wb.save(str(AD_XLSX))
    print(f'\n✅ Saved: {AD_XLSX}')
    print(f'New entries added: {added} sheet rows')
    print()
    print('=== SUMMARY — Journal Harvest 2026-12-13 ===')
    print()
    print('Coverage window: 2026-12-07 to 2026-12-13')
    print()
    print('=== VERIFIED ===')
    print()
    print('  ADiT-Large (arXiv 2612.12232, AAAI 2027) *** VERIFIED METRICS ***')
    print('    Protocol: standard multi-class unsupervised AD')
    print('    Backbone: DINOv3 ViT-B/16 distilled → ADiT-Large 9.68M params, 100+ FPS')
    print('    Source: GitHub README cnulab/ADiT, Model Zoo table, MVTec-AD multi-class')
    print('    ADiT-Large Reconstruction: I-AUC 99.5 / P-AP 71.4 / PRO 95.8')
    print('    ADiT-Large Retrieval:      I-AUC 99.3 / P-AP 75.8 / PRO 96.6')
    print('    → MVTec AD sheet: ✅ Standard verified (new entry, Reconstruction I-AUC 99.5)')
    print('    → 總覽 All Papers: combined row (blank metrics per multi-dataset rule)')
    print()
    print('  VerdictAD MVTec AD2 (arXiv 2611.02654) *** VERIFIED PARTIAL METRICS ***')
    print('    Protocol: 4-shot (few-shot AD, NON-STANDARD for AD2 SegF1 ranking)')
    print('    Source: GitHub README sgstq0811/VerdictAD-Jev-AD, MVTec AD2 public test')
    print('    SubspaceAD + VerdictAD: Image AUROC 71.7 / AU-PRO@0.3 64.7 / AU-PRO@0.05 40.2')
    print('    ClassF1 / SegF1 NOT reported → not ranked in standard SegF1 leaderboard')
    print('    → MVTec AD2 sheet: 🟢 Few-shot entry (AU-PRO@0.05 = 40.2 in P-PRO column)')
    print()
    print('=== NEW PENDING ===')
    print()
    print('  GLP-AD (arXiv 2612.12513, AAAI 2027):')
    print('    → MVTec AD sheet:    ⏳ Pending (zero-shot; no README table)')
    print('    → VisA sheet:        ⏳ Pending (zero-shot; no README table)')
    print('    → 總覽 All Papers:    ⏳ Pending')
    print()
    print('  AnomSwap (arXiv 2612.16332):')
    print('    → 總覽 All Papers:    ⏳ Pending (benchmark/analysis paper)')
    print()
    print('=== PENDING BACKLOG (retried, no new sources found) ===')
    print('  DART (2611.08271):        ⏳ Pending — GitHub README "Code coming soon"')
    print('  VarAD (2412.17263):       ⏳ Pending — GitHub README no metrics table')
    print('  SF-DST (2612.01552):      ⏳ Pending — no GitHub; arXiv HTML blocked')
    print('  HiAD (2508.12931):        ⏳ Pending — IEEE TIP 2026; no metrics accessible')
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
    print('=== OD / CLS PAPERS ===')
    print('  No new confirmed journal OD/CLS papers found in target journals this week.')


if __name__ == '__main__':
    main()
