# 🌍 AirScope – Urban Environment Intelligence

**An Interactive Dashboard for Exploring Urban Air Quality & Environmental Noise Data**

AirScope Pro is a Python-based web application that helps users explore, analyze and visualize urban environmental data through an interactive dashboard. It provides insights into air pollution indicators and environmental noise across different cities and time periods.

## 🚀 Project Overview

AirScope Pro transforms raw environmental CSV datasets into meaningful visual insights using data processing, database integration and interactive visualizations.

The application provides an authenticated workspace where users can upload datasets, explore environmental readings, analyze trends and manage records.

## ✨ Key Features

- **Interactive Dashboard:** Explore environmental data through visual charts and summary indicators.
- **Air Quality Analysis:** Analyze PM2.5, PM10, NO2, CO and O3 measurements.
- **Noise Monitoring:** Explore environmental noise readings.
- **Dynamic Filters:** Filter records by city, date range and measurement type.
- **Data Visualization:** Compare city averages and view reading distributions and time patterns.
- **User Authentication:** Account registration and login with hashed password storage.
- **Data Explorer:** Search and manage environmental records.
- **CRUD Operations:** Add, update and delete records through application API endpoints.
- **CSV Import & Export:** Upload datasets and export filtered or complete data.
- **Activity Log:** Track database imports and record operations.
- **SQLite Integration:** Store environmental records persistently.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Flask | Web framework and API |
| Pandas | Data processing and analysis |
| SQLite | Database management |
| HTML5 | Frontend structure |
| CSS3 | Dashboard styling |
| JavaScript | Frontend interactions |
| Werkzeug | Password hashing |

## 🏗️ System Architecture

AirScope Pro follows a three-tier web architecture:

1. **Frontend:** HTML, CSS and JavaScript provide the user interface and dashboard.
2. **Backend:** Flask handles authentication, API requests and data processing.
3. **Database:** SQLite stores environmental records and user information.

### Data Processing Workflow

CSV Upload → Data Validation → Data Preprocessing → SQLite Storage → Data Retrieval → Interactive Visualization

## 📊 Environmental Parameters

The application supports the following environmental indicators:

- PM2.5
- PM10
- Nitrogen Dioxide (NO2)
- Carbon Monoxide (CO)
- Ozone (O3)
- Environmental Noise (dB)
- Stress Index

## 📁 Project Structure

```text
AirScope-Pro/
│
├── app.py
├── database.py
│
├── static/
│   ├── auth.html
│   └── index.html
│
├── urban_air_quality_noise.csv
├── urban_air_quality_noise_clean.csv
│
├── airscope.db
├── requirements.txt
└── README.md
```

*Include only the files that are actually present in your repository. The database and dataset files may be generated or supplied separately.*

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/AirScope-Pro.git
```

### 2. Navigate to the project folder

```bash
cd AirScope-Pro
```

### 3. Install dependencies

```bash
pip install flask pandas
```

### 4. Run the application

```bash
python app.py
```

### 5. Open in your browser

```text
http://127.0.0.1:5000/
```

Create an account or log in to access the dashboard.

## 📈 Project Results

During the demonstration run:

- 10,000 environmental records were imported.
- 2 additional records were added manually.
- The dashboard displayed 10,002 records.
- Summary indicators included average readings, peak values and readings above reference thresholds.

**Note:** The demonstration dataset appears to be synthetic or simulated. These results demonstrate the application's functionality and should not be interpreted as measurements of actual urban environmental conditions.

## 🔮 Future Enhancements

- Integration with live air-quality APIs and sensor feeds.
- Machine learning-based pollution forecasting.
- Advanced environmental data analytics.
- Improved data validation and quality checks.
- Multi-user roles and permissions.
- Automated testing and production deployment.

## 🎓 Academic Project

Developed as a Third-Year B.Tech Computer Science (AI & Data Science) mini-project for the course **Data Visualization Using Python (AID30050)** at MIT World Peace University, Pune.

**Project:** AirScope Pro – Urban Environment Intelligence

**Academic Year:** 2026–27

---

*Built with Python, Flask, Pandas and SQLite.* 🌱
