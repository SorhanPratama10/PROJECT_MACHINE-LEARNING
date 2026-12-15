import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler

st.set_page_config(page_title="Dashboard Seoul Bike Sharing - Kelompok 6", layout="wide")

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "SeoulBikeData.csv"
RESULTS_PATH = ROOT / "data" / "results" / "hasil_model.csv"
COEF_PATH = ROOT / "data" / "results" / "koefisien_linear.csv"


@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH, encoding="latin1")
    df = df.rename(columns={
        "Date": "date",
        "Rented Bike Count": "rented_bike_count",
        "Hour": "hour",
        "Temperature(°C)": "temperature",
        "Humidity(%)": "humidity",
        "Wind speed (m/s)": "wind_speed",
        "Visibility (10m)": "visibility",
        "Dew point temperature(°C)": "dew_point",
        "Solar Radiation (MJ/m2)": "solar_radiation",
        "Rainfall(mm)": "rainfall",
        "Snowfall (cm)": "snowfall",
        "Seasons": "seasons",
        "Holiday": "holiday",
        "Functioning Day": "functioning_day",
    })
    df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y")
    df["is_weekend"] = (df["date"].dt.dayofweek >= 5).astype(int)
    df["is_weekend_label"] = np.where(df["is_weekend"] == 1, "Akhir pekan", "Hari kerja")
    df["day_type"] = df["is_weekend"].map({0: "Hari kerja", 1: "Akhir pekan"})
    return df


@st.cache_resource
def train_models(df_op):
    df = df_op.copy()

    # Fitur numerik 7 (distandardisasi)
    num_cols = ["temperature", "humidity", "wind_speed", "visibility",
                "solar_radiation", "rainfall", "snowfall"]
    scaler = StandardScaler()
    X_num = pd.DataFrame(scaler.fit_transform(df[num_cols]), columns=num_cols, index=df.index)

    # One-hot hour: jam 00 jadi acuan -> hour_01 .. hour_23
    hour_df = pd.DataFrame(
        {f"hour_{h:02d}": (df["hour"] == h).astype(int) for h in range(1, 24)},
        index=df.index
    )

    # Seasons: Autumn acuan -> Winter, Spring, Summer
    season_df = pd.DataFrame({
        "seasons_Winter": (df["seasons"] == "Winter").astype(int),
        "seasons_Spring": (df["seasons"] == "Spring").astype(int),
        "seasons_Summer": (df["seasons"] == "Summer").astype(int),
    }, index=df.index)

    # Holiday: Holiday acuan -> holiday_No Holiday
    holiday_df = pd.DataFrame({
        "holiday_No Holiday": (df["holiday"] == "No Holiday").astype(int)
    }, index=df.index)

    # is_weekend: hari kerja acuan -> is_weekend_Weekend
    weekend_df = pd.DataFrame({
        "is_weekend_Weekend": (df["is_weekend"] == 1).astype(int)
    }, index=df.index)

    X = pd.concat([X_num, season_df, hour_df, holiday_df, weekend_df], axis=1)
    # Urutan kolom mengikuti 35 fitur
    y = df["rented_bike_count"].values

    ols = LinearRegression().fit(X, y)
    rf = RandomForestRegressor(
        n_estimators=150,
        max_depth=None,
        min_samples_leaf=1,
        max_features=0.5,
        random_state=42,
        n_jobs=-1,
    ).fit(X, y)

    return {"scaler": scaler, "num_cols": num_cols, "ols": ols, "rf": rf, "columns": list(X.columns)}


def build_input_row(scaler, num_cols, columns, hour, seasons, day_type, holiday, temp, hum, wind, vis, solar, rain, snow):
    row = {c: 0.0 for c in columns}

    raw_num = pd.DataFrame([{
        "temperature": temp,
        "humidity": hum,
        "wind_speed": wind,
        "visibility": vis,
        "solar_radiation": solar,
        "rainfall": rain,
        "snowfall": snow,
    }])[num_cols]
    scaled_num = scaler.transform(raw_num)[0]
    for col, val in zip(num_cols, scaled_num):
        row[col] = val

    if seasons == "Winter":
        row["seasons_Winter"] = 1
    elif seasons == "Spring":
        row["seasons_Spring"] = 1
    elif seasons == "Summer":
        row["seasons_Summer"] = 1
    # Autumn -> semua 0 (acuan)

    if hour > 0:
        row[f"hour_{hour:02d}"] = 1

    row["holiday_No Holiday"] = 1 if holiday == "Bukan libur" else 0
    row["is_weekend_Weekend"] = 1 if day_type == "Akhir pekan" else 0

    return pd.DataFrame([row])[columns]


