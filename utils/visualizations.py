# utils/visualizations.py
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd


def plot_daily_cases_trend(df):
    """Plot daily new cases with 7-day moving average"""
    fig = go.Figure()

    # Daily cases (bars)
    if 'new_cases' in df.columns and df['new_cases'].max() > 0:
        fig.add_trace(go.Bar(
            x=df.index,
            y=df['new_cases'],
            name='Daily Cases',
            marker_color='lightblue',
            opacity=0.4
        ))

    # 7-day average (line)
    if 'new_cases_7day_avg' in df.columns and df['new_cases_7day_avg'].max() > 0:
        fig.add_trace(go.Scatter(
            x=df.index,
            y=df['new_cases_7day_avg'],
            name='7-Day Average',
            line=dict(color='red', width=3)
        ))

    fig.update_layout(
        title='🇳🇬 Daily New COVID-19 Cases in Nigeria (2020-2022)',
        xaxis_title='Date',
        yaxis_title='Number of Cases',
        hovermode='x unified',
        showlegend=True,
        height=450,
        template='plotly_white'
    )

    return fig


def plot_cumulative_trends(df):
    """Plot cumulative cases and deaths"""
    fig = go.Figure()

    # Only plot if we have reasonable data
    if 'total_cases' in df.columns and df['total_cases'].max() > 1000:
        fig.add_trace(go.Scatter(
            x=df.index,
            y=df['total_cases'],
            name='Total Cases',
            line=dict(color='#1f77b4', width=3),
            fill='tozeroy',
            fillcolor='rgba(31, 119, 180, 0.1)'
        ))

    if 'total_deaths' in df.columns and df['total_deaths'].max() > 10:
        fig.add_trace(go.Scatter(
            x=df.index,
            y=df['total_deaths'],
            name='Total Deaths',
            line=dict(color='#d62728', width=3)
        ))

    fig.update_layout(
        title='🇳🇬 Cumulative COVID-19 Cases & Deaths in Nigeria',
        xaxis_title='Date',
        yaxis_title='Count',
        hovermode='x unified',
        showlegend=True,
        height=450,
        template='plotly_white'
    )

    return fig


def plot_fatality_rate(df):
    """Plot case fatality rate over time"""
    if 'case_fatality_rate' not in df.columns or df['case_fatality_rate'].isna().all():
        return None

    # Filter out zero and infinite values for better display
    plot_data = df[df['case_fatality_rate'] > 0].copy()
    plot_data = plot_data[plot_data['case_fatality_rate'] < 100]  # Remove outliers

    if plot_data.empty:
        return None

    fig = px.line(plot_data, x=plot_data.index, y='case_fatality_rate',
                  title='🇳🇬 COVID-19 Case Fatality Rate in Nigeria')

    fig.update_traces(line=dict(color='#ff7f0e', width=3))

    fig.update_layout(
        xaxis_title='Date',
        yaxis_title='Fatality Rate (%)',
        hovermode='x unified',
        height=450,
        yaxis=dict(range=[0, min(10, plot_data['case_fatality_rate'].max() * 1.1)]),
        template='plotly_white'
    )
    return fig


def plot_deaths_trend(df):
    """Plot daily deaths trend"""
    fig = go.Figure()

    if 'new_deaths' in df.columns and df['new_deaths'].max() > 0:
        fig.add_trace(go.Bar(
            x=df.index,
            y=df['new_deaths'],
            name='Daily Deaths',
            marker_color='rgba(214, 39, 40, 0.6)',
            opacity=0.6
        ))

    if 'new_deaths_7day_avg' in df.columns and df['new_deaths_7day_avg'].max() > 0:
        fig.add_trace(go.Scatter(
            x=df.index,
            y=df['new_deaths_7day_avg'],
            name='7-Day Average',
            line=dict(color='#d62728', width=3)
        ))

    fig.update_layout(
        title='🇳🇬 Daily COVID-19 Deaths in Nigeria',
        xaxis_title='Date',
        yaxis_title='Number of Deaths',
        hovermode='x unified',
        height=450,
        template='plotly_white'
    )

    return fig


