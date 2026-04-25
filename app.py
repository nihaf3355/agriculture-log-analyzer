"""
Enterprise Log Analysis for Agriculture Systems – Main Gradio Application
"""
import gradio as gr
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
from datetime import datetime, timedelta

from modules.parser import parse_logs, read_file
from modules.analyzer import (
    compute_kpis, get_error_trend, get_level_distribution,
    top_issues, hourly_failures, zone_failures, device_failures, daily_trend
)
from modules.alerts import check_alerts, alert_summary
from modules.insights import get_insight
from modules.reports import export_csv, export_excel, export_pdf_summary

# ─── Global state (in-memory, for a single session) ───
current_df = pd.DataFrame()
current_alerts = []

def load_data(files):
    """Ingest one or more files, parse, and update global state."""
    global current_df, current_alerts
    all_dfs = []
    if files is None:
        return "No files uploaded.", pd.DataFrame()
    for file in files:
        try:
            content = read_file(file.name)
        except Exception as e:
            return f"Error reading {file.name}: {e}", pd.DataFrame()
        df = parse_logs(content)
        if not df.empty:
            all_dfs.append(df)
    if not all_dfs:
        return "No valid log entries found.", pd.DataFrame()
    current_df = pd.concat(all_dfs, ignore_index=True)
    current_df.sort_values("timestamp", inplace=True)
    current_alerts = check_alerts(current_df)
    return f"Loaded {len(current_df)} log entries.", current_df.head(1000)

# ─── Overview KPI rendering ───
def overview_kpis():
    if current_df.empty:
        return "No data loaded. Please upload logs."
    kpis = compute_kpis(current_df)
    html = f"""
    <div style="display: flex; gap: 20px; flex-wrap: wrap;">
        <div class="kpi-card"><div class="kpi-value">{kpis['total_logs']}</div><div class="kpi-label">Total Logs</div></div>
        <div class="kpi-card"><div class="kpi-value" style="color:#f44336;">{kpis['errors']}</div><div class="kpi-label">Errors</div></div>
        <div class="kpi-card"><div class="kpi-value" style="color:#ff9800;">{kpis['warnings']}</div><div class="kpi-label">Warnings</div></div>
        <div class="kpi-card"><div class="kpi-value" style="color:#9c27b0;">{kpis['critical']}</div><div class="kpi-label">Critical</div></div>
    </div>
    <div style="margin-top:20px;">
        <b>Error Rate:</b> {kpis['error_rate']}% &nbsp; | &nbsp;
        <b>Warning Rate:</b> {kpis['warning_rate']}% &nbsp; | &nbsp;
        <b>Unique Devices:</b> {kpis['unique_devices']}
        <br><b>Most Common Issue:</b> {kpis['most_common_issue']} &nbsp; | &nbsp;
        <b>Peak Failure Hour:</b> {kpis['peak_failure_hour']} &nbsp; | &nbsp;
        <b>Avg Daily Issues:</b> {kpis['avg_daily_issues']}
    </div>
    """
    return html

# ─── Charts ───
def create_error_trend_plot():
    if current_df.empty:
        return None
    trend = get_error_trend(current_df)
    if trend.empty:
        return None
    fig, ax = plt.subplots()
    ax.plot(trend["date"], trend["error_count"], marker="o", color="red")
    ax.set_title("Error Trend (Daily)")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    return fig

def create_level_pie():
    if current_df.empty:
        return None
    dist = get_level_distribution(current_df)
    fig, ax = plt.subplots()
    ax.pie(dist["count"], labels=dist["level"], autopct="%1.1f%%", startangle=90,
           colors=["#4CAF50", "#FF9800", "#F44336", "#9C27B0"])
    ax.set_title("Log Level Distribution")
    return fig

def create_top_issues_bar():
    if current_df.empty:
        return None
    issues = top_issues(current_df, 8)
    if issues.empty:
        return None
    fig, ax = plt.subplots()
    ax.barh(issues["message"], issues["count"], color="#ff7043")
    ax.set_xlabel("Count")
    ax.set_title("Top Issues (ERROR/CRITICAL)")
    ax.invert_yaxis()
    fig.tight_layout()
    return fig

