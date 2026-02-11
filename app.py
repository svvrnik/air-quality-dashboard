import pandas as pd
import streamlit as st
from data_loader import get_station_id,get_sensor_id,get_data

city=st.text_input("Miasto, np. Kraków", )
selected=st.selectbox("Wybierz rodzaj pyłu (do wykresu)",
                      ("PM10","PM2.5"),width=200)
if st.button("Sprawdź jakość powietrza"):
    if city:
        ids=get_station_id(city)
        if ids:
            all_data_frames=[]
            with st.spinner('Pobieram dane ze wszystkich stacji...'):
                for station_id in ids:
                    sensor_ids_list = get_sensor_id(station_id, selected)

                    if not sensor_ids_list:
                        continue
                    data_collected_for_this_station = False
                    for sensor_id in sensor_ids_list:
                        temp_df = get_data(sensor_id)
                        if temp_df is not None and not temp_df.empty:
                            temp_df['Stacja']=f"Stacja {station_id}"
                            all_data_frames.append(temp_df)
                            data_collected_for_this_station = True
                            break
            if all_data_frames:
                final_df = pd.concat(all_data_frames,ignore_index=True)

                st.success(f"Połączono dane z {len(all_data_frames)} stacji!")
                pivot_df = final_df.pivot_table(index='Data',columns='Stacja',values='Wartość')
                st.write(f"Analiza dla pyłów {selected}")
                st.line_chart(pivot_df)
            else:
                st.warning(f"Znaleziono miasto, ale nie ma w nim aktywnych czujników {selected}")
        else:
            st.error("Nie znaleziono stacji w tym mieście")
    else:
        st.info("Proszę wpisać nazwę miasta")