def plot_infection_waves(df, wave_analysis):
    """Plot infection waves with annotations"""
    fig = go.Figure()

    # Use 7-day average for smoother wave visualization
    if 'new_cases_7day_avg' in df.columns and df['new_cases_7day_avg'].max() > 0:
        fig.add_trace(go.Scatter(
            x=df.index,
            y=df['new_cases_7day_avg'],
            name='7-Day Average Cases',
            line=dict(color='#1f77b4', width=3),
            fill='tozeroy',
            fillcolor='rgba(31, 119, 180, 0.1)'
        ))

    # Add wave annotations if we have wave analysis
    if wave_analysis:
        colors = ['rgba(255, 0, 0, 0.2)', 'rgba(255, 165, 0, 0.2)',
                  'rgba(0, 150, 0, 0.2)', 'rgba(128, 0, 128, 0.2)']
        wave_names = []

        for i, (wave_key, wave_info) in enumerate(wave_analysis.items()):
            if i < len(colors):
                try:
                    start_date = wave_info['period'].split(' to ')[0]
                    end_date = wave_info['period'].split(' to ')[1]

                    fig.add_vrect(
                        x0=start_date,
                        x1=end_date,
                        fillcolor=colors[i],
                        opacity=0.25,
                        line_width=1,
                        line_color=colors[i].replace('0.2', '0.6'),
                        annotation_text=wave_info['name'],
                        annotation_position="top left",
                        annotation_font_size=12
                    )
                    wave_names.append(wave_info['name'])
                except Exception as e:
                    print(f"Warning: Could not add wave annotation for {wave_key}: {e}")
                    continue

    fig.update_layout(
        title='🇳🇬 COVID-19 Infection Waves in Nigeria (2020-2022)',
        xaxis_title='Date',
        yaxis_title='Cases (7-day average)',
        hovermode='x unified',
        height=500,
        showlegend=True,
        template='plotly_white'
    )

    return fig


def plot_vaccination_progress(df):
    """Plot vaccination progress if available"""
    vaccine_columns = [col for col in df.columns if
                       'vaccin' in col.lower() and not df[col].isna().all() and df[col].max() > 0]

    if not vaccine_columns:
        return None

    fig = go.Figure()

    # Color scheme for vaccination data
    vaccine_colors = ['#2ca02c', '#9467bd']  # Green, Purple

    for i, col in enumerate(vaccine_columns[:2]):  # Plot max 2 vaccine columns
        color = vaccine_colors[i] if i < len(vaccine_colors) else None
        fig.add_trace(go.Scatter(
            x=df.index,
            y=df[col],
            name=col.replace('_', ' ').title(),
            line=dict(width=3, color=color),
            fill='tozeroy' if i == 0 else None,
            fillcolor='rgba(44, 160, 44, 0.1)' if i == 0 else None
        ))

    fig.update_layout(
        title='🇳🇬 COVID-19 Vaccination Progress in Nigeria',
        xaxis_title='Date',
        yaxis_title='Number of People',
        hovermode='x unified',
        height=450,
        template='plotly_white'
    )

    return fig


def plot_vaccination_impact_simple(df, vaccination_analysis):
    """Plot vaccination impact - GUARANTEED WORKING VERSION"""
    if not vaccination_analysis or 'vaccination_start' not in vaccination_analysis:
        return None

    vaccination_start = vaccination_analysis['vaccination_start']
    vax_date = pd.to_datetime(vaccination_start)

    fig = go.Figure()

    # Plot cases with clear pre/post vaccine distinction
    if 'new_cases_7day_avg' in df.columns and not df['new_cases_7day_avg'].isna().all():
        # Create masks for pre and post vaccine periods
        pre_mask = df.index < vax_date
        post_mask = df.index >= vax_date

        # Pre-vaccine period (Red)
        if pre_mask.any():
            fig.add_trace(go.Scatter(
                x=df[pre_mask].index,
                y=df[pre_mask]['new_cases_7day_avg'],
                name='Before Vaccination',
                line=dict(color='#d62728', width=3),  # Red
                fillcolor='rgba(214, 39, 40, 0.1)',
                fill='tozeroy'
            ))

        # Post-vaccine period (Green)
        if post_mask.any():
            fig.add_trace(go.Scatter(
                x=df[post_mask].index,
                y=df[post_mask]['new_cases_7day_avg'],
                name='After Vaccination',
                line=dict(color='#2ca02c', width=3),  # Green
                fillcolor='rgba(44, 160, 44, 0.1)',
                fill='tozeroy'
            ))

    # Add vaccination start line using shape (avoids vline timestamp issues)
    fig.add_shape(
        type="line",
        x0=vax_date, y0=0,
        x1=vax_date, y1=1,
        yref="paper",  # Reference to entire plot height
        line=dict(color="purple", width=2, dash="dash")
    )

    # Add annotation for vaccination start
    fig.add_annotation(
        x=vax_date,
        y=0.95,
        yref="paper",  # Position at top of chart
        text="💉 Vaccination Start (Mar 2021)",
        showarrow=True,
        arrowhead=2,
        arrowcolor="purple",
        bgcolor="white",
        bordercolor="purple",
        borderwidth=1,
        font=dict(size=12)
    )

    fig.update_layout(
        title='🇳🇬 COVID-19 Cases Before and After Vaccination in Nigeria',
        xaxis_title='Date',
        yaxis_title='Cases (7-day average)',
        hovermode='x unified',
        height=500,
        showlegend=True,
        template='plotly_white'
    )

    return fig


