"""Classification and initial tracking for model-specific integrations."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/upstream-feature-radar/scripts"))
from build_report import default_pr_status


class ModelIntegrationTests(unittest.TestCase):
    def test_device_normalization_reuses_existing_vision_path(self):
        # Check the actual labels, independently of later management decisions.
        for date, number, expected in (
            ("2026-12-02", 70615, "暂不追踪"),  # LLaVA-NeXT
            ("2026-12-02", 70974, "暂不追踪"),  # CLIP, no pooling change
            ("2026-12-04", 70649, "暂不追踪"),  # LLaVA and Pixtral
            ("2026-12-07", 71612, "待评估"),  # DeepSeek-OCR
        ):
            with self.subTest(number=number):
                path = ROOT / "reports" / date / "analysis.json"
                rows = json.loads(path.read_text(encoding="utf-8-sig"))["prs"]
                row = next(r for r in rows if r["repo"] == "vllm-project/vllm" and r["number"] == number)
                self.assertEqual(row["feature_types"], ["模型侧：多模态组件 / 视觉Encoder"])
                self.assertEqual(default_pr_status(row), expected)

    def test_shared_processing_change_remains_in_scope_in_either_order(self):
        types = ["模型侧：多模态组件 / 视觉Encoder", "框架侧：多模态 / 图像/视频/音频处理"]
        for labels in (types, types[::-1]):
            row = dict(category="feature", applicable_models=["LLaVA / LLaVA-1.5"], feature_types=labels)
            self.assertEqual(default_pr_status(row), "待评估")
