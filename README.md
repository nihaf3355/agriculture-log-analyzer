# Enterprise Log Analysis for Agriculture Systems

An intelligent log monitoring and analytics platform for smart farming environments, built with Python and Gradio.

## Features
- Multi-format log ingestion (TXT, LOG, CSV)
- Smart regex parsing into structured DataFrames
- Automatic severity scoring and critical event detection
- Enterprise-grade KPIs: error rate, peak failure hour, zone/device breakdown
- Root cause suggestions for common agriculture system faults
- Interactive dashboard with Overview, Analytics, Log Explorer, Alerts, and Reports tabs
- Real-time alert engine with configurable thresholds
- Exports: CSV, Excel, PDF summary
- Optional anomaly detection ready (scikit-learn available)

## Tech Stack
- Python 3.10+
- Pandas, NumPy
- Matplotlib
- Gradio (Blocks)
- Regex
- ReportLab (PDF)
- OpenPyXL (Excel)

## Installation
```bash

cd agriculture_log_analyzer
pip install -r requirements.txt
```

## Generating Sample Data
To test the application, you can generate a realistic sample log dataset containing over 5000 rows. Run the following command:
```bash
python generate_sample_logs.py
```
This will create a `data/sample_logs.txt` file which the application will automatically load on startup.

## Usage
Run the main Gradio application:
```bash
python app.py
```
The application will start on a local server. Open your browser and navigate to the provided local URL (usually `http://127.0.0.1:7860`).

### Dashboard Tabs:
1. **Overview**: Displays system health at a glance with KPIs (total logs, error/warning rates, unique devices, peak failure hours, etc.).
2. **Analytics**: Visualizes data through charts like error trends, log level distribution, hourly/zone-wise failures, and top issues.
3. **Log Explorer**: Allows you to filter logs by date, level, zone, device, and keywords. You can also generate root cause insights for log messages.
4. **Alerts**: Real-time view of active critical and warning alerts detected in the logs.
5. **Reports**: Export the filtered and analyzed data into CSV, Excel, or a comprehensive PDF summary report.

## Project Structure
- `app.py`: Main Gradio application.
- `generate_sample_logs.py`: Script to generate sample log data.
- `requirements.txt`: Python dependencies.
- `modules/`: Contains backend logic for parsing (`parser.py`), analyzing (`analyzer.py`), alerting (`alerts.py`), insights (`insights.py`), reporting (`reports.py`), and utilities (`utils.py`).
- `assets/`: UI assets like custom CSS styles (`styles.css`).
- `data/`: Directory for log files (generated or uploaded).
- `outputs/`: Directory for exported reports (`outputs/exports/` for CSV/Excel, `outputs/reports/` for PDF).