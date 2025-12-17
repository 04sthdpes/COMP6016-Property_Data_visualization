import pandas as pd
from sklearn.metrics import precision_score, recall_score, f1_score

# Load similarity predictions
similarity_df = pd.read_csv("static/csv/main_14_25/weighted_reference_similarity.csv")

# Ground truth dictionary (extended)
ground_truth = {
    "438.pdf": ["420.pdf", "425.pdf", "437.pdf", "424.pdf"],
    "406.pdf": ["405.pdf", "390.pdf", "378.pdf"],
    "403.pdf": ["397.pdf", "396.pdf", "402.pdf"],
    "408.pdf": ["398.pdf", "381.pdf", "387.pdf", "404.pdf"],
    "353.pdf": ["323.pdf", "331.pdf", "333.pdf", "335.pdf"],
    "371.pdf": ["357.pdf", "362.pdf", "365.pdf", "364.pdf"],
    "299.pdf": ["288.pdf", "290.pdf", "297.pdf"],
    "300.pdf": ["289.pdf", "298.pdf", "292.pdf"],
    "301.pdf": ["291.pdf", "295.pdf", "298.pdf"],
    "302.pdf": ["296.pdf", "297.pdf"],
    "303.pdf": ["302.pdf", "296.pdf", "292.pdf"],
    "308.pdf": ["304.pdf", "305.pdf", "307.pdf"],
    "315.pdf": ["309.pdf", "312.pdf", "306.pdf"],
    "278.pdf": ["264.pdf", "268.pdf", "273.pdf", "276.pdf"],
    "269.pdf": ["253.pdf", "262.pdf", "258.pdf"],
    "332.pdf": ["316.pdf", "324.pdf"],
    "339.pdf": ["311.pdf", "314.pdf", "320.pdf"],
    "337.pdf": ["317.pdf", "318.pdf", "336.pdf"],
    "347.pdf": ["322.pdf", "327.pdf", "330.pdf"]
}

# Try multiple top-K values
for top_k in [5, 10, 15]:
    print(f"\n🔎 Evaluation for Top-{top_k}")
    all_precisions, all_recalls, all_f1s = [], [], []

    for src, true_targets in ground_truth.items():
        preds = similarity_df[similarity_df["SourceFile"] == src].sort_values(by="SimilarityScore", ascending=False)
        predicted_targets = preds["TargetFile"].head(top_k).tolist()

        y_true = [1 if tgt in true_targets else 0 for tgt in predicted_targets]
        y_pred = [1] * len(y_true)

        if any(y_true):  # Skip if no positive ground truth matches
            precision = precision_score(y_true, y_pred)
            recall = recall_score(y_true, y_pred)
            f1 = f1_score(y_true, y_pred)

            all_precisions.append(precision)
            all_recalls.append(recall)
            all_f1s.append(f1)

            print(f"{src:<10} | Precision: {precision:.2f} | Recall: {recall:.2f} | F1: {f1:.2f}")

    # Overall average
    print(f"\n Average Metrics for Top-{top_k}")
    print(f"Precision: {sum(all_precisions)/len(all_precisions):.3f}")
    print(f"Recall:    {sum(all_recalls)/len(all_recalls):.3f}")
    print(f"F1-Score:  {sum(all_f1s)/len(all_f1s):.3f}")
