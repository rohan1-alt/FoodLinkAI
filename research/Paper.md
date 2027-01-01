# How much bread can a bakery promise before closing?

**FoodLinkAI · A retrospective study of pooled sales reserves for food rescue**

## Abstract

When a bakery waits until closing to announce surplus, a charity has little time to arrange transport. An early promise creates a different risk. Customers may buy the food before the volunteer arrives. We study whether a donor can reduce this uncertainty by offering an interchangeable basket of breads. We forecast recorded evening sales on 600 trading dates and replay pickup decisions under three assumed inventory levels. On the last 120 dates, gradient boosting reduced mean absolute error from 18.31 to 11.68 loaves relative to a weekday median. At an assumed stock of 80 loaves, calibrating the sum of three item forecasts jointly produced 56 eligible dates compared with 21 when reserves were calibrated separately. Neither policy overpromised on those eligible dates in the simulation. These results motivate a prospective study of real pickup commitments.

## 1. Research question and prior work

Previous studies estimate surplus supply from donor histories [1] and predict whether volunteers will claim posted rescues [2]. We study a decision earlier in that process. At 16:00, how many loaves could a donor provisionally set aside when a recipient accepts any mix of three named products? We test whether a shared reserve increases the number of offers large enough for a trip. The proposed contribution is a specific decision protocol and controlled comparison. The underlying forecasting and calibration techniques are established [3].

## 2. Observations and evaluation design

The French Bakery Daily Sales dataset [4] contains 234,005 transaction lines. We used the public CSV mirror [5]. We retained positive quantities of TRADITIONAL BAGUETTE, BAGUETTE and BANETTE, excluding refunds from the gross-sales target. For each date with any transaction in the full file we counted units before 16:00 and from 16:00 onward in local recorded time. An absent product on a recorded day contributes zero. Entirely missing dates were omitted. No transaction IDs, prices or post-cutoff features enter the predictors.

We fitted models on 360 dates from 2 January 2021 through 25 January 2022. The following 120 dates through 31 May supplied calibration residuals. The last 120 dates, 1 June through 30 September 2022, supplied test outcomes. Features were weekday, Sunday indicator, sine and cosine of day of year, three morning counts and their sum. The forest used 200 trees and at least five observations per leaf. Gradient boosting used Huber loss and depth-two trees. The baseline used training medians by weekday. The analysis is exploratory and uses a single chronological split.

## 3. Decision protocol

Let f be the forecast and y be observed evening sales. We rank the 120 signed calibration errors y − f in ascending order and use the 115th as a buffer for a nominal 95% upper bound. The reserve R is the nonnegative ceiling of f plus that buffer. Temporal dependence and seasonal drift can invalidate exchangeability, so coverage is measured empirically. The calculation is a one-sided residual adjustment, distinct from fitting conditional quantiles.

For stock S, the provisional offer is max(0, S − R). At least ten loaves must be available for a proposed trip. The interface also displays the additional quantity implied by rounding the point forecast, subject to a closing recount. Only the donor can post the final weighed quantity. The planner never certifies suitability or commits a volunteer.

<!-- page -->

## 4. Forecast quality

| Estimator | MAE in loaves | R² | Reserve coverage | Mean reserve |
|:--|--:|--:|--:|--:|
| Weekday median | 18.31 | 0.137 | 94/120 | 56.58 |
| Gradient boosting | **11.68** | **0.659** | 110/120 | 63.88 |
| Random forest | 12.58 | 0.557 | **117/120** | 72.18 |

The forest reduced MAE by 5.73 loaves relative to the weekday baseline. A paired moving-block bootstrap using seven consecutive observed dates and 5,000 resamples gave an exploratory 95% interval of −10.63 to −2.04 loaves for the signed difference. Gradient boosting had the smallest point error. The demo uses the forest for its more conservative reserve. This choice was informed by these results and needs independent confirmation.

A secondary classifier identified any evening sale on 115 of 120 dates (95.83% accuracy, 92.35% macro F1, 88.64% balanced accuracy). It correctly identified all 98 positive dates and 17 of 22 zero dates. A weekday majority rule tied it. Every recorded Sunday had zero evening sales. For the harder exploratory threshold of at least 40 loaves, forest accuracy was 73.33% against 45.00% for the weekday rule. The first classification score largely reflects trading schedules.

## 5. Controlled replay at 80 loaves

| Policy | Eligible dates | Short dates | Offered units | Covered units |
|:--|--:|--:|--:|--:|
| Rounded forest forecast | 104 | 45 | 4,452 | 3,911 |
| Weekday reserve | 120 | 26 | 2,810 | 2,434 |
| Boosting reserve | 81 | 6 | 2,157 | 2,097 |
| Separate item reserves | 21 | 0 | 711 | 711 |
| Jointly calibrated item sum | **56** | **0** | **1,506** | **1,506** |
| Direct pooled forest | 55 | 0 | 1,476 | 1,476 |

We define available units as max(0, S − y). A short date has fewer available units than offered. Covered units sum the smaller of these quantities over eligible dates. Comparing separate reserves with a jointly calibrated sum holds the three fitted forests constant. Joint calibration reduced the average reserve from 83.03 to 71.41, while all-date coverage fell from 99.17% to 96.67%. At 40 assumed loaves the two policies yielded 0 and 15 eligible dates. At 60 both yielded 17. Pooling did not always create extra trips. The direct pooled forest in the interface is a separate, simpler model.

## 6. Limits and field validation

Sales can be limited by stockouts or opening hours. The replay assumes fixed stock, substitutable breads and no replenishment. Some observed sales exceed the assumed stock, so this is an arithmetic stress test. No waste, collection, beneficiary, or emissions outcomes were observed. A useful next study would record inventory, closing counts, restrictions and verified handoffs at independent bakeries. After a silent trial, compare the policies by randomized donor-week, tracking short trips, accepted kilograms, lost sales and volunteer travel. Publish null results and site-level failures.

## References

[1] [Estimating surplus food supply for food rescue and delivery operations](https://doi.org/10.1016/j.seps.2016.09.004). Socio-Economic Planning Sciences 57, 73–83 (2017).  
[2] Shi et al. [Improving Efficiency of Volunteer-Based Food Rescue Operations](https://doi.org/10.1609/aaai.v34i08.7051). AAAI (2020).  
[3] Romano, Patterson and Candès. [Conformalized Quantile Regression](https://arxiv.org/abs/1905.03222). NeurIPS (2019).  
[4] M. Gimbert. [French Bakery Daily Sales](https://www.kaggle.com/datasets/matthieugimbert/french-bakery-daily-sales). Kaggle.  
[5] Juli27co. [CSV mirror](https://github.com/Juli27co/French-bakery-daily-sales/tree/9299936d6a78b4c1d4ec75f8465085a704c329ad).
