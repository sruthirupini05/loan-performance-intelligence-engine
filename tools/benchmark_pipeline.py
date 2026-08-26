import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import time
import psutil
import argparse
import pandas as pd
import numpy as np
from backend.app.pipelines.ingestion import DataIngestionPipeline
from backend.app.pipelines.profiling import DataProfiler
from backend.app.pipelines.cleaning import DataCleaningPipeline
from backend.app.ml.features import FeatureEngineer
from backend.app.ml.trainer import ModelTrainer
from backend.app.ml.temporal_split import TemporalSplitter
from backend.app.anomaly.detector import AnomalyDetector
from tools.generate_synthetic_loans import generate_synthetic_loans

def run_benchmark(n_rows: int = 10000):
    process = psutil.Process(os.getpid())
    print(f"\n==================================================")
    print(f"BENCHMARKING PIPELINE SCALABILITY — {n_rows:,} ROWS")
    print(f"==================================================")
    
    t0 = time.time()
    df_raw = generate_synthetic_loans(n_rows=n_rows, seed=42)
    t_gen = time.time() - t0
    print(f"1. Synthetic Data Generation:  {t_gen:.2f}s ({n_rows / max(t_gen, 1e-4):,.0f} rows/s)")
    
    t0 = time.time()
    profiler = DataProfiler()
    profile = profiler.profile(df_raw, dataset_id=f"bench-{n_rows}", dataset_name=f"Benchmark {n_rows}")
    t_prof = time.time() - t0
    print(f"2. Automated Data Profiling:   {t_prof:.2f}s ({n_rows / max(t_prof, 1e-4):,.0f} rows/s)")
    print(f"   -> Data Quality Score:      {profile.data_quality_score.overall_score}/100")
    
    t0 = time.time()
    cleaner = DataCleaningPipeline()
    df_clean, audit_log = cleaner.clean(df_raw)
    t_clean = time.time() - t0
    print(f"3. Data Cleaning & Leakage:    {t_clean:.2f}s ({n_rows / max(t_clean, 1e-4):,.0f} rows/s)")
    
    t0 = time.time()
    splitter = TemporalSplitter()
    df_train, df_val, df_test, split_meta = splitter.split(df_clean)
    t_split = time.time() - t0
    print(f"4. Time-Aware Split (70/15/15):{t_split:.2f}s")
    
    t0 = time.time()
    fe = FeatureEngineer()
    X_train, f_names = fe.fit_transform(df_train)
    X_val = fe.transform(df_val)
    X_test = fe.transform(df_test)
    t_fe = time.time() - t0
    print(f"5. Feature Engineering:        {t_fe:.2f}s ({len(df_clean) / max(t_fe, 1e-4):,.0f} rows/s)")
    print(f"   -> Features Engineered:     {len(f_names)}")
    
    t0 = time.time()
    trainer = ModelTrainer()
    results = trainer.train_all_models(
        X_train, df_train["loan_performance"].values.astype(int),
        X_val, df_val["loan_performance"].values.astype(int),
        X_test, df_test["loan_performance"].values.astype(int),
        f_names
    )
    t_train = time.time() - t0
    print(f"6. ML Training (LR + RF + XGB):{t_train:.2f}s")
    xgb_metrics = results["XGBoost"]["metrics"]
    print(f"   -> XGBoost ROC-AUC:         {xgb_metrics['roc_auc']}")
    print(f"   -> XGBoost PR-AUC:          {xgb_metrics['pr_auc']}")
    print(f"   -> Calibrated Brier Score:  {xgb_metrics['brier_score_calibrated']}")
    print(f"   -> ECE Calibration Error:   {xgb_metrics['expected_calibration_error']}")
    
    t0 = time.time()
    anom = AnomalyDetector(contamination=0.05)
    anom.fit(X_train)
    scores, flags, _ = anom.score_and_flag(X_test, f_names)
    t_anom = time.time() - t0
    print(f"7. Anomaly Detection (IF+LOF): {t_anom:.2f}s ({len(X_test) / max(t_anom, 1e-4):,.0f} rows/s)")
    
    total_time = t_gen + t_prof + t_clean + t_split + t_fe + t_train + t_anom
    mem_mb = process.memory_info().rss / (1024 * 1024)
    print(f"--------------------------------------------------")
    print(f"TOTAL END-TO-END PIPELINE:     {total_time:.2f}s")
    print(f"THROUGHPUT:                    {n_rows / max(total_time, 1e-4):,.0f} rows/second")
    print(f"PEAK MEMORY USAGE:             {mem_mb:.1f} MB")
    print(f"==================================================\n")
    
    return {
        "rows": n_rows,
        "total_time_s": round(total_time, 2),
        "throughput_rows_per_s": round(n_rows / max(total_time, 1e-4), 0),
        "peak_memory_mb": round(mem_mb, 1),
        "xgb_roc_auc": xgb_metrics["roc_auc"],
        "calibrated_brier_score": xgb_metrics["brier_score_calibrated"],
        "quality_score": profile.data_quality_score.overall_score
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=10000)
    args = parser.parse_args()
    run_benchmark(args.rows)