def create_hourly_failures_plot():
    if current_df.empty:
        return None
    hourly = hourly_failures(current_df)
    if hourly.empty:
        return None
    fig, ax = plt.subplots()
    ax.bar(hourly["hour"], hourly["count"], color="#ab47bc")
    ax.set_xlabel("Hour of Day")
    ax.set_title("Failures by Hour")
    return fig

def create_zone_failures_plot():
    if current_df.empty:
        return None
    zone = zone_failures(current_df)
    if zone.empty:
        return None
    fig, ax = plt.subplots()
    ax.barh(zone["zone"], zone["count"], color="#29b6f6")
    ax.set_xlabel("Count")
    ax.set_title("Failures by Zone")
    ax.invert_yaxis()
    return fig

def create_device_failures_plot():
    if current_df.empty:
        return None
    dev = device_failures(current_df)
    if dev.empty:
        return None
    fig, ax = plt.subplots()
    ax.barh(dev["device"], dev["count"], color="#66bb6a")
    ax.set_xlabel("Count")
    ax.set_title("Failures by Device")
    ax.invert_yaxis()
    return fig

def create_daily_trend_plot():
    if current_df.empty:
        return None
    daily = daily_trend(current_df)
    if daily.empty:
        return None
    fig, ax = plt.subplots()
    ax.plot(daily["date"], daily["log_count"], marker="s", color="#42a5f5")
    ax.set_title("Daily Log Volume")
    ax.tick_params(axis="x", rotation=45)
    return fig

# ─── Log explorer with filters ───
def filter_logs(date_from, date_to, level, zone, device, keyword):
    if current_df.empty:
        return pd.DataFrame()
    df = current_df.copy()
    if date_from:
        df = df[df["date"] >= pd.to_datetime(date_from).date()]
    if date_to:
        df = df[df["date"] <= pd.to_datetime(date_to).date()]
    if level and level != "All":
        df = df[df["level"] == level]
    if zone:
        df = df[df["zone"].str.contains(zone, case=False, na=False)]
    if device:
        df = df[df["device"].str.contains(device, case=False, na=False)]
    if keyword:
        df = df[df["message"].str.contains(keyword, case=False, na=False)]
    return df.head(1000)  # limit rows for performance

def add_insight_column(df):
    if df.empty:
        return df
    df = df.copy()
    df["Possible Root Cause"] = df["message"].apply(get_insight)
    return df

# ─── Alerts ───
def get_alerts_display():
    if not current_alerts:
        return "<div style='color:green;'>✅ No active alerts.</div>"
    html = ""
    for alert in current_alerts:
        color = "#c62828" if alert["severity"] == "critical" else "#f57c00"
        html += f"<div class='alert-banner' style='background-color:{color};'>{alert['message']}</div>"
    return html

# ─── Reports ───
def generate_csv():
    if current_df.empty:
        return None
    path = "outputs/exports/log_export.csv"
    os.makedirs("outputs/exports", exist_ok=True)
    export_csv(current_df, path)
    return path

def generate_excel():
    if current_df.empty:
        return None
    path = "outputs/exports/log_export.xlsx"
    os.makedirs("outputs/exports", exist_ok=True)
    export_excel(current_df, path)
    return path

def generate_pdf():
    if current_df.empty:
        return None
    kpis = compute_kpis(current_df)
    path = "outputs/reports/summary_report.pdf"
    os.makedirs("outputs/reports", exist_ok=True)
    export_pdf_summary(kpis, path)
    return path

# ─── Unified Update Function ───
def handle_upload(files):
    status, df_preview = load_data(files)
    # Generate all updated visual components
    kpi = overview_kpis()
    p1 = create_error_trend_plot()
    p2 = create_level_pie()
    p3 = create_top_issues_bar()
    p4 = create_hourly_failures_plot()
    p5 = create_zone_failures_plot()
    p6 = create_device_failures_plot()
    p7 = create_daily_trend_plot()
    alert = get_alerts_display()
    
    return status, df_preview, kpi, p1, p2, p3, p4, p5, p6, p7, alert

