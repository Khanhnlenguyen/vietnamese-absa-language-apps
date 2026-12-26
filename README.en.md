<div align="center">

<h1>Language App Observatory</h1>

Aspect-based sentiment analysis of 622,691 Vietnamese Google Play reviews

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
- **An independent check.** On about 325,000 new reviews, model scores separate 4–5 star from 1–2 star ratings with an AUC [[20]](#references) of **0.938**. Stars were never used in training.
- **Robust to typing without accents.** Accuracy on accent-stripped test reviews rose from 49.8% to 63.6% (five levels), at the same model size.
- **A clear trend.** Across 14 apps present since 2019, the average share of reviews mentioning cost rose from 5% to 15%, and the share of 1–2 star ratings from 5% to 17%.
- **Automatic detection of review storms.** In August 2022, Quizlet's share of 1–2 star reviews jumped from 4% to 72% after an update moved familiar study modes behind a paywall, according to its reviewers.

## What the reviews say

Chart text is in Vietnamese; captions explain each figure.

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
| Bi-GRU | 69.4 (67.9–70.8) | 78.3 | 60.2 (59.0–61.5) | 88.1 |
| TextCNN | 68.8 (67.2–70.2) | 77.6 | 59.2 (57.9–60.5) | 88.0 |
| Bi-LSTM | 68.8 (67.3–70.3) | 78.5 | 59.9 (58.7–61.3) | 88.2 |
| Linear SVM | 67.7 (66.2–69.0) | 76.2 | 59.4 (58.1–60.7) | 86.8 |
| *Majority class* | 43.0 (42.0–44.1) | 72.2 | 47.5 (46.1–48.9) | 72.6 |

<sub>"3 levels" groups scores into bad (1–2), neutral (3) and good (4–5). Brackets show 95% confidence intervals, bootstrapped by review text [[19]](#references).</sub>

![Model size against score](reports/figures/size_vs_score.png)

<sub>Parameters (log scale) against macro F1 on three levels. The distilled model is about 200 times smaller than ViSoBERT.</sub>

![Model scores against star ratings](reports/figures/stars_check.png)

<sub>Left: average ViSoBERT score by star rating. Right: average stars and report card grade of each app. Stars were never used in training.</sub>

![Six ways to teach the small model](reports/figures/experiments.png)

<sub>Accuracy on five levels for original reviews (green) and the same reviews without accents (orange). The fourth row runs on the web.</sub>

Labels are the ceiling here: identical reviews received the same label only 72% of the time, so three-level results are more dependable than exact scores.

![Where the model fails and how reliable its confidence is](reports/figures/reliability.png)

<sub>Left: share of reviews placed in the right three-level group, by type of review. Right: stated confidence against actual accuracy [[21]](#references).</sub>

## How it works

![Labelled reviews teach ViSoBERT. ViSoBERT scores new reviews and teaches a small web model. The scored reviews are aggregated into the observatory and report cards](reports/figures/system-overview.en.png)

<sub>The small pictures are drawn from the real data: label distribution, reviews per quarter and the two most common complaints.</sub>

Every chart and diagram is drawn in [`notebooks/Truc_quan_hoa.ipynb`](notebooks/Truc_quan_hoa.ipynb) with seaborn [[40]](#references) and matplotlib [[39]](#references).

1. Reviews are normalised (slang, emoji, stretched letters) and split so that identical texts stay in one set [[18]](#references).
2. ViSoBERT [[4]](#references) learns three aspects jointly [[8]](#references), each with six classes: not mentioned, or a score from 1 to 5.
3. Its probabilities on unlabelled reviews become soft labels [[7]](#references) for a TF-IDF [[14]](#references) network with 24 hidden units, stored as int8 [[17]](#references).
4. The same weights run in Python and JavaScript. Tests compare scores on 60 sentences and complaint topics on more than 700.
5. Monthly low-rating shares are compared with the previous six months by a two-proportion test [[22]](#references) (z > 4).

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

## References

Numbers in square brackets above point to this list.

### The task and related work

| | Reference | Used for |
|--:|---|---|
| [1] | Pontiki, M., Galanis, D., Pavlopoulos, J., Papageorgiou, H., Androutsopoulos, I., & Manandhar, S. (2014). SemEval-2014 Task 4: Aspect Based Sentiment Analysis. *Proceedings of the 8th International Workshop on Semantic Evaluation*, 27–35. [doi:10.3115/v1/S14-2004](https://doi.org/10.3115/v1/S14-2004) | Defines aspect-based sentiment analysis |
| [2] | Liu, B. (2012). *Sentiment Analysis and Opinion Mining*. Synthesis Lectures on Human Language Technologies. [doi:10.2200/S00416ED1V01Y201204HLT016](https://doi.org/10.2200/S00416ED1V01Y201204HLT016) | Textbook on sentiment analysis, further reading |
| [3] | Phan, L. L., Pham, P. H., Nguyen, K. T.-T., Huynh, S. K., Nguyen, T. T., Nguyen, L. T., Huynh, T. V., & Nguyen, K. V. (2021). SA2SL: From Aspect-Based Sentiment Analysis to Social Listening System for Business Intelligence. *Lecture Notes in Computer Science*, 647–658. [doi:10.1007/978-3-030-82147-0_53](https://doi.org/10.1007/978-3-030-82147-0_53) | Same task in Vietnamese: UIT-ViSFD, 11,122 smartphone reviews, further reading |

### Models and training

| | Reference | Used for |
|--:|---|---|
| [4] | Nguyen, N., Phan, T., Nguyen, D.-V., & Nguyen, K. (2023). ViSoBERT: A Pre-Trained Language Model for Vietnamese Social Media Text Processing. *Proceedings of EMNLP 2023*, 5191–5207. [doi:10.18653/v1/2023.emnlp-main.315](https://doi.org/10.18653/v1/2023.emnlp-main.315). [Weights](https://huggingface.co/uitnlp/visobert) | The teacher, fine-tuned in [`train_transformer.py`](scripts/train_transformer.py) |
| [5] | Conneau, A., Khandelwal, K., Goyal, N., et al. (2020). Unsupervised Cross-lingual Representation Learning at Scale. *Proceedings of ACL 2020*, 8440–8451. [doi:10.18653/v1/2020.acl-main.747](https://doi.org/10.18653/v1/2020.acl-main.747) | XLM-R, the architecture ViSoBERT builds on |
| [6] | Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, L., & Polosukhin, I. (2017). Attention Is All You Need. *Advances in Neural Information Processing Systems 30*. [arXiv:1706.03762](https://arxiv.org/abs/1706.03762) | The Transformer behind ViSoBERT and PhoBERT |
| [7] | Hinton, G., Vinyals, O., & Dean, J. (2015). Distilling the Knowledge in a Neural Network. *NIPS 2014 Deep Learning Workshop*. [arXiv:1503.02531](https://arxiv.org/abs/1503.02531) | Knowledge distillation: the student learns from teacher probabilities, in [`distill.py`](scripts/distill.py) |
| [8] | Caruana, R. (1997). Multitask Learning. *Machine Learning*, 28(1), 41–75. [doi:10.1023/A:1007379606734](https://doi.org/10.1023/A:1007379606734) | Multitask learning: one shared encoder, three heads, in [`neural.py`](src/absa/neural.py) |
| [9] | Hochreiter, S., & Schmidhuber, J. (1997). Long Short-Term Memory. *Neural Computation*, 9(8), 1735–1780. [doi:10.1162/neco.1997.9.8.1735](https://doi.org/10.1162/neco.1997.9.8.1735) | Bi-LSTM model |
| [10] | Schuster, M., & Paliwal, K. K. (1997). Bidirectional recurrent neural networks. *IEEE Transactions on Signal Processing*, 45(11), 2673–2681. [doi:10.1109/78.650093](https://doi.org/10.1109/78.650093) | Reading both ways in Bi-LSTM and Bi-GRU |
| [11] | Cho, K., van Merrienboer, B., Gulcehre, C., Bahdanau, D., Bougares, F., Schwenk, H., & Bengio, Y. (2014). Learning Phrase Representations using RNN Encoder–Decoder for Statistical Machine Translation. *Proceedings of EMNLP 2014*, 1724–1734. [doi:10.3115/v1/D14-1179](https://doi.org/10.3115/v1/D14-1179) | Bi-GRU model |
| [12] | Kim, Y. (2014). Convolutional Neural Networks for Sentence Classification. *Proceedings of EMNLP 2014*, 1746–1751. [doi:10.3115/v1/D14-1181](https://doi.org/10.3115/v1/D14-1181) | TextCNN model |
| [13] | Cortes, C., & Vapnik, V. (1995). Support-vector networks. *Machine Learning*, 20(3), 273–297. [doi:10.1007/BF00994018](https://doi.org/10.1007/BF00994018) | Linear SVM model |
| [14] | Spärck Jones, K. (1972). A statistical interpretation of term specificity and its application in retrieval. *Journal of Documentation*, 28(1), 11–21. [doi:10.1108/eb026526](https://doi.org/10.1108/eb026526) | The idea behind IDF: rarer terms weigh more |
| [15] | Manning, C. D., Raghavan, P., & Schütze, H. (2008). *Introduction to Information Retrieval*. Cambridge University Press. [doi:10.1017/CBO9780511809071](https://doi.org/10.1017/CBO9780511809071) | TF-IDF with log term frequency and length normalisation, in [`predict.py`](src/absa/predict.py) |
| [16] | Loshchilov, I., & Hutter, F. (2019). Decoupled Weight Decay Regularization. *ICLR 2019*. [arXiv:1711.05101](https://arxiv.org/abs/1711.05101) | AdamW, the optimiser for the current neural networks |
| [17] | Jacob, B., Kligys, S., Chen, B., Zhu, M., Tang, M., Howard, A., Adam, H., & Kalenichenko, D. (2018). Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference. *Proceedings of CVPR 2018*, 2704–2713. [doi:10.1109/CVPR.2018.00286](https://doi.org/10.1109/CVPR.2018.00286) | Storing weights as 8-bit integers, in [`export_web.py`](scripts/export_web.py) |

### Evaluation and reporting

| | Reference | Used for |
|--:|---|---|
| [18] | Kaufman, S., Rosset, S., Perlich, C., & Stitelman, O. (2012). Leakage in data mining: Formulation, detection, and avoidance. *ACM Transactions on Knowledge Discovery from Data*, 6(4), 1–21. [doi:10.1145/2382577.2382579](https://doi.org/10.1145/2382577.2382579) | Data leakage and how to avoid it, in [`data.py`](src/absa/data.py) |
| [19] | Efron, B. (1979). Bootstrap Methods: Another Look at the Jackknife. *The Annals of Statistics*, 7(1), 1–26. [doi:10.1214/aos/1176344552](https://doi.org/10.1214/aos/1176344552) | 95% confidence intervals, in [`metrics.py`](src/absa/metrics.py) |
| [20] | Hanley, J. A., & McNeil, B. J. (1982). The meaning and use of the area under a receiver operating characteristic (ROC) curve. *Radiology*, 143(1), 29–36. [doi:10.1148/radiology.143.1.7063747](https://doi.org/10.1148/radiology.143.1.7063747) | AUC between model scores and star ratings |
| [21] | Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On Calibration of Modern Neural Networks. *ICML 2017*. [arXiv:1706.04599](https://arxiv.org/abs/1706.04599) | Expected calibration error, in [`analyze_errors.py`](scripts/analyze_errors.py) |
| [22] | NIST/SEMATECH. *e-Handbook of Statistical Methods*, section 7.3.3: How can we determine whether two processes produce the same proportion of defectives? [itl.nist.gov](https://www.itl.nist.gov/div898/handbook/prc/section3/prc33.htm) | Two-proportion test for complaint waves, in [`build_observatory.py`](scripts/build_observatory.py) |
| [23] | Mitchell, M., Wu, S., Zaldivar, A., Barnes, P., Vasserman, L., Hutchinson, B., Spitzer, E., Raji, I. D., & Gebru, T. (2019). Model Cards for Model Reporting. *Proceedings of the Conference on Fairness, Accountability, and Transparency*, 220–229. [doi:10.1145/3287560.3287596](https://doi.org/10.1145/3287560.3287596) | Format of the [model card](reports/MODEL_CARD.md) |
| [24] | Gebru, T., Morgenstern, J., Vecchione, B., Vaughan, J. W., Wallach, H., Daumé III, H., & Crawford, K. (2021). Datasheets for datasets. *Communications of the ACM*, 64(12), 86–92. [doi:10.1145/3458723](https://doi.org/10.1145/3458723) | Format of the [data card](reports/DATA_CARD.md) |

### First report, March 2026

| | Reference | Used for |
|--:|---|---|
| [25] | Nguyen, D. Q., & Nguyen, A. T. (2020). PhoBERT: Pre-trained language models for Vietnamese. *Findings of the Association for Computational Linguistics: EMNLP 2020*, 1037–1042. [doi:10.18653/v1/2020.findings-emnlp.92](https://doi.org/10.18653/v1/2020.findings-emnlp.92) | PhoBERT model |
| [26] | Lai, S., Xu, L., Liu, K., & Zhao, J. (2015). Recurrent Convolutional Neural Networks for Text Classification. *Proceedings of the AAAI Conference on Artificial Intelligence*, 29(1). [doi:10.1609/aaai.v29i1.9513](https://doi.org/10.1609/aaai.v29i1.9513) | TextRCNN model |
| [27] | Bojanowski, P., Grave, E., Joulin, A., & Mikolov, T. (2017). Enriching Word Vectors with Subword Information. *Transactions of the Association for Computational Linguistics*, 5, 135–146. [doi:10.1162/tacl_a_00051](https://doi.org/10.1162/tacl_a_00051) | FastText vectors for two LSTM models |
| [28] | Wei, J., & Zou, K. (2019). EDA: Easy Data Augmentation Techniques for Boosting Performance on Text Classification Tasks. *Proceedings of EMNLP-IJCNLP 2019*, 6381–6387. [doi:10.18653/v1/D19-1670](https://doi.org/10.18653/v1/D19-1670) | Augmentation by synonyms, deletion and shuffling. No longer used |
| [29] | Mỹ Y. (2025, May 2). *Sentiment Analysis là gì? Tất tần tật về AI phân tích cảm xúc*. InterData. [interdata.vn](https://interdata.vn/blog/sentiment-analysis-la-gi/) | Background reading |
| [30] | Nguyễn Minh Hải. (2025, June 30). *Sentiment Analysis là gì? Giải mã cảm xúc khách hàng để tối ưu hóa chiến lược doanh nghiệp*. VNPT AI. [vnptai.io](https://vnptai.io/vi/blog/detail/sentiment-analysis) | Background reading |
| [31] | FPT.AI. (2024, November 24). *Text Preprocessing – Kỹ thuật tiền xử lý văn bản trong NLP*. [fpt.ai](https://fpt.ai/vi/bai-viet/text-preprocessing/) | Text preprocessing steps |
| [32] | Evotek. (2025, March 20). *Giải Mã Dữ Liệu: Kỹ Thuật Xử Lý Ngôn Ngữ Tiếng Việt (Vietnamese NLP)*. [tuyendung.evotek.vn](https://tuyendung.evotek.vn/giai-ma-du-lieu-ky-thuat-xu-ly-ngon-ngu-tieng-viet-vietnamese-nlp/) | Processing Vietnamese text |

### Libraries

| | Reference | Used for |
|--:|---|---|
| [33] | Pedregosa, F., Varoquaux, G., Gramfort, A., et al. (2011). Scikit-learn: Machine Learning in Python. *Journal of Machine Learning Research*, 12(85), 2825–2830. [jmlr.org](https://jmlr.org/papers/v12/pedregosa11a.html) | TF-IDF, logistic regression, SVM, metrics |
| [34] | Paszke, A., Gross, S., Massa, F., et al. (2019). PyTorch: An Imperative Style, High-Performance Deep Learning Library. *Advances in Neural Information Processing Systems 32*. [arXiv:1912.01703](https://arxiv.org/abs/1912.01703) | Training the neural networks |
| [35] | Wolf, T., Debut, L., Sanh, V., et al. (2020). Transformers: State-of-the-Art Natural Language Processing. *Proceedings of EMNLP 2020: System Demonstrations*, 38–45. [doi:10.18653/v1/2020.emnlp-demos.6](https://doi.org/10.18653/v1/2020.emnlp-demos.6) | Loading and fine-tuning ViSoBERT and PhoBERT |
| [36] | Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). Array programming with NumPy. *Nature*, 585, 357–362. [doi:10.1038/s41586-020-2649-2](https://doi.org/10.1038/s41586-020-2649-2) | Array maths, running the student in Python |
| [37] | McKinney, W. (2010). Data Structures for Statistical Computing in Python. *Proceedings of the 9th Python in Science Conference*, 56–61. [doi:10.25080/Majora-92bf1922-00a](https://doi.org/10.25080/Majora-92bf1922-00a) | Reading and aggregating data |
| [38] | Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. *Nature Methods*, 17, 261–272. [doi:10.1038/s41592-019-0686-2](https://doi.org/10.1038/s41592-019-0686-2) | Rank correlation, sparse matrices |
| [39] | Hunter, J. D. (2007). Matplotlib: A 2D Graphics Environment. *Computing in Science & Engineering*, 9(3), 90–95. [doi:10.1109/MCSE.2007.55](https://doi.org/10.1109/MCSE.2007.55) | Charts and diagrams |
| [40] | Waskom, M. L. (2021). seaborn: statistical data visualization. *Journal of Open Source Software*, 6(60), 3021. [doi:10.21105/joss.03021](https://doi.org/10.21105/joss.03021) | Charts |

Other tools: [google-play-scraper](https://github.com/JoMingyu/google-play-scraper) (collecting reviews), [Gemini API](https://ai.google.dev/gemini-api/docs) (assisted data labelling), [underthesea](https://github.com/undertheseanlp/underthesea) (word segmentation in the first version), [TensorFlow](https://www.tensorflow.org/) (neural networks in the first version), [gensim](https://radimrehurek.com/gensim/) (FastText in the first version), [word_cloud](https://github.com/amueller/word_cloud) (word clouds).

### Data source and fonts

**Reviews.** Vietnamese reviews on Google Play posted from January 2019 to December 2026, collected on 23 December 2026 with language `vi` and country `vn` from the pages of 20 apps: [Duolingo](https://play.google.com/store/apps/details?id=com.duolingo), [Cake](https://play.google.com/store/apps/details?id=me.mycake), [ELSA Speak](https://play.google.com/store/apps/details?id=us.nobarriers.elsa), [Speak](https://play.google.com/store/apps/details?id=com.selabs.speak), [The Coach](https://play.google.com/store/apps/details?id=com.stepup.tofuapp), [MochiVocab](https://play.google.com/store/apps/details?id=com.mochimochi.android.en), [Simpler](https://play.google.com/store/apps/details?id=ru.zengalt.simpler), [EWA](https://play.google.com/store/apps/details?id=com.ewa.ewaapp), [HelloChinese](https://play.google.com/store/apps/details?id=com.hellochinese), [SuperChinese](https://play.google.com/store/apps/details?id=com.superchinese), [HeyJapan](https://play.google.com/store/apps/details?id=com.eup.heyjapan), [Mazii](https://play.google.com/store/apps/details?id=com.mazii.dictionary), [Memrise](https://play.google.com/store/apps/details?id=com.memrise.android.memrisecompanion), [LingoDeer](https://play.google.com/store/apps/details?id=com.lingodeer), [Busuu](https://play.google.com/store/apps/details?id=com.busuu.android.enc), [Mondly](https://play.google.com/store/apps/details?id=com.atistudios.mondly.languages), [Quizlet](https://play.google.com/store/apps/details?id=com.quizlet.quizletandroid), [HelloTalk](https://play.google.com/store/apps/details?id=com.hellotalk), [Monkey Junior](https://play.google.com/store/apps/details?id=com.earlystart.android.monkeyjunior), [Babilala](https://play.google.com/store/apps/details?id=com.edupia.babilala). The labelled set was collected in early 2026 from five of them: ELSA Speak, Duolingo, LingoDeer, Cake and Memrise.

**Web fonts.** [Lexend](https://github.com/googlefonts/lexend) by The Lexend Project Authors (2019) and [Patrick Hand](https://fonts.google.com/specimen/Patrick+Hand) by Patrick Wagesreiter (2010–2012), both under the SIL Open Font License 1.1.

This is a study project, not affiliated with any of the apps.
