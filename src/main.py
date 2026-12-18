def main():
    configure_logging()
    start_time = datetime.now()

    try:
        # 1. Extract
        df = extract_data()
        profile_data(df)

        # 2. Transform
        transform_data()

        # 3. Normalize
        normalize_data()

        # 4. Quality
        run_quality_checks()

        # 5. Load
        load_data()

        # 6. Reports
        generate_reports()

        elapsed = datetime.now() - start_time

    except Exception:
        logging.exception("PIPELINE FAILED")
        raise

    finally:
        engine.dispose()
