import requests
import pandas as pd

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
    try:
        url = 'https://api.gios.gov.pl/pjp-api/v1/rest/station/findAll?size=1000'
        all_stations_response = requests.get(url)
        stations_data = all_stations_response.json()  # przetwarzamy dane na json
        # dobieramy się do listy stacji z json
        stations_list = stations_data["Lista stacji pomiarowych"]
        stations_id=[]
        for station in stations_list: #przeszukujemy wszystkie stacje
            if station['Nazwa miasta'] and city_name.strip().lower() == station['Nazwa miasta'].strip().lower(): #czy nasze miasto sie zgadza?
                stations_id.append(station['Identyfikator stacji']) #jesli tak dopisz identyfikator

        return stations_id
    except Exception as e:
        print(f"Connection error: {e}")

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