def load_results():
    fallback = pd.DataFrame([
        {"Model": "Rata-rata (pembanding)", "Kelompok": "pembanding", "CV RMSE": 653.0108, "CV std": 14.3324, "RMSE latih": 652.92, "MAE uji": 502.4989, "RMSE uji": 600.1569, "R² uji": -0.0346, "Prediksi negatif (uji)": 0},
        {"Model": "OLS", "Kelompok": "linear", "CV RMSE": 376.7206, "CV std": 4.2019, "RMSE latih": 372.4415, "MAE uji": 284.7823, "RMSE uji": 376.3779, "R² uji": 0.5931, "Prediksi negatif (uji)": 158},
        {"Model": "Ridge", "Kelompok": "linear", "CV RMSE": 376.7172, "CV std": 4.1317, "RMSE latih": 372.4438, "MAE uji": 284.6354, "RMSE uji": 376.1589, "R² uji": 0.5936, "Prediksi negatif (uji)": 158},
        {"Model": "Lasso", "Kelompok": "linear", "CV RMSE": 376.7206, "CV std": 4.2018, "RMSE latih": 372.4415, "MAE uji": 284.7821, "RMSE uji": 376.3777, "R² uji": 0.5931, "Prediksi negatif (uji)": 158},
        {"Model": "Random Forest", "Kelompok": "baseline", "CV RMSE": 203.8104, "CV std": 10.7367, "RMSE latih": 70.1871, "MAE uji": 135.2985, "RMSE uji": 209.5460, "R² uji": 0.8739, "Prediksi negatif (uji)": 0},
    ])
    if RESULTS_PATH.exists():
        df = pd.read_csv(RESULTS_PATH)
        return df[df["Model"].isin(fallback["Model"])].reset_index(drop=True)
    return fallback


def load_coefs(model_ols, columns):
    if COEF_PATH.exists():
        coef_df = pd.read_csv(COEF_PATH)
        if {"fitur", "koefisien"}.issubset(coef_df.columns):
            return coef_df.rename(columns={"fitur": "Fitur", "koefisien": "Koefisien"}).sort_values("Koefisien", key=lambda s: s.abs(), ascending=False).head(15)
    coef_series = pd.Series(model_ols.coef_, index=columns).sort_values(key=lambda s: s.abs(), ascending=False).head(15)
    return coef_series.reset_index().rename(columns={"index": "Fitur", 0: "Koefisien"})


df_raw = load_data()
df_op = df_raw[df_raw["functioning_day"] == "Yes"].copy()
models = train_models(df_op)

st.title("Dashboard Prediksi Permintaan Sewa Sepeda Seoul")
st.caption("Kelompok 6 - Multiple Linear Regression, Ridge, Lasso, Random Forest")

tab1, tab2, tab3, tab4 = st.tabs(["Dashboard data", "Coba prediksi", "Temuan dan pra-pemrosesan", "Hasil model"])

