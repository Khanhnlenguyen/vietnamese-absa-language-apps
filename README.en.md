<div align="center">

<h1>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="reports/figures/cover.en-dark.svg">
  <img src="reports/figures/cover.en.svg" alt="Language App Observatory: what Vietnamese learners praise and complain about in 20 language apps, read from 623,000 Google Play reviews" width="100%">
</picture>
</h1>

[Tiếng Việt](README.md) · English

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-ViSoBERT-EE4C2C?logo=pytorch&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-TF--IDF-F7931E?logo=scikitlearn&logoColor=white)
![Web](https://img.shields.io/badge/Web-GitHub%20Pages-222?logo=github&logoColor=white)
[![MIT license](https://img.shields.io/badge/License-MIT-0b63ce)](LICENSE)

### [Score a review](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/) · [Observatory](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/dai-quan-sat.html) · [Report cards](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/hoc-ba.html) · [Quiz](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/do-vui.html)

</div>

A star rating does not say whether a user is talking about the **lessons**, the **app** or the **price**. This project trains models that read Vietnamese reviews, slang and emoji included, score each of the three aspects from 1 to 5, and track 20 language apps from 2019 to 2026. The websites are in Vietnamese.

It started as a Deep Learning course project at the Industrial University of Ho Chi Minh City.

<table>
<tr>
<td width="50%" valign="top">
<a href="https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/"><img src="assets/demo-score.gif" width="100%" alt="Typing a review, seeing three handwritten scores, then striking out words"></a>
<b><a href="https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/">Score a review</a></b><br>Type a review or open a CSV and get a 1–5 score per aspect. A red pen underlines the words that pull a score down; click a word to strike it out.
</td>
<td width="50%" valign="top">
<a href="https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/dai-quan-sat.html"><img src="assets/time-machine.gif" width="100%" alt="Twenty circles drifting towards the top right between 2019 and 2026"></a>
<b><a href="https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/dai-quan-sat.html">Observatory</a></b><br>A time machine of 20 apps. Further right: more reviews mention cost. Higher up: more 1–2 star ratings. Also complaint topics, review storms and CSV export.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/hoc-ba.html"><img src="assets/demo-report-card.gif" width="100%" alt="Turning the report cards of Duolingo, Cake and HelloTalk"></a>
<b><a href="https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/hoc-ba.html">Report cards</a></b><br>Each app graded on lessons, app and cost over eight years, with an overall grade and a downloadable image.
</td>
<td width="50%" valign="top">
<a href="https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/do-vui.html"><img src="assets/demo-quiz.gif" width="100%" alt="Guessing the star rating of a review and comparing with the model"></a>
<b><a href="https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/do-vui.html">Quiz</a></b><br>Read a real review, guess its star rating, and play against the model.
</td>
</tr>
</table>

## Highlights

- **A 0.9 MB model that matches a 372 MB transformer.** ViSoBERT is fine-tuned on 20,342 labelled reviews, then labels 341,975 new ones to teach a small network that runs in the browser. Macro F1 on three levels: **72.8** against 71.8 for ViSoBERT.
- **An evaluation without leakage.** The first version of this project duplicated data before splitting it, so 79% of its test sentences were also in training. The same SVM drops from 64.1% to 54.0% on unseen text. All results here use a split by content.
- **An independent check.** On about 325,000 new reviews, model scores separate 4–5 star from 1–2 star ratings with an AUC of **0.938**. Stars were never used in training.
- **Robust to typing without accents.** Accuracy on accent-stripped test reviews rose from 49.8% to 63.6% (five levels), at the same model size.
- **A clear trend.** Across 14 apps present since 2019, the average share of reviews mentioning cost rose from 5% to 15%, and the share of 1–2 star ratings from 5% to 17%.
- **Automatic detection of review storms.** In August 2022, Quizlet's share of 1–2 star reviews jumped from 4% to 72% after an update moved familiar study modes behind a paywall, according to its reviewers.

## What the reviews say

Chart text is in Vietnamese; captions explain each figure.

![Complaint topics by app](reports/figures/complaint_topics.png)

<sub>Share of complaints per app (columns) that mention each topic (rows). Framed cells mark the top reason. Having to pay ("Phải trả tiền") leads in 9 apps, bugs ("Lỗi, văng, lag") in 8.</sub>

![Complaint topics over time](reports/figures/topic_trends.png)

<sub>In 11 apps with enough complaints every year, complaints about paying grew from 14% to 28%, while complaints about bugs fell from 18% to 11%. Red: up by at least 3 points. Blue: down by at least 3 points.</sub>

![Yearly trends](reports/figures/yearly_trends.png)

<sub>Left: reviews that mention cost. Middle: 1–2 star reviews. Right: grade for cost, out of 10. Thick line: average of 14 apps. Thin lines: single apps.</sub>

![Report cards of 20 apps](reports/figures/report_cards.png)

<sub>Grades out of 10 for lessons (blue), app (green) and cost (red). Fifteen of 20 apps score below 5 for cost.</sub>

![Fifteen review storms](reports/figures/event_timeline.png)

<sub>Share of 1–2 star reviews before (open circle) and during (filled circle) each storm. Bigger circles mean more low ratings.</sub>

![Low ratings by quarter](reports/figures/observatory_heatmap.png)

<sub>Share of 1–2 star reviews per app and quarter. Black dots mark the storms.</sub>

## Results

Measured on 5,658 reviews with 3,731 distinct texts, none of them seen in training. Each distinct text counts once.

| Model | Macro F1, 3 levels | Accuracy, 3 levels | Accuracy, 5 levels | Within 1 point |
|---|:-:|:-:|:-:|:-:|
| **Distilled model (runs on the web)** | **72.8** (71.4–74.2) | **80.9** | **64.2** (62.9–65.5) | **90.3** |
| ViSoBERT | 71.8 (70.3–73.1) | 79.6 | 63.2 (61.8–64.5) | 89.9 |
| Logistic Regression | 70.5 (69.1–71.8) | 79.1 | 61.6 (60.3–62.9) | 89.2 |
| Bi-GRU | 69.4 (67.9–70.8) | 78.3 | 60.2 (59.0–61.5) | 88.1 |
| TextCNN | 68.8 (67.2–70.2) | 77.6 | 59.2 (57.9–60.5) | 88.0 |
| Bi-LSTM | 68.8 (67.3–70.3) | 78.5 | 59.9 (58.7–61.3) | 88.2 |
| Linear SVM | 67.7 (66.2–69.0) | 76.2 | 59.4 (58.1–60.7) | 86.8 |
| *Majority class* | 43.0 (42.0–44.1) | 72.2 | 47.5 (46.1–48.9) | 72.6 |

<sub>"3 levels" groups scores into bad (1–2), neutral (3) and good (4–5). Brackets show 95% confidence intervals, bootstrapped by review text.</sub>

![Model size against score](reports/figures/size_vs_score.png)

<sub>Parameters (log scale) against macro F1 on three levels. The distilled model is about 200 times smaller than ViSoBERT. Vertical bars: 95% confidence intervals.</sub>

![Model scores against star ratings](reports/figures/stars_check.png)

<sub>Left: average ViSoBERT score by star rating. Right: average stars and report card grade of each app. Stars were never used in training.</sub>

![Six ways to teach the small model](reports/figures/experiments.png)

<sub>Accuracy on five levels for original reviews (blue) and the same reviews without accents (orange). The highlighted row runs on the web.</sub>

Labels are the ceiling here: identical reviews received the same label only 72% of the time, so three-level results are more dependable than exact scores.

![Where the model fails and how reliable its confidence is](reports/figures/reliability.png)

<sub>Left: share of reviews placed in the right three-level group, by type of review. Right: stated confidence against actual accuracy.</sub>

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="reports/figures/system-overview.en-dark.svg">
  <img src="reports/figures/system-overview.en.svg" alt="Labelled reviews train ViSoBERT, which scores new reviews. Its scores teach a small web model and feed the observatory" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="reports/figures/review-scorer-pipeline.en-dark.svg">
  <img src="reports/figures/review-scorer-pipeline.en.svg" alt="A review goes through five steps: typing, normalising, splitting, 24 neurons, and scores for lessons, app and cost" width="100%">
</picture>

Both figures are drawn from real values: monthly review counts, app colours, ViSoBERT attention between words, and the neurons and probabilities of the sample sentence.

1. Reviews are normalised (slang, emoji, stretched letters) and split so that identical texts stay in one set.
2. ViSoBERT learns three aspects jointly, each with six classes: not mentioned, or a score from 1 to 5.
3. Its probabilities on unlabelled reviews become soft labels for a TF-IDF network with 24 hidden units, stored as int8.
4. The same weights run in Python and JavaScript. Tests compare scores on 60 sentences and complaint topics on more than 700.
5. Monthly low-rating shares are compared with the previous six months by a two-proportion test (z > 4).

## Quick start

```bash
git clone https://github.com/Khanhnlenguyen/vietnamese-absa-language-apps.git
cd vietnamese-absa-language-apps
pip install -e .
python -m absa.predict "Bài học hay nhưng gói pro đắt quá"
```

```python
from absa.predict import Predictor

Predictor().predict("app lag, ko vào đc")
# {"Lesson_Quality": -1, "App_Performance": 1, "Cost": -1}   (-1 means not mentioned)
```

The full pipeline, from crawling to figures, is listed in the [Vietnamese README](README.md#chạy-lại-từ-đầu).

## Limitations

- Labels were made by the team with help from an LLM and only spot-checked.
- Sarcasm and jokes still fool the model. Reviews that mix praise and complaints are the hardest.
- Reviewers do not represent all users, and Google Play may have removed older reviews.
- Complaint topics come from keyword rules. In a random check, 89% of topic tags were right. That check was read by an AI assistant, not a second person.

More detail, in Vietnamese: [model card](reports/MODEL_CARD.md) and [data card](reports/DATA_CARD.md).

## Team

Nguyễn Lê Nguyên Khánh, Huỳnh Quốc Anh, Trần Quang Hưng. Supervisor: Dr. Đặng Thị Phúc.

## License

Code, charts and documentation are released under the [MIT license](LICENSE). Some parts carry their own terms:

- **Reviews** in `data/` and quoted on the website belong to the people who posted them on Google Play. Use them for study and research only.
- **Model weights** in `docs/weights.js` were distilled from [ViSoBERT](https://huggingface.co/uitnlp/visobert), which its authors release under AGPL-3.0 for research purposes. Use them for study and research only.
- **Fonts** in `docs/fonts/` are under the SIL Open Font License 1.1.

This is a study project, not affiliated with any of the apps.
