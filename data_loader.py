import requests
import pandas as pd

BASE_URL = "https://api.gios.gov.pl/pjp-api/v1/rest"

class GiosApiError(Exception):
    pass

def get_json(url):
    try:
        response = requests.get(url, timeout=(3,10))
        response.raise_for_status()
        return response.json()
    except Exception as e:
        raise GiosApiError(f"Failed to retrieve data from GIOŚ API: {e}")

def get_station_id(city_name):
    if not city_name or not city_name.strip():
        return []
    url = f'{BASE_URL}/station/findAll?size=1000'
    stations_data = get_json(url)  # process data to json

    # get station lists from json
    stations_list = stations_data.get("Lista stacji pomiarowych")

    if not isinstance(stations_list, list):
        raise GiosApiError("Invalid stations response from GIOŚ API")

    stations_id=[]

    for station in stations_list: #search all stations
        station_city = station.get("Nazwa miasta")
        if station_city and city_name.strip().lower() == station_city.strip().lower(): #is our city equal?
            stations_id.append(station['Identyfikator stacji']) #if true append id

    return stations_id

def get_sensor_id(station_id, param_code):
    url = f"{BASE_URL}/station/sensors/{station_id}"
    sensors_data = get_json(url)

    sensors_list = sensors_data.get("Lista stanowisk pomiarowych dla podanej stacji")

    if not isinstance(sensors_list, list):
        raise GiosApiError("Invalid sensors response from GIOŚ API")

    found_ids = []

    for sensor in sensors_list:
        if sensor.get("Wskaźnik - kod") == param_code:
            sensor_id = sensor.get("Identyfikator stanowiska")
            if sensor_id is not None:
                found_ids.append(sensor_id)

    return found_ids


def get_data(sensor_id, size):
    if size <= 0:
        raise ValueError("Size must be greater than zero")

    url = f"{BASE_URL}/data/getData/{sensor_id}?size={size}"
    data = get_json(url)

    measurements = data.get("Lista danych pomiarowych", [])

    if not isinstance(measurements, list):
        raise GiosApiError("Invalid measurement response from GIOŚ API")

    if not measurements:
        return pd.DataFrame(columns=["Data", "Wartość"])

    #create table from data from sensors
    data_frame = pd.DataFrame(measurements)

    required_columns = {"Data", "Wartość"}

    if not required_columns.issubset(data_frame.columns):
        raise GiosApiError("Missing required columns in measurement data")

    data_frame["Data"] = pd.to_datetime(data_frame["Data"],errors="coerce")

    data_frame["Wartość"] = pd.to_numeric(data_frame["Wartość"],errors="coerce")

    data_frame = data_frame.dropna(subset=["Data", "Wartość"])

    data_frame = data_frame.sort_values("Data")

    return data_frame.reset_index(drop=True)