# ─── Build Gradio UI ───
with gr.Blocks(css="assets/styles.css", title="Agriculture Log Analyzer") as demo:
    gr.Markdown("# 🚜 Enterprise Log Analysis for Agriculture Systems")

    with gr.Tabs():
        # Tab 1: Overview
        with gr.TabItem("📊 Overview"):
            gr.Markdown("## System Health at a Glance")
            kpi_html = gr.HTML(label="KPIs")
            load_btn = gr.Button("Refresh KPIs")
            load_btn.click(fn=overview_kpis, outputs=kpi_html)

        # Tab 2: Analytics
        with gr.TabItem("📈 Analytics"):
            with gr.Row():
                plot_error_trend = gr.Plot(label="Error Trend")
                plot_level_pie = gr.Plot(label="Log Level Distribution")
            with gr.Row():
                plot_top_issues = gr.Plot(label="Top Issues")
                plot_hourly_failures = gr.Plot(label="Hourly Failures")
            with gr.Row():
                plot_zone_failures = gr.Plot(label="Zone-wise Failures")
                plot_device_failures = gr.Plot(label="Device-wise Failures")
            plot_daily_trend = gr.Plot(label="Daily Log Volume")

        # Tab 3: Log Explorer
        with gr.TabItem("🔍 Log Explorer"):
            with gr.Row():
                date_from = gr.Textbox(label="Date From (YYYY-MM-DD)", placeholder="2026-04-20")
                date_to = gr.Textbox(label="Date To (YYYY-MM-DD)", placeholder="2026-04-24")
                level_dd = gr.Dropdown(label="Level", choices=["All", "INFO", "WARNING", "ERROR", "CRITICAL"], value="All")
            with gr.Row():
                zone_filter = gr.Textbox(label="Zone (contains)", placeholder="field_A")
                device_filter = gr.Textbox(label="Device (contains)", placeholder="PUMP01")
                keyword = gr.Textbox(label="Message Keyword", placeholder="pressure")
            with gr.Row():
                search_btn = gr.Button("Search Logs")
                clear_btn = gr.Button("Clear Filters")
            log_table = gr.Dataframe(interactive=False, label="Filtered Logs")
            search_btn.click(fn=filter_logs, inputs=[date_from, date_to, level_dd, zone_filter, device_filter, keyword], outputs=log_table)
            clear_btn.click(lambda: [None, None, "All", None, None, None], outputs=[date_from, date_to, level_dd, zone_filter, device_filter, keyword])
            # Button to add root cause insights
            insight_btn = gr.Button("Add Root Cause Insights")
            insight_btn.click(fn=add_insight_column, inputs=log_table, outputs=log_table)

        # Tab 4: Alerts
        with gr.TabItem("⚠️ Alerts"):
            alert_display = gr.HTML(label="Active Alerts")
            refresh_alerts_btn = gr.Button("Check Alerts Now")
            refresh_alerts_btn.click(fn=get_alerts_display, outputs=alert_display)

        # Tab 5: Reports
        with gr.TabItem("📁 Reports"):
            gr.Markdown("Export your analysis.")
            with gr.Row():
                csv_btn = gr.Button("Export CSV")
                csv_out = gr.File(label="CSV Download")
                csv_btn.click(fn=generate_csv, outputs=csv_out)
            with gr.Row():
                excel_btn = gr.Button("Export Excel")
                excel_out = gr.File(label="Excel Download")
                excel_btn.click(fn=generate_excel, outputs=excel_out)
            with gr.Row():
                pdf_btn = gr.Button("Export PDF Summary")
                pdf_out = gr.File(label="PDF Download")
                pdf_btn.click(fn=generate_pdf, outputs=pdf_out)

    # Sidebar for file upload (always visible)
    with gr.Accordion("📂 Data Ingestion", open=True):
        file_upload = gr.File(file_count="multiple", label="Upload log files (.txt, .log, .csv)")
        upload_status = gr.Textbox(label="Status", interactive=False)
        upload_btn = gr.Button("Parse Logs")
        upload_btn.click(
            fn=handle_upload, 
            inputs=file_upload, 
            outputs=[
                upload_status, log_table, kpi_html,
                plot_error_trend, plot_level_pie, plot_top_issues,
                plot_hourly_failures, plot_zone_failures, plot_device_failures, plot_daily_trend,
                alert_display
            ]
        )

    # On page load, wait for user to upload data via the UI
    # (Removed auto-loading of sample data so that user must upload the file in the UI)

if __name__ == "__main__":
    demo.launch()