def plot_vaccination_impact_advanced(df, vaccination_analysis):
    """Plot vaccination impact with subplots - ADVANCED VERSION"""
    if not vaccination_analysis or 'vaccination_start' not in vaccination_analysis:
        return None

    vaccination_start = vaccination_analysis['vaccination_start']
    vax_date = pd.to_datetime(vaccination_start)

    try:
        # Create subplots
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=(
                'Daily Cases: Before vs After Vaccination',
                'Daily Deaths: Before vs After Vaccination'
            ),
            vertical_spacing=0.12
        )

        # Plot cases in first subplot
        if 'new_cases_7day_avg' in df.columns:
            pre_vaccine_cases = df[df.index < vax_date]
            post_vaccine_cases = df[df.index >= vax_date]

            if not pre_vaccine_cases.empty:
                fig.add_trace(go.Scatter(
                    x=pre_vaccine_cases.index,
                    y=pre_vaccine_cases['new_cases_7day_avg'],
                    name='Pre-Vaccine Cases',
                    line=dict(color='red', width=2)
                ), row=1, col=1)

            if not post_vaccine_cases.empty:
                fig.add_trace(go.Scatter(
                    x=post_vaccine_cases.index,
                    y=post_vaccine_cases['new_cases_7day_avg'],
                    name='Post-Vaccine Cases',
                    line=dict(color='green', width=2)
                ), row=1, col=1)

        # Plot deaths in second subplot
        if 'new_deaths_7day_avg' in df.columns:
            pre_vaccine_deaths = df[df.index < vax_date]
            post_vaccine_deaths = df[df.index >= vax_date]

            if not pre_vaccine_deaths.empty:
                fig.add_trace(go.Scatter(
                    x=pre_vaccine_deaths.index,
                    y=pre_vaccine_deaths['new_deaths_7day_avg'],
                    name='Pre-Vaccine Deaths',
                    line=dict(color='orange', width=2),
                    showlegend=False
                ), row=2, col=1)

            if not post_vaccine_deaths.empty:
                fig.add_trace(go.Scatter(
                    x=post_vaccine_deaths.index,
                    y=post_vaccine_deaths['new_deaths_7day_avg'],
                    name='Post-Vaccine Deaths',
                    line=dict(color='blue', width=2),
                    showlegend=False
                ), row=2, col=1)

        # Add vaccination start line to both subplots using shapes
        fig.add_shape(
            type="line",
            x0=vax_date, y0=0, x1=vax_date, y1=1,
            yref="paper", row=1, col=1,
            line=dict(color="purple", width=2, dash="dash")
        )

        fig.add_shape(
            type="line",
            x0=vax_date, y0=0, x1=vax_date, y1=1,
            yref="paper", row=2, col=1,
            line=dict(color="purple", width=2, dash="dash")
        )

        # Add annotation only to top subplot
        fig.add_annotation(
            x=vax_date, y=0.95,
            yref="paper", row=1, col=1,
            text="Vaccination Start",
            showarrow=True,
            arrowhead=2,
            arrowcolor="purple",
            bgcolor="white"
        )

        fig.update_layout(
            title_text='🇳🇬 COVID-19 Trends Before and After Vaccination Start',
            height=600,
            showlegend=True,
            template='plotly_white'
        )

        fig.update_xaxes(title_text="Date", row=2, col=1)
        fig.update_yaxes(title_text="Cases (7-day avg)", row=1, col=1)
        fig.update_yaxes(title_text="Deaths (7-day avg)", row=2, col=1)

        return fig

    except Exception as e:
        print(f"Advanced vaccination plot failed: {e}")
        # Fall back to simple version
        return plot_vaccination_impact_simple(df, vaccination_analysis)


# Choose which vaccination impact plot to use (SIMPLE VERSION FOR RELIABILITY)
plot_vaccination_impact = plot_vaccination_impact_simple