<div align="center">

<h1>Aspect-Based Sentiment Analysis<br>of Language-Learning App Reviews</h1>

Deep learning models that score lessons, app and cost in 622,691 Vietnamese Google Play reviews

[Tiếng Việt](README.md) · English

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-ViSoBERT-EE4C2C?logo=pytorch&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-TF--IDF-F7931E?logo=scikitlearn&logoColor=white)
![Web](https://img.shields.io/badge/Web-GitHub%20Pages-222?logo=github&logoColor=white)
[![MIT license](https://img.shields.io/badge/License-MIT-0b63ce)](LICENSE)

### [Score a review](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/) · [Observatory](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/dai-quan-sat.html) · [Report cards](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/hoc-ba.html) · [Quiz](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/do-vui.html)

</div>

A star rating does not say whether a user is talking about the **lessons**, the **app** or the **price**. This project trains models that read Vietnamese reviews, slang and emoji included, score each of the three aspects from 1 to 5, and track 20 language apps from 2019 to 2026. The task is known as aspect-based sentiment analysis [[1]](#references) and has been studied in Vietnamese on smartphone reviews [[2]](#references). The websites are in Vietnamese.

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

- **A 0.9 MB model that matches a 372 MB transformer.** ViSoBERT [[3]](#references) is fine-tuned on 20,342 labelled reviews, then labels 341,975 new ones to teach a small network [[4]](#references) that runs in the browser. Macro F1 on three levels: **72.8** against 71.8 for ViSoBERT.
- **An evaluation without leakage.** The first version of this project duplicated data before splitting it, so 79% of its test sentences were also in training. The same SVM drops from 64.1% to 54.0% on unseen text. All results here use a split by content.
- **An independent check.** On about 325,000 new reviews, model scores separate 4–5 star from 1–2 star ratings with an AUC of **0.938**. Stars were never used in training.
- **Robust to typing without accents.** Accuracy on accent-stripped test reviews rose from 49.8% to 63.6% (five levels), at the same model size.
- **A clear trend.** Across 14 apps present since 2019, the average share of reviews mentioning cost rose from 5% to 15%, and the share of 1–2 star ratings from 5% to 17%.
- **Automatic detection of review storms.** In August 2022, Quizlet's share of 1–2 star reviews jumped from 4% to 72% after an update moved familiar study modes behind a paywall, according to its reviewers.

## What the reviews say

![Complaint topics by app](reports/figures/complaint_topics.png)

<sub>Percentage of complaints per app (columns) that mention each topic (rows). Having to pay ("Phải trả tiền") leads in 9 apps, bugs ("Lỗi, văng, lag") in 8.</sub>

![Complaint topics over time](reports/figures/topic_trends.png)

<sub>In 11 apps with enough complaints every year, complaints about paying grew from 14% to 28%, while complaints about bugs fell from 18% to 11%. "Phải trả tiền": having to pay. "Lỗi, văng, lag": bugs, crashes, lag. "Quảng cáo": ads. "Trừ tiền, hoàn tiền": billing. "Tài khoản, mất tiến độ": accounts. "Giới hạn lượt học": usage limits.</sub>

![Yearly trends](reports/figures/yearly_trends.png)

<sub>Left: reviews that mention cost. Middle: 1–2 star reviews. Right: grade for cost, out of 10. Average of 14 apps with 95% confidence bands.</sub>

![Report cards of 20 apps](reports/figures/report_cards.png)

<sub>Grades out of 10 for lessons (green), app (orange) and cost (blue). Fifteen of 20 apps score below 5 for cost.</sub>

![Fifteen review storms](reports/figures/event_timeline.png)

<sub>Percentage of 1–2 star reviews in the six months before (green) and during (orange) each storm.</sub>

![Low ratings by quarter](reports/figures/observatory_heatmap.png)

<sub>Percentage of 1–2 star reviews per app and quarter. Blank cells: fewer than 20 reviews.</sub>

## Results

Measured on 5,658 reviews with 3,731 distinct texts, none of them seen in training. Each distinct text counts once.

| Model | Macro F1, 3 levels | Accuracy, 3 levels | Accuracy, 5 levels | Within 1 point |
|---|:-:|:-:|:-:|:-:|
| **Distilled model (runs on the web)** | **72.8** (71.4–74.2) | **80.9** | **64.2** (62.9–65.5) | **90.3** |
| ViSoBERT | 71.8 (70.3–73.1) | 79.6 | 63.2 (61.8–64.5) | 89.9 |
| Logistic Regression | 70.5 (69.1–71.8) | 79.1 | 61.6 (60.3–62.9) | 89.2 |
| Bi-GRU [[5]](#references) | 69.4 (67.9–70.8) | 78.3 | 60.2 (59.0–61.5) | 88.1 |
| TextCNN [[6]](#references) | 68.8 (67.2–70.2) | 77.6 | 59.2 (57.9–60.5) | 88.0 |
| Bi-LSTM [[7]](#references) | 68.8 (67.3–70.3) | 78.5 | 59.9 (58.7–61.3) | 88.2 |
| Linear SVM | 67.7 (66.2–69.0) | 76.2 | 59.4 (58.1–60.7) | 86.8 |
| *Majority class* | 43.0 (42.0–44.1) | 72.2 | 47.5 (46.1–48.9) | 72.6 |

<sub>"3 levels" groups scores into bad (1–2), neutral (3) and good (4–5). Brackets show 95% confidence intervals, bootstrapped by review text.</sub>

![Model size against score](reports/figures/size_vs_score.png)

<sub>Parameters (log scale) against macro F1 on three levels. The distilled model is about 200 times smaller than ViSoBERT.</sub>

![Model scores against star ratings](reports/figures/stars_check.png)

<sub>Left: average ViSoBERT score by star rating. Right: average stars and report card grade of each app. Stars were never used in training.</sub>

![Six ways to teach the small model](reports/figures/experiments.png)

<sub>Accuracy on five levels for original reviews (green) and the same reviews without accents (orange). The fourth row runs on the web.</sub>

Labels are the ceiling here: identical reviews received the same label only 72% of the time, so three-level results are more dependable than exact scores.

![Where the model fails and how reliable its confidence is](reports/figures/reliability.png)

<sub>Left: share of reviews placed in the right three-level group, by type of review. Right: stated confidence against actual accuracy.</sub>

## How it works

![Labelled reviews teach ViSoBERT. ViSoBERT scores new reviews and teaches a small web model. The scored reviews are aggregated into the observatory and report cards](reports/figures/system-overview.en.png)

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

## References

1. Pontiki, M., Galanis, D., Pavlopoulos, J., Papageorgiou, H., Androutsopoulos, I., & Manandhar, S. (2014). SemEval-2014 Task 4: Aspect Based Sentiment Analysis. *Proceedings of the 8th International Workshop on Semantic Evaluation*, 27–35. [doi:10.3115/v1/S14-2004](https://doi.org/10.3115/v1/S14-2004)
2. Phan, L. L., Pham, P. H., Nguyen, K. T.-T., Huynh, S. K., Nguyen, T. T., Nguyen, L. T., Huynh, T. V., & Nguyen, K. V. (2021). SA2SL: From Aspect-Based Sentiment Analysis to Social Listening System for Business Intelligence. *Lecture Notes in Computer Science*, 647–658. [doi:10.1007/978-3-030-82147-0_53](https://doi.org/10.1007/978-3-030-82147-0_53)
3. Nguyen, N., Phan, T., Nguyen, D.-V., & Nguyen, K. (2023). ViSoBERT: A Pre-Trained Language Model for Vietnamese Social Media Text Processing. *Proceedings of EMNLP 2023*, 5191–5207. [doi:10.18653/v1/2023.emnlp-main.315](https://doi.org/10.18653/v1/2023.emnlp-main.315)
4. Hinton, G., Vinyals, O., & Dean, J. (2015). Distilling the Knowledge in a Neural Network. [arXiv:1503.02531](https://arxiv.org/abs/1503.02531)
5. Cho, K., van Merrienboer, B., Gulcehre, C., Bahdanau, D., Bougares, F., Schwenk, H., & Bengio, Y. (2014). Learning Phrase Representations using RNN Encoder–Decoder for Statistical Machine Translation. *Proceedings of EMNLP 2014*, 1724–1734. [doi:10.3115/v1/D14-1179](https://doi.org/10.3115/v1/D14-1179)
6. Kim, Y. (2014). Convolutional Neural Networks for Sentence Classification. *Proceedings of EMNLP 2014*, 1746–1751. [doi:10.3115/v1/D14-1181](https://doi.org/10.3115/v1/D14-1181)
7. Hochreiter, S., & Schmidhuber, J. (1997). Long Short-Term Memory. *Neural Computation*, 9(8), 1735–1780. [doi:10.1162/neco.1997.9.8.1735](https://doi.org/10.1162/neco.1997.9.8.1735)

## Team

Nguyễn Lê Nguyên Khánh, Huỳnh Quốc Anh, Trần Quang Hưng.

Supervisor: Dr. Đặng Thị Phúc

Course: Deep Learning

## License

Code, charts and documentation are released under the [MIT license](LICENSE). Some parts carry their own terms:

- **Reviews** in `data/` and quoted on the website belong to the people who posted them on Google Play. Use them for study and research only.
- **Model weights** in `docs/weights.js` were distilled from [ViSoBERT](https://huggingface.co/uitnlp/visobert), which its authors release under AGPL-3.0 for research purposes. Use them for study and research only.
- **Fonts** in `docs/fonts/` are under the SIL Open Font License 1.1.

This is a study project, not affiliated with any of the apps.
