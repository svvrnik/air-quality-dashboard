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
    url = f"https://api.gios.gov.pl/pjp-api/v1/rest/station/sensors/{station_id}"
    try:
        station_sensors_response=requests.get(url)
        sensors_data=station_sensors_response.json()
        #dobieramy sie do czujnikow
        found_ids=[]
        for sensor in sensors_data['Lista stanowisk pomiarowych dla podanej stacji']:
            if sensor["Wskaźnik - kod"] == param_code:
                found_ids.append(sensor["Identyfikator stanowiska"])
        return found_ids
    except Exception as e:
        print(f"Connection error: {e}")


def get_data(sensor_id,size):
    url = f"https://api.gios.gov.pl/pjp-api/v1/rest/data/getData/{sensor_id}?size={size}"
    try:
        data_response = requests.get(url)
        data = data_response.json()

        if 'Lista danych pomiarowych' not in data:
            return None

        # pobrane dane pomiarowe z czujnika / tworzymy tabele
        data_frame = pd.DataFrame(data['Lista danych pomiarowych'])
        data_frame['Data'] = pd.to_datetime(data_frame['Data'])
        data_frame = data_frame.dropna()
        data_frame = data_frame.sort_values('Data')
        return data_frame
    except Exception as e:
        print(f"Connection error: {e}")
        return None