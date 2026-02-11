import requests
import pandas

def get_station_id(city_name):
    try:
        url = 'https://api.gios.gov.pl/pjp-api/v1/rest/station/findAll?size=500'
        all_stations_response = requests.get(url)
        stations_data = all_stations_response.json()  # przetwarzamy dane na json
        # dobieramy się do listy stacji z json
        stations_list = stations_data["Lista stacji pomiarowych"]

        stations_id=[]
        for station in stations_list: #przeszukujemy wszystkie stacje
            if station['Nazwa miasta'] and city_name in station['Nazwa miasta']: #czy nasze miasto sie zgadza?
                stations_id.append(station['Identyfikator stacji']) #jesli tak dopisz identyfikator

        return stations_id
    except Exception as e:
        print(f"Connection error: {e}")