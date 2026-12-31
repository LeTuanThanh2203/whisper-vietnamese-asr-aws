"""Regenerate the local report figure from the published CSVs (matplotlib)."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA = Path(__file__).resolve().parents[1] / "docs/evidence/week4/local"
COLORS = {"tiny": "#365789", "base": "#067564"}
LABELS = {"all": "Toàn tập", "read_speech": "Giọng đọc", "long_speech": "Đoạn dài",
          "background_noise": "Nhiễu nền", "english_terms": "Từ tiếng Anh", "non_speech": "Không lời"}


def main():
    rows = {}
    for filename in ("summary.csv", "scenarios.csv"):
        with (DATA / filename).open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                rows[r["model"], r.get("scenario", "all")] = r
    fig, axes = plt.subplots(1, 3, figsize=(12, 5.6))
    fig.subplots_adjust(left=.166, right=.98, top=.743, bottom=.14, wspace=.14)
    fig.text(.03, .916, "Base giảm lỗi ở cả bốn nhóm có lời", fontsize=20, weight="bold", color="#172E49")
    fig.text(.03, .85, "Đo cục bộ trên CPU. 35 tệp mỗi mô hình. Giá trị thấp hơn tốt hơn", fontsize=11, color="#465E74")
    for x, (m, color) in zip((.79, .89), COLORS.items()):
        fig.text(x, .89, "■ " + m.title(), fontsize=13, weight="bold", color=color)
    for i, (key, title, limit) in enumerate((("corpus_wer", "WER (%)", 1.18),
                                            ("corpus_cer", "CER (%)", .72),
                                            ("overall_rtf", "RTF toàn nhóm", .168))):
        ax = axes[i]
        ax.set_title(title, color="#172E49", fontsize=12, weight="bold", loc="left", pad=10)
        ax.set_xlim(0, limit)
        ax.set_ylim(5.5, -.5)
        ax.axis("off")
        ax.axhspan(-.46, .46, color="#EEF3F8", zorder=0)
        for j, (group, label) in enumerate(LABELS.items()):
            if i == 0:
                ax.text(-.04, j, label, ha="right", va="center", transform=ax.get_yaxis_transform(),
                        color="#172E49", weight="bold" if j == 0 else "normal", fontsize=11)
            if group == "non_speech" and i < 2:
                ax.text(0, j, "Không tính", va="center", color="#657587", fontsize=10)
                continue
            for off, (m, color) in zip((-.18, .18), COLORS.items()):
                x = float(rows[m, group][key])
                ax.barh(j + off, x, height=.25, color=color)
                value = f"{100*x:.2f}" if i < 2 else f"{x:.3f}"
                ax.text(x+.014*limit, j+off, value.replace(".", ","), color=color, fontsize=9.5,
                        va="center", weight="bold")
    fig.text(.03, .052, "WER và CER tính trên 30 tệp có lời. Cả hai mô hình đều không sinh chữ ở 5 tệp không lời.",
             fontsize=10.5, color="#465E74")
    fig.savefig(DATA / "comparison.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    main()
