# E-Commerce Customer Value & Purchase Prediction

DEPI graduation project on the Brazilian Olist public dataset. The prediction question is repeat purchase: after a customer's first delivered order arrives, will they place another order within 180 days?

The published model is a logistic regression. Its lift over a dummy classifier is small. That is the result, not a broken pipeline. A second notebook tries other models and extra features and does not replace this result.

## Steps

### 1. Data collection and cleaning

Nine Olist tables: customers, orders, items, payments, products, sellers, reviews, and geolocation. The data notebook downloads them, parses dates, translates product categories, and checks keys and missing values. Raw Kaggle files are not committed.

### 2. Exploratory analysis

Orders over time, categories, payments, delivery delay, and reviews. Reviews are described here only. They are not model features, because a review is usually written after delivery, which is after the prediction moment.

### 3. Modeling table and target

One row per `customer_unique_id`, built from the first delivered order.

`repurchase_180d = 1` only when all of the following hold:

- The purchase is on or after 2017-01-01.
- 180 days after delivery are fully observed. Purchases in the extract end on 2018-09-03, so a first delivery after 2018-03-07 is removed.
- A later order exists, is not canceled or unavailable, was purchased after delivery, and falls inside 180 days.

An order placed before the first delivery is not a positive. Those 591 customers are removed, because that second order is already known when the model would be asked.

The table has 52,350 customers, 941 positives, and a positive rate of 1.80%. It is saved as `ml_df.csv`.

Features come only from that first order: order value, freight and freight ratio, item count, category count, main category, payment value, installments, payment count, payment type, customer state, approval delay, carrier latency, late delivery, estimated delivery window, and purchase month, weekday, and hour.

### 4. Main model (`ML after editing .ipynb`)

Rows are sorted by delivery date and cut 70% / 15% / 15%. Random k-fold is not used, because it would train on later customers.

| Slice | Rows | Positive rate | Delivery window |
|---|---:|---:|---|
| Train | 36,645 | 1.87% | 2017-01-12 to 2017-12-19 |
| Validation | 7,852 | 1.67% | 2017-12-19 to 2018-01-26 |
| Test | 7,853 | 1.57% | 2018-01-26 to 2018-03-07 |

Preprocessing is inside a `Pipeline` and is fit on training rows only. Numeric columns use a median imputer. Logistic regression also standardizes them. Categorical columns use the most frequent value and one-hot encoding.

What was added after the first version, and why:

1. **Time-series cross-validation on the training period only.** Four forward folds. One validation average was not enough to claim logistic regression differs from a dummy classifier. Logistic regression beat the dummy on every fold. The mean PR-AUC gap is 0.0025 and the standard deviation of that gap is 0.0017. The direction is stable. The size is small. Histogram gradient boosting was not stable: its fold standard deviation was 0.0054, and one fold fell below the dummy.
2. **Grid search, also on the training folds only.** Logistic `C` was searched over 0.01, 0.1, 1, and 10. The default `C=1` had not been tuned. The best value is `C=0.1`, with mean PR-AUC 0.0220 against 0.0217 for `C=1`. The difference, 0.0003, is smaller than the fold standard deviation, about 0.002. Histogram gradient boosting was searched over depth 3 or 4, learning rate 0.05 or 0.1, and 100 or 200 iterations. Its best mean was 0.0258 with a standard deviation of 0.0081, so the gain is not distinguishable from noise.
3. **The tuned models were compared on the validation slice, not on their cross-validation means.** `GridSearchCV.best_estimator_` is used. Tuned histogram gradient boosting scored validation PR-AUC 0.0190. Tuned logistic regression scored 0.0188. The gap is 0.0002, below the 0.005 selection rule, so logistic regression stays the published model. It is the simpler model, and its cross-validation spread is smaller.
4. **The test slice was scored once, after that choice.** The test set was not used to pick `C` or to pick the model family.

Published test result, logistic regression with `C=0.1`:

| PR-AUC | ROC-AUC | Precision in the top 10% | Test base rate |
|---:|---:|---:|---:|
| 0.0195 | 0.5713 | 0.0191 | 0.0157 |

The untuned logistic regression (`C=1`), scored before this selection step, was PR-AUC 0.0191, ROC-AUC 0.5689, and precision@10% 0.0204. Tuning did not materially change performance.

`repurchase_predictions_test.csv` contains the 7,853 test customers only. `model_score` is a ranking score, not a probability: `class_weight="balanced"` pushes scores up even though fewer than 2% of customers return. `score_decile` 10 is the highest score.

The metrics are PR-AUC, ROC-AUC, and precision@10%. Accuracy and F1 at a 0.5 cutoff are not used.

### 5. Experiments (`ML_Experiments.ipynb`)

This file does not replace `ML.ipynb` and does not rescore the published test set. It asks two questions on the validation slice, with the same 70/15/15 cut.

Columns such as "orders in the last 30, 90, or 180 days" are not features. Each row is the customer's first delivered order, so there is no earlier order to count, and any later order is the label.

What was tried:

- The original features, then seven transforms of that same first order: log of revenue, freight, and payment value, revenue per item, weekend flag, installments of 3 or more, and late delivery times carrier latency.
- Dummy, logistic regression, histogram gradient boosting, a depth-limited random forest, and XGBoost.
- A second time-series cross-validation with a 180-day purge, so a training label is not still open when the fold's validation period starts. Folds 1 and 2 had no training rows left after the purge and were skipped.

Validation PR-AUC, one forward slice, 131 positives:

| Model | PR-AUC | 5–95% interval |
|---|---:|---|
| Dummy | 0.0167 | 0.014–0.019 |
| Logistic regression | 0.0184 | 0.015–0.022 |
| Histogram gradient boosting | 0.0186 | 0.015–0.023 |
| Random forest | 0.0204 | 0.017–0.027 |
| XGBoost | 0.0207 | 0.016–0.033 |
| Logistic + 7 features | 0.0182 | 0.015–0.022 |
| Histogram gradient boosting + 7 features | 0.0193 | 0.016–0.025 |
| Random forest + 7 features | 0.0232 | 0.018–0.036 |
| XGBoost + 7 features | 0.0200 | 0.016–0.026 |

The largest gain over logistic regression is 0.0048, and that interval starts at 0.0183, which is the logistic score. In the purged cross-validation, the only fold with enough training positives (127) still favors logistic regression. An XGBoost score of 0.0261 appears in one fold only, and its precision@10% in that fold is 0.0123, below that fold's base rate of 0.0151. None of these runs replaces the published model.

### 6. Dashboard

Streamlit reads the test-score file and shows the score and the decile. Decile 10 is the highest score.

## How to run the dashboard

1. Install the required dependencies:

    py -m pip install -r requirements.txt

2. Run the Streamlit app:

    py -m streamlit run app.py

3. Open the local URL displayed in the terminal (usually http://localhost:8501).

## Limitations

- Training labels look 180 days forward, so they overlap the validation and test calendar. The features do not: those customers are not in the training matrix. A 180-day gap was not used in the published split because only 941 positives exist. The Experiments ML notebook shows what that gap does: the early folds disappear.
- Category coefficients are not effects against a dropped reference level. Compare common categories with each other.
- `payment_value` and `order_revenue` describe the same order, so their coefficients can point in opposite directions. `late_delivery` has a coefficient near zero.
