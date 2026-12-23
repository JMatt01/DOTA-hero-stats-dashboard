# Dota 2 Hero Statistics Dashboard

An automated data pipeline and interactive Power BI dashboard analysing Dota 2 hero performance and competitive trends.

## Dashboard Preview

![Dota 2 Hero Statistics Dashboard](PowerBi%20Screenshot.png)

## Hero Lookup

![Hero Lookup](Hero%20Lookup%20Shot.png)

## Project Overview

This project collects and analyses Dota 2 hero statistics using the OpenDota API. Data is retrieved and processed using Python, stored in Supabase, and visualised through an interactive Power BI dashboard.

The dashboard provides an overview of hero performance across different matchmaking ranks, highlighting win rates, pick rates, role-based performance and professional competitive trends.

## Key Features

- **Hero Performance:** Compare hero win rates and pick rates.
- **Carry & Support Analysis:** Identify top- and bottom-performing heroes by role.
- **Rank Filtering:** Explore statistics across different matchmaking ranks.
- **Professional Statistics:** Track the most-picked and most-banned heroes in professional matches.
- **Performance Trends:** Monitor changes in hero win rates over time.
- **Automated Data Collection:** Use scheduled GitHub Actions workflows to run recurring data updates.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data retrieval and processing |
| OpenDota API | Source of Dota 2 statistics |
| Supabase | Database and data storage |
| GitHub Actions | Automated scheduled workflows |
| Power BI | Interactive dashboard and visualisation |

## Data Pipeline

1. Python retrieves hero statistics from the OpenDota API.
2. Data is processed and prepared for storage.
3. Processed records are upserted into Supabase.
4. GitHub Actions automates recurring data collection and database updates.
5. Power BI connects to the stored data to present dashboard insights.

## Insights Explored

The dashboard explores questions such as:

- Which heroes have the highest and lowest win rates?
- Which heroes are most frequently picked?
- How does hero performance differ across matchmaking ranks?
- Which heroes are favoured or avoided in professional matches?
- Which heroes have experienced the biggest changes in win rate?

## Project Purpose

This project demonstrates practical experience in API integration, data processing, database management, workflow automation and business intelligence visualisation.

