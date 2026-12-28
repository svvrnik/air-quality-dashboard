# Air Quality Dashboard

A Python web application for checking air quality in Polish cities. The
application uses measurement data from the Polish Chief Inspectorate of
Environmental Protection (GIOŚ) API.

Users can select a city, choose a pollutant and view measurement results
from available monitoring stations.

## Features

-   Search for air quality monitoring stations by city name.
-   Support for four pollutants:
    -   PM10
    -   PM2.5
    -   NO2
    -   SO2
-   Select the number of recent measurements to retrieve (25, 49 or 73).
-   Display the average pollutant concentration.
-   Show a simplified air quality classification with different colors.
-   Display a line chart with measurement trends from available
    stations.
-   Compare average pollutant concentrations between stations.
-   View detailed measurement data in a table.
-   Handle API errors and missing measurement data.

## Technologies

-   **Python** - main programming language.
-   **Streamlit** - web application interface.
-   **Pandas** - data processing and analysis.
-   **Requests** - communication with the GIOŚ REST API.
-   **GIOŚ API** - source of air quality measurement data.

## Project Structure

``` text
air-quality-dashboard/
│
├── app.py
├── data_loader.py
├── requirements.txt
└── README.md
```

-   `app.py` - main application, user interface, data visualization and
    air quality classification.
-   `data_loader.py` - functions for retrieving and processing data
    from the GIOŚ API.
-   `requirements.txt` - required Python packages.

## Installation

1.  Clone the repository.

2.  Open the project directory:

``` bash
cd air-quality-dashboard
```

3.  Create a virtual environment:

``` bash
python -m venv .venv
```

4.  Activate the virtual environment.

On Windows:

``` bash
.venv\Scripts\activate
```

On macOS and Linux:

``` bash
source .venv/bin/activate
```

5.  Install the required packages:

``` bash
pip install -r requirements.txt
```

## Running the Application

Start the application with:

``` bash
streamlit run app.py
```

Streamlit will open the application in your web browser.

## How to Use

1.  Enter the name of a Polish city in the sidebar.
2.  Select a pollutant (PM10, PM2.5, NO2 or SO2).
3.  Select the number of recent measurements to retrieve.
4.  Click **"Sprawdź jakość powietrza"**.
5.  View the average concentration, air quality classification and
    measurement chart.
6.  Check the average results for individual stations.
7.  Open the detailed measurement table to see the collected data.

## Data Processing

The application uses the GIOŚ API to find monitoring stations in the
selected city.

For each station, it searches for sensors that measure the selected
pollutant. It then retrieves available measurements and processes them
using Pandas.

The application combines data from available stations and calculates the
average concentration for each station. The final city result is
calculated as the average of these station averages, giving each station
equal weight.

The application also creates a line chart to show changes in pollutant
concentrations over time.

## Air Quality Classification

The application uses custom concentration thresholds to assign simple
air quality categories:

-   Very Good
-   Good
-   Moderate
-   Sufficient
-   Poor

The classification is based on the selected pollutant and its measured
concentration.

**Important:** These thresholds are simplified and are not an official
GIOŚ air quality index. The results should be treated as an additional
way to understand measurement data, not as an official assessment.

## Data Source

Measurement data is provided by the official GIOŚ REST API:

https://api.gios.gov.pl/pjp-api/v1/rest

The application requires an internet connection to retrieve current data
from the API.

## Future Improvements

-   Filter measurements using exact time ranges.
-   Add caching to reduce the number of API requests.
-   Improve the air quality classification using official GIOŚ data.
-   Add automated tests for data retrieval and processing.
-   Improve error handling and user feedback.
