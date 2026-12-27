import pandas as pd
import streamlit as st
from data_loader import get_station_id,get_sensor_id,get_data,GiosApiError

def get_quality_status(value, dust_type):
    if pd.isna(value):
        return "BRAK DANYCH", "#808080"
    thresholds = {
        "PM10": [
            (45, "BARDZO DOBRA", "#009900"),
            (75, "DOBRA", "#66cc00"),
            (100, "UMIARKOWANA", "#ffcc00"),
            (125, "DOSTATECZNA", "#ff6600"),
        ],
        "PM2.5": [
            (15, "BARDZO DOBRA", "#009900"),
            (25, "DOBRA", "#66cc00"),
            (37.5, "UMIARKOWANA", "#ffcc00"),
            (50, "DOSTATECZNA", "#ff6600"),
        ],
        "NO2": [
            (25, "BARDZO DOBRA", "#009900"),
            (50, "DOBRA", "#66cc00"),
            (100, "UMIARKOWANA", "#ffcc00"),
            (120, "DOSTATECZNA", "#ff6600"),
        ],
        "SO2": [
            (40, "BARDZO DOBRA", "#009900"),
            (50, "DOBRA", "#66cc00"),
            (125, "UMIARKOWANA", "#ffcc00"),
            (150, "DOSTATECZNA", "#ff6600"),
        ]
    }

    if dust_type not in thresholds:
        raise ValueError(f"Unsupported measurement type: {dust_type}")

    for limit, status, color in thresholds[dust_type]:
        if value <= limit:
            return status, color

    return "ZŁA", "#cc0000"

size=25 #default
# App config
st.set_page_config(page_title="Jakość powietrza",layout="wide")

# Sidebar
with st.sidebar:
    st.title("Panel")
    city=st.text_input("Miasto, np. Kraków" )
    selected=st.selectbox("Wybierz rodzaj pyłu (do wykresu)",
                      ("PM10","PM2.5","NO2","SO2"),width=200)
    time_option = st.selectbox("Zakres godzinowy danych",
                               ("Ostatnie 24h","Ostatnie 48h","Ostatnie 72h"))
    button=st.button("Sprawdź jakość powietrza")

st.title(f"Jakość powietrza w miejscowości {city}")
st.markdown("---")


if time_option=="Ostatnie 24h": size=25
elif time_option=="Ostatnie 48h": size=49
elif time_option=="Ostatnie 72h": size=73
if button:
    if not city.strip():
        st.info("Proszę wpisać nazwę miasta.")
    else:
        #Find stations in selected city
        try:
            ids=get_station_id(city)
        except GiosApiError as e:
            st.error(f"Could not retrieve stations: {e}")
            st.stop()
        if not ids:
            st.error("Nie znaleziono stacji w tym mieście")
        else:

            all_data_frames=[]
            station_errors = []

            #Collect measurements from available stations
            with st.spinner('Pobieram dane ze wszystkich stacji...'):
                for station_id in ids:
                    try:
                        sensor_ids_list = get_sensor_id(station_id, selected)
                    except GiosApiError as e:
                        station_errors.append(f"Station {station_id}: {e}")
                        continue
                    if not sensor_ids_list:
                        continue

                    #Try available sensors until usable data is found
                    for sensor_id in sensor_ids_list:
                        try:
                            temp_df = get_data(sensor_id,size)
                        except GiosApiError as e:
                            station_errors.append(f"Sensor {sensor_id}: {e}")
                            continue
                        if temp_df is not None and not temp_df.empty:
                            temp_df['Stacja']=f"Stacja {station_id}"
                            all_data_frames.append(temp_df)
                            break
            if station_errors:
                st.warning(f"Some measurements could not be retrieved from {len(station_errors)} sources.")
            if not all_data_frames:
                st.warning(f"Nie znaleziono dostępnych pomiarów dla {selected} w wybranym mieście.")
            else:
                #Combine measurements from all stations
                final_df = pd.concat(all_data_frames,ignore_index=True)
                st.success(f"Połączono dane z {len(all_data_frames)} stacji!")
                col1, spacer, col2 = st.columns([1, 0.2, 2])
                pivot_df = final_df.pivot_table(index='Data',columns='Stacja',values='Wartość')
                station_averages = final_df.groupby("Stacja")["Wartość"].mean()
                average_sensor= station_averages.mean()
                status, color = get_quality_status(average_sensor,selected)
                station_summary = station_averages.round(1).reset_index()
                station_summary.columns = ["Stacja", "Średnie stężenie (µg/m³)"]
                with col1:
                    st.subheader("📊 Wynik")
                    html_card = f"""
                        <div style="
                        background: linear-gradient(135deg, {color}44 0%, {color}11 100%);
                        backdrop-filter: blur(10px);
                        -webkit-backdrop-filter: blur(10px);
                        border: 1px solid {color}55;
                        padding: 30px;
                        border-radius: 25px;
                        text-align: center;
                        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
                        margin: 10px 0;
                        ">
                        <h2 style="color: white; font-size: 40px; letter-spacing: 2px; padding-left:10px; text-align:center;">{status}</h2>
                        <h1 style="color: {color}; font-size: 4rem; margin: 10px 0; font-weight: 800;">{round(average_sensor, 1)}</h1>
                        <p style="color: #aaa; font-size: 1rem; margin: 0;">μg/m³ ({selected})</p>
                        </div>
                        """
                    st.markdown(html_card, unsafe_allow_html=True)
                with col2:
                    st.subheader(f"📈 Wykres trendu z ostatnich {size-1} godzin")
                    st.line_chart(pivot_df, height=350)
                st.markdown("---")
                st.subheader("Średnie stężenie według stacji")
                st.dataframe(station_summary, hide_index=True, width="stretch")
                with st.expander("Zobacz szczegółowe dane pomiarowe:"):
                    st.dataframe(final_df, width='stretch')
else:
    st.markdown("""
        <div style="
            text-align: center; 
            margin-top: 50px; 
            padding: 40px; 
            border: 2px dashed #444; 
            border-radius: 20px;
            background-color: #262730;
        ">
            <h2 style="color: white; margin-top: 10px;">Witaj w Panelu Jakości Powietrza!</h2>
            <p style="color: #aaa; font-size: 18px;">
                Twoje centrum monitoringu smogu w Polsce.<br>
                Aby rozpocząć, wpisz nazwę miasta w menu po lewej i kliknij 
                <span style="color: #ff4b4b; font-weight: bold;">"Sprawdź jakość powietrza"</span>.
            </p>
        </div>
        """, unsafe_allow_html=True)