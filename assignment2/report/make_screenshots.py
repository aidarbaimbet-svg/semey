"""Render Appendix A screenshots from the EXECUTED notebooks: each image shows the code cell(s), the output and the
execution counter, exactly as stored in the notebook. Needs Google Chrome (headless) and nbconvert.

    python report/make_screenshots.py            (from the assignment2 folder, after running the three notebooks)

Cells are picked by a piece of their source text, so the list survives small edits of the notebooks.
"""
import copy, os, subprocess, sys, tempfile

import nbformat
from nbconvert import HTMLExporter
from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "appendix_a")
CHROME = os.environ.get("CHROME", r"C:\Program Files\Google\Chrome\Application\chrome.exe")

# (file name, notebook, [source snippets of the cells to show])
SHOTS = [
    ("A1_1.1_class_comparison", "part1_phishing", ['df = pd.read_csv(URL_CSV', "# Class comparison", "# The shortcut"]),
    ("A2_1.2_zero_domain_overlap", "part1_phishing", ["idx = np.arange(len(df))"]),
    ("A3_1.2_baseline_and_format_check", "part1_phishing", ["def tfidf_baseline", "# Format check", "# Final baseline"]),
    ("A4_1.3_cnn_class_and_parameters", "part1_phishing", ["vocab = build_char_vocab", "# CNN settings"]),
    ("A5_1.3_training_loop", "part1_phishing", ["# Training: BCEWithLogitsLoss"]),
    ("A6_1.3_learning_curves", "part1_phishing", ['plot_curves(hist, "Character CNN"']),
    ("A7_1.3_test_table", "part1_phishing", ["# Threshold on validation", "test_loader = make_loader"]),
    ("A8_1.3_misclassified_urls", "part1_phishing", ["# Errors of the CNN", "# What do the errors have in common"]),
    ("A9_1.4_red_team", "part1_phishing", ['red = pd.read_csv("redteam_urls.csv")']),
    ("A10_2.1_statistics_seen_unseen", "part2_logs", ["traces = pd.read_csv", "# 70/15/15 split by block"]),
    ("A11_2.2_count_baseline", "part2_logs", ["cv = CountVectorizer"]),
    ("A12_2.3_model_with_packing", "part2_logs", ["vocab = build_event_vocab", "# RNN settings"]),
    ("A13_2.3_training_and_curves", "part2_logs", ["pos_weight = (Y", "plot_curves(hist"]),
    ("A14_2.3_test_table", "part2_logs", ["s_val_rnn = predict_scores", "test_loader = make_loader"]),
    ("A15_2.3_order_test", "part2_logs", ["rng = np.random.default_rng"]),
    ("A16_2.4_three_blocks", "part2_logs", ["typical = pd.Series"]),
    ("A17_3.1_predict_on_both_files", "part3_handover", ["# 20 random blocks", "for src, dst in", "red = pd.read_csv(f\"{OUT_DIR}/redteam_urls_scored"]),
    ("A18_3.2_forecast_and_brief", "part3_handover", ["p1 = pd.read_csv", "ev_fooled"]),
]


def crop(path):
    im = Image.open(path).convert("RGB")
    bbox = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
    im.crop((0, 0, im.width, min(im.height, bbox[3] + 12))).save(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    exporter = HTMLExporter(template_name="classic")
    for name, nb_name, snippets in SHOTS:
        nb = nbformat.read(os.path.join(ROOT, nb_name + ".ipynb"), as_version=4)
        cells = []
        for snip in snippets:
            hits = [c for c in nb.cells if c.cell_type == "code" and snip in c.source]
            assert len(hits) == 1, f"{name}: snippet {snip!r} matches {len(hits)} cells"
            cells.append(copy.deepcopy(hits[0]))
        sub = copy.deepcopy(nb); sub.cells = cells
        html, _ = exporter.from_notebook_node(sub)
        html = html.replace("</head>", f"<style>body{{margin:8px}} .container{{width:960px!important}}</style>"
                                       f"<title>{name}</title></head>")
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
            f.write(html)
        png = os.path.join(OUT, name + ".png")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--screenshot={png}",
                        "--window-size=1000,9000", "--force-device-scale-factor=2", "file:///" + f.name.replace("\\", "/")],
                       check=True, capture_output=True)
        crop(png)
        os.unlink(f.name)
        print("saved", os.path.relpath(png, ROOT))


if __name__ == "__main__":
    sys.exit(main())
