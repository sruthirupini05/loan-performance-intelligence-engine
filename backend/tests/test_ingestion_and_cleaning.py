from backend.app.pipelines.ingestion import DataIngestionPipeline
from backend.app.pipelines.cleaning import DataCleaningPipeline
from backend.app.pipelines.profiling import DataProfiler

def test_profiling_and_quality_score(sample_raw_df):
    profiler = DataProfiler()
    profile = profiler.profile(sample_raw_df, dataset_id="ds-test", dataset_name="Test DS")
    
    assert profile.row_count == 4
    assert profile.duplicate_loan_ids == 1
    assert profile.data_quality_score.overall_score > 0.0
    assert any(a.severity == "CRITICAL" for a in profile.alerts)

def test_cleaning_and_leakage_removal(sample_raw_df):
    cleaner = DataCleaningPipeline()
    df_clean, audit = cleaner.clean(sample_raw_df)
    
    assert len(df_clean) == 3  # Deduplicated
    assert "total_pymnt" not in df_clean.columns  # Leakage removed
    assert df_clean["annual_inc"].dtype in ["float64", "int64"]
    assert df_clean["int_rate"].dtype in ["float64", "int64"]
    assert df_clean["dti"].max() <= 100.0
