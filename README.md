# Dota 2 Hero Statistics Dashboard

An automated data pipeline and interactive Power BI dashboard analysing Dota 2 hero performance and competitive trends.

## Dashboard Preview

![Dota 2 Statistics Dashboard](PowerBi%20Screenshot.png)

## Hero Lookup

![Dota 2 Hero Lookup](Hero%20Lookup%20Shot.png)

The Hero Lookup page provides a detailed breakdown of individual hero performance. Users can select a hero to explore its statistics, compare performance across matchmaking ranks and monitor changes over time.

### Hero Lookup Features

- **Hero Search:** Select individual heroes to view their performance statistics.
- **Hero Information:** Display hero names, primary attributes and assigned roles.
- **Hero Win Rate:** View overall win rates and changes since the first recorded snapshot.
- **Hero Pick Rate:** Track the total number of hero picks across selected matchmaking ranks.
- **Win Rate Ranking:** See how a hero ranks against other heroes based on win rate.
- **Professional Statistics:** View hero picks and bans in professional matches.
- **Rank-Based Performance:** Compare hero win rates across different matchmaking ranks.
- **Historical Performance:** Visualise changes in hero win rates over time using recorded snapshots.

## Project Overview

This project collects and analyses Dota 2 hero statistics using the OpenDota API. Data is retrieved and processed using Python, stored in Supabase, and visualised through an interactive Power BI dashboard.

The dashboard provides an overview of hero performance across different matchmaking ranks, highlighting win rates, pick rates, role-based performance and professional competitive trends.

It consists of two main sections:

1. **Statistics Dashboard:** Provides an overview of hero performance, including win rates, pick rates, role-based comparisons and professional statistics.
2. **Hero Lookup:** Allows users to explore individual hero statistics, compare performance across ranks and analyse historical win rate trends.

## Key Features

- **Hero Performance:** Compare hero win rates and pick rates.
- **Hero Lookup:** Search for individual heroes and explore detailed performance statistics.
- **Carry & Support Analysis:** Identify top- and bottom-performing heroes by role.
- **Rank Filtering:** Explore statistics across different matchmaking ranks.
- **Professional Statistics:** Track the most-picked and most-banned heroes in professional matches.
- **Performance Trends:** Monitor changes in hero win rates over time.
- **Hero Rankings:** Compare individual heroes against others based on win rate.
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
- How does an individual hero's win rate compare across different ranks?
- How has a specific hero's performance changed over time?
- Where does a hero rank in terms of overall win rate?

## Project Purpose

This project demonstrates practical experience in API integration, data processing, database management, workflow automation and business intelligence visualisation.

By combining automated data collection with interactive dashboards, the project demonstrates how raw API data can be transformed into meaningful insights for exploring hero performance and competitive trends.
