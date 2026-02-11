import pandas as pd
import streamlit as st
from data_loader import get_station_id,get_sensor_id,get_data

def get_quality_status(value, dust_type):
    if dust_type == "PM10":
        if value <= 45:
            return "BARDZO DOBRA", "#009900"
        elif value <= 75:
            return "DOBRA", "#66cc00"
        elif value <= 100:
            return "UMIARKOWANA", "#ffcc00"
        elif value <= 125:
            return "DOSTATECZNA", "#ff6600"
        else:
            return "ZŁA", "#cc0000"
    elif dust_type == "PM2.5":
        if value <= 15:
            return "BARDZO DOBRA", "#009900"
        elif value <= 25:
            return "DOBRA", "#66cc00"
        elif value <= 37.5:
            return "UMIARKOWANA", "#ffcc00"
        elif value <= 50:
            return "DOSTATECZNA", "#ff6600"
        else:
            return "ZŁA", "#cc0000"
    elif dust_type == "NO2":
        if value <= 25:
            return "BARDZO DOBRA", "#009900"
        elif value <= 50:
            return "DOBRA", "#66cc00"
        elif value <= 100:
            return "UMIARKOWANA", "#ffcc00"
        elif value <= 120:
            return "DOSTATECZNA", "#ff6600"
        else:
            return "ZŁA", "#cc0000"
    elif dust_type == "SO2":
        if value <= 40:
            return "BARDZO DOBRA", "#009900"
        elif value <= 50:
            return "DOBRA", "#66cc00"
        elif value <= 125:
            return "UMIARKOWANA", "#ffcc00"
        elif value <= 150:
            return "DOSTATECZNA", "#ff6600"
        else:
            return "ZŁA", "#cc0000"


st.set_page_config(page_title="Jakość powietrza",layout="centered")
with st.sidebar:
    city=st.text_input("Miasto, np. Kraków", )
    selected=st.selectbox("Wybierz rodzaj pyłu (do wykresu)",
                      ("PM10","PM2.5","NO2","SO2"),width=200)
    button=st.button("Sprawdź jakość powietrza")
st.title(f"Jakość powietrza w miejscowości {city}")
if button:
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
                average_sensor=final_df['Wartość'].mean()
                status, color = get_quality_status(average_sensor,selected)
                st.markdown("---")
                html_code = f"""
                                <div style="text-align: center; font-family: sans-serif;">
                                    <p style="color: grey; margin-bottom: 5px;">Średnia jakość powietrza z okresu: {min(final_df['Data'])} - {max(final_df['Data'])} dla pyłków {selected}</p>
                                    <h1 style="color: {color}; font-size: 4em; margin: 0;">{status}</h1>
                                    <h3 style="color: {color}; margin-top: 0;">{round(average_sensor, 1)} µg/m³</h3>
                                </div>
                                """
                st.markdown(html_code, unsafe_allow_html=True)
                st.markdown("---")
                st.line_chart(pivot_df)
            else:
                st.warning(f"Znaleziono miasto, ale nie ma w nim aktywnych czujników {selected} (lub są manualne - dane niedostępne w API)")
        else:
            st.error("Nie znaleziono stacji w tym mieście")
    else:
        st.info("Proszę wpisać nazwę miasta")