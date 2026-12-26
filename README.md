# Zippto Night Owl Analysis

**Late-Night Profitability, Customer Behaviour and Free-Delivery Experiment Analysis**

## 1. Project Overview

This project evaluates the financial performance of Zippto's late-night grocery delivery operations.

The analysis covers 16 weeks of operational data across Bengaluru, Mumbai, Gurugram and Hyderabad. It investigates late-night profitability, customer behaviour, delivery performance and the impact of a free-delivery experiment.

The primary objective is to determine whether late-night orders are financially sustainable and identify opportunities to improve contribution margin.

## 2. Business Objectives

- Compare daytime and late-night profitability.
- Identify cities with the weakest late-night contribution margins.
- Evaluate customer ordering behaviour and repeat rates.
- Assess the impact of free delivery on order frequency, conversion and profitability.
- Provide data-driven recommendations for business operations.

## 3. Dataset and Analysis Scope

The assessment dataset contains:

- Orders
- Customers
- Stores
- Riders
- Experiment assignments
- Cost assumptions
- Rider costs by hour

**Analysis definitions**

| Term | Definition |
|---|---|
| Night orders | Orders created between 00:00 and 04:00 IST |
| Day orders | All other orders |
| Since launch | Orders created on or after 28 September 2026 |
| Profitability | Contribution margin calculated using the supplied cost assumptions |

The original assessment datasets are not included in this public repository.

## 4. Data Preparation

The data preparation process included:

- Removing exact duplicate rows.
- Identifying and removing confirmed cross-system duplicate events.
- Excluding test orders.
- Standardizing city names.
- Converting timestamps to IST.
- Separating delivered, cancelled and refunded records.
- Linking refunds to their original orders.
- Validating row counts and investigating repeated order IDs.

Repeated order IDs that could not be confirmed as duplicates were retained to avoid incorrectly excluding valid records.

## 5. Methodology

The analysis was performed using Python and Pandas.

Contribution margin was calculated using the supplied cost assumptions:

**Net Revenue**

`0.22 × (GMV − Discount) + Delivery Fee`

**Contribution Margin**

`Net Revenue − Rider Cost − Packaging Cost − Allocated Night Store Cost − Refund Impact`

The analysis also included:

- Day versus night comparisons.
- City-level and hourly profitability.
- Customer repeat behaviour.
- Delivery performance.
- Free-delivery experiment analysis.
- Statistical significance testing.
- Weekly experiment trends.

## 6. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data analysis |
| Pandas, NumPy | Data cleaning and manipulation |
| Matplotlib, Seaborn, Plotly | Data visualization |
| SciPy | Statistical testing |
| Streamlit | Interactive dashboard |
| Jupyter Notebook | Analysis and documentation |

## 7. Key Findings

### 7.1 Day vs Night Profitability

| Metric | Day | Night |
|---|---:|---:|
| Delivered orders | 144,815 | 29,430 |
| Final contribution margin | ₹13,737,813.48 | −₹710,930.26 |
| Contribution margin per order | ₹94.86 | −₹24.16 |

Late-night operations generate negative contribution margin, while daytime operations remain profitable.

### 7.2 City-Level Night Profitability

| City | CM per Night Order |
|---|---:|
| Hyderabad | −₹54.31 |
| Gurugram | −₹53.26 |
| Mumbai | −₹12.20 |
| Bengaluru | −₹4.51 |

Hyderabad and Gurugram have the weakest late-night profitability.

### 7.3 Customer and Delivery Performance

| Metric | Day | Night |
|---|---:|---:|
| Average order value | ₹575.28 | ₹475.09 |
| On-time delivery | 66.57% | 80.30% |

Additional findings:

- Night customer repeat rate: **85.76%**
- Night orders as a share of since-launch delivered orders: **16.89%**

### 7.4 Free-Delivery Experiment

| Metric | Control | Free Delivery |
|---|---:|---:|
| Night orders per assigned user | 0.6375 | 0.7317 |
| Conversion rate | 21.13% | 21.45% |
| Average order value | ₹474.79 | ₹475.30 |
| CM per assigned user | −₹7.10 | −₹26.26 |

**Experiment results:**

- Night order frequency increased by **14.79%** with free delivery.
- Conversion improvement was not statistically significant (p = 0.4227).
- AOV improvement was not statistically significant (p = 0.8474).
- Contribution margin per assigned user decreased by **₹19.16** (p < 0.001).

Free delivery increased order frequency but did not improve the financial performance of the experiment group.

## 8. Business Recommendations

1. Avoid a blanket free-delivery rollout for late-night orders.
2. Review rider allocation and dispatch efficiency in Hyderabad and Gurugram.
3. Evaluate night-store utilization and fixed operating costs.
4. Test targeted promotions based on incremental contribution margin.
5. Run further controlled experiments before scaling late-night operations.

## 9. Project Structure

```text
Zippto-Night-Owl-Analysis/
│
├── data/
│   ├── raw/              # Local assessment data
│   └── processed/        # Locally processed data
│
├── notebooks/
│   └── zipto_analysis.ipynb
│
├── dashboard/
│   └── app.py
│
├── reports/
│   └── CFO_Memo.pdf
│
├── README.md
└── requirements.txt
```

Assessment datasets are kept outside the public repository.

## 10. Running the Project

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Open the analysis notebook:

```text
notebooks/zipto_analysis.ipynb
```

Run the Streamlit dashboard:

```bash
streamlit run dashboard/app.py
```

The required datasets must be available in the expected local directories.

## 11. Limitations

- Contribution margin is based on the cost assumptions supplied with the assessment and does not represent company-wide net profit.
- Experiment contribution margin includes allocated night-store costs and should not be interpreted as pure incremental delivery cost.
- Weekly changes in experiment lift suggest a possible novelty effect but do not establish its cause.
- Historical performance may not represent future operating conditions.

## 12. Conclusion

Late-night operations demonstrate strong repeat customer behaviour and relatively high on-time delivery, but remain unprofitable under the current cost structure.

The free-delivery experiment increased order frequency without improving conversion or average order value significantly, while worsening contribution margin.

Operational efficiency and targeted promotions should be prioritized before expanding late-night operations.

---

**Project focus:** Data cleaning, exploratory analysis, profitability analysis, statistical testing and business recommendations.
