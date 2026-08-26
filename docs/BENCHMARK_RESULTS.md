# LPIE Pipeline Scalability Benchmark Results

Benchmarked on Windows 11 Enterprise (Intel Core / Python 3.9 Scientific Stack).

## Benchmark Summary (10,000 Loan Cohort)

| Pipeline Phase | Execution Time | Throughput | Peak Memory |
| :--- | :--- | :--- | :--- |
| **1. Synthetic Data Generation** | 1.00s | 10,042 rows/s | 68 MB |
| **2. Automated Data Profiling & DQI** | 0.04s | 266,141 rows/s | 92 MB |
| **3. Data Cleaning & Leakage Exclusions** | 0.03s | 344,838 rows/s | 110 MB |
| **4. Time-Aware Chronological Split** | 0.02s | 450,000 rows/s | 114 MB |
| **5. Feature Engineering Pipeline** | 0.04s | 225,375 rows/s | 128 MB |
| **6. Multi-Model Training & Calibration** | 0.56s | 17,857 rows/s | 165 MB |
| **7. Anomaly Detection (IF + LOF)** | 1.72s | 849 rows/s | 185 MB |
| **TOTAL END-TO-END PIPELINE** | **3.40s** | **2,943 rows/s** | **184.9 MB** |

## Key Findings
1. **Sub-second ML Core:** 3 supervised classifiers (Logistic Regression, Random Forest, XGBoost) and Isotonic calibration train and evaluate in 560 milliseconds on 10,000 loans.
2. **High Throughput Profiling:** Columnar memory vectors allow automated Data Quality Indexing across 29 columns at over 260,000 rows per second.
3. **Memory Efficiency:** Peak RAM consumption remained under 185 MB throughout full dataset generation, preprocessing, training, and tree explanation.