with tab1:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Jam tercatat", f"{len(df_op):,}".replace(",", "."))
    c2.metric("Total sewa", f"{int(df_op['rented_bike_count'].sum()):,}".replace(",", "."))
    c3.metric("Rata-rata per jam", f"{df_op['rented_bike_count'].mean():.0f}")
    c4.metric("Jam tersibuk", "18:00")

    st.subheader("Kapan sepeda paling banyak disewa?")
    hourly = df_op.groupby(["hour", "day_type"])["rented_bike_count"].mean().reset_index()
    fig = px.bar(hourly, x="hour", y="rented_bike_count", color="day_type", barmode="group",
                 labels={"hour": "Jam", "rented_bike_count": "Rata-rata sewa", "day_type": "Tipe hari"})
    st.plotly_chart(fig, use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Rata-rata sewa menurut suhu (°C)")
        bins = [-100, -10, 0, 10, 20, 30, 100]
        labels = ["< -10", "-10 s/d 0", "0 s/d 10", "10 s/d 20", "20 s/d 30", "30 ke atas"]
        df_op["temp_bin"] = pd.cut(df_op["temperature"], bins=bins, labels=labels)
        temp_avg = df_op.groupby("temp_bin", observed=False)["rented_bike_count"].mean().reset_index()
        fig_t = px.bar(temp_avg, x="temp_bin", y="rented_bike_count",
                       labels={"temp_bin": "Rentang suhu", "rented_bike_count": "Rata-rata sewa"})
        st.plotly_chart(fig_t, use_container_width=True)
    with col_b:
        st.subheader("Menurut hujan atau salju")
        rows = []
        for label, mask in [("Hujan", df_op["rainfall"] > 0), ("Salju", df_op["snowfall"] > 0), ("Tanpa hujan", (df_op["rainfall"] == 0) & (df_op["snowfall"] == 0))]:
            rows.append({"Kategori": label, "Rata-rata": df_op.loc[mask, "rented_bike_count"].mean()})
        fig_r = px.bar(pd.DataFrame(rows), x="Kategori", y="Rata-rata",
                       labels={"Rata-rata": "Rata-rata sewa"})
        st.plotly_chart(fig_r, use_container_width=True)

    st.subheader("Total sewa harian sepanjang tahun")
    daily = df_op.groupby("date")["rented_bike_count"].sum().reset_index()
    fig_d = px.line(daily, x="date", y="rented_bike_count",
                    labels={"date": "Tanggal", "rented_bike_count": "Total sewa harian"})
    st.plotly_chart(fig_d, use_container_width=True)

with tab2:
    st.subheader("Coba prediksi")
    col_form, col_out = st.columns([1, 1.4])
    with col_form:
        model_choice = st.radio("Model", ["Random Forest", "OLS (Linear Regression)"], horizontal=True)
        jam = st.slider("Jam", 0, 23, 8)
        musim = st.selectbox("Musim", ["Panas", "Dingin", "Semi", "Gugur"])
        hari = st.selectbox("Hari", ["Hari kerja", "Akhir pekan"])
        libur = st.selectbox("Hari libur", ["Bukan libur", "Libur"])
        suhu = st.number_input("Suhu (°C)", value=28.0, step=0.5)
        kelembapan = st.number_input("Kelembapan (%)", value=55.0, step=1.0)
        angin = st.number_input("Angin (m/s)", value=1.5, step=0.1)
        jarak_pandang = st.number_input("Jarak pandang (10 m)", value=1800.0, step=10.0)
        radiasi = st.number_input("Radiasi matahari (MJ/m²)", value=0.6, step=0.05)
        hujan = st.number_input("Hujan (mm)", value=0.0, step=0.1)
        salju = st.number_input("Salju (cm)", value=0.0, step=0.1)

    season_map = {"Panas": "Summer", "Dingin": "Winter", "Semi": "Spring", "Gugur": "Autumn"}
    X_row = build_input_row(
        models["scaler"], models["num_cols"], models["columns"],
        hour=jam, seasons=season_map[musim], day_type=hari, holiday=libur,
        temp=suhu, hum=kelembapan, wind=angin, vis=jarak_pandang,
        solar=radiasi, rain=hujan, snow=salju
    )
    active_model = models["rf"] if model_choice == "Random Forest" else models["ols"]
    pred = active_model.predict(X_row)[0]
    rmse_label = 210 if model_choice == "Random Forest" else 376

    with col_out:
        st.metric(f"Perkiraan sewa pada jam {jam:02d}:00", f"{pred:,.0f} sepeda".replace(",", "."))
        st.info(f"Selisih wajar sekitar ±{rmse_label} sepeda (RMSE data uji)")

        rows24 = []
        for h in range(24):
            xr = build_input_row(
                models["scaler"], models["num_cols"], models["columns"],
                hour=h, seasons=season_map[musim], day_type=hari, holiday=libur,
                temp=suhu, hum=kelembapan, wind=angin, vis=jarak_pandang,
                solar=radiasi, rain=hujan, snow=salju
            )
            rows24.append({"Jam": f"{h:02d}", "Perkiraan": max(0, active_model.predict(xr)[0])})
        df24 = pd.DataFrame(rows24)
        colors = ["#e09f3e" if int(r["Jam"]) == jam else "#a8c5bc" for _, r in df24.iterrows()]
        fig24 = px.bar(df24, x="Jam", y="Perkiraan", title="Perkiraan 24 jam dengan cuaca yang sama")
        fig24.update_traces(marker_color=colors)
        st.plotly_chart(fig24, use_container_width=True)

with tab3:
    st.subheader("Temuan dan pra-pemrosesan")
    st.markdown("""
    1. **Dua puncak di hari kerja.** Hari kerja memuncak jam 08 (1306) dan jam 18 (1724). Akhir pekan hanya satu puncak sore, jam 17 (1161).
    2. **Suhu paling berpengaruh.** Korelasi suhu 0,56, jam 0,43, kelembapan -0,20. Jam terlihat lemah karena hubungannya melengkung, bukan linear.
    3. **Jam sistem tutup bernilai nol.** 295 jam dibuang, tersisa 8.465 jam.
    4. **Suhu dan dew point hampir kembar.** Korelasi 0,914. Dew point dibuang.
    5. **Hujan dan salju hampir selalu nol** (93,9% dan 94,8% jam). Terbaca outlier tetapi itu cuaca asli, jadi tidak dibuang.
    """)

    num_cols = ["temperature", "hour", "dew_point", "solar_radiation", "visibility", "humidity", "snowfall", "rainfall", "wind_speed"]
    corr = df_op[num_cols + ["rented_bike_count"]].corr()["rented_bike_count"].drop("rented_bike_count").sort_values()
    corr_df = corr.reset_index().rename(columns={"index": "Fitur", "rented_bike_count": "Korelasi"})
    corr_df["warna"] = np.where(corr_df["Korelasi"] >= 0, "positif", "negatif")
    fig_corr = px.bar(corr_df, x="Korelasi", y="Fitur", orientation="h", color="warna",
                      color_discrete_map={"positif": "#2a9d8f", "negatif": "#b23a2b"},
                      title="Korelasi dengan jumlah sewa")
    st.plotly_chart(fig_corr, use_container_width=True)

    st.subheader("VIF (batas aman 10)")
    st.caption("Dew point dibuang, setelah itu semua VIF di bawah 3.")
    vif_df = pd.DataFrame([
        {"Fitur": "Dew point temperature(°C)", "VIF semua fitur": 116.5, "VIF tanpa dew point": "dibuang"},
        {"Fitur": "Temperature(°C)", "VIF semua fitur": 87.6, "VIF tanpa dew point": 1.6},
        {"Fitur": "Humidity(%)", "VIF semua fitur": 20.2, "VIF tanpa dew point": 2.5},
        {"Fitur": "Solar Radiation (MJ/m2)", "VIF semua fitur": 2.0, "VIF tanpa dew point": 1.9},
        {"Fitur": "Visibility (10m)", "VIF semua fitur": 1.6, "VIF tanpa dew point": 1.6},
        {"Fitur": "Wind speed (m/s)", "VIF semua fitur": 1.3, "VIF tanpa dew point": 1.3},
        {"Fitur": "Hour", "VIF semua fitur": 1.2, "VIF tanpa dew point": 1.2},
        {"Fitur": "Snowfall (cm)", "VIF semua fitur": 1.1, "VIF tanpa dew point": 1.1},
        {"Fitur": "Rainfall(mm)", "VIF semua fitur": 1.1, "VIF tanpa dew point": 1.1},
    ])
    st.dataframe(vif_df, use_container_width=True, hide_index=True)

with tab4:
    st.subheader("Hasil model")
    hasil = load_results()
    plot_df = hasil[hasil["Model"].isin(["Rata-rata (pembanding)", "OLS", "Ridge", "Lasso", "Random Forest"])].copy()
    fig_rmse = px.bar(plot_df, x="Model", y="RMSE uji", title="Data uji: 71 hari (1.697 jam)",
                      color="Model", color_discrete_map={
                          "Rata-rata (pembanding)": "#a8c5bc", "OLS": "#a8c5bc",
                          "Ridge": "#a8c5bc", "Lasso": "#a8c5bc", "Random Forest": "#e09f3e"
                      })
    st.plotly_chart(fig_rmse, use_container_width=True)

    st.markdown("""
    - **Random Forest jauh lebih akurat** (RMSE uji 210, R² 0,874) dibanding model linear (RMSE 376, R² 0,593).
    - **Model linear underfitting** (bias tinggi). OLS, Ridge, dan Lasso hampir sama, jadi regularisasi tidak membantu.
    - **Penyebab paling masuk akal:** bentuk harian yang tidak linear dan kemungkinan interaksi hari kerja × jam (belum diuji).
    - **OLS menghasilkan 158 prediksi negatif** pada data uji, Random Forest tidak ada.
    - **Keterbatasan:** data satu tahun, satu pembagian uji, dan hanya berlaku untuk jam operasional.
    """)

    st.subheader("Lima belas koefisien OLS terbesar")
    st.caption("Fitur numerik distandardisasi. Acuan: jam 00, musim Autumn, hari kerja, dan hari libur. Tanda snowfall positif karena pengaruh suhu dan musim, bukan berarti salju menaikkan sewa.")
    coef_df = load_coefs(models["ols"], models["columns"])
    coef_df["Warna"] = np.where(coef_df["Koefisien"] >= 0, "positif", "negatif")
    fig_coef = px.bar(coef_df, x="Koefisien", y="Fitur", orientation="h",
                      color="Warna", color_discrete_map={"positif": "#1f7a68", "negatif": "#b23a2b"})
    st.plotly_chart(fig_coef, use_container_width=True)

    st.subheader("Tabel lengkap model")
    st.dataframe(hasil, use_container_width=True, hide_index=True)