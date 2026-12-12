import streamlit as st
import pandas as pd

from datetime import datetime, timedelta

from magazyn import (
    generuj_towary,
    przyjecie,
    wydanie,
    zmien_cene
)


# ==================================================
# KONFIGURACJA APLIKACJI
# ==================================================

st.set_page_config(
    page_title="Magazyn spożywczy",
    page_icon="📦",
    layout="wide"
)

st.title("📦 SYSTEM ZARZĄDZANIA MAGAZYNEM SPOŻYWCZYM")

st.write(
    "Zarządzanie stanami magazynowymi, cenami, "
    "przyjęciami, wydaniami i rotacją produktów."
)


# ==================================================
# INICJALIZACJA PAMIĘCI SESJI
# ==================================================

if "towary" not in st.session_state:
    st.session_state.towary = generuj_towary(seed=42)

if "historia" not in st.session_state:
    st.session_state.historia = []

if "historia_cen" not in st.session_state:

    teraz = datetime.now()

    st.session_state.historia_cen = []

    for _, produkt in st.session_state.towary.iterrows():

        st.session_state.historia_cen.append({
            "nazwa": produkt["nazwa"],
            "cena": float(produkt["cena_jednostkowa"]),
            "data": teraz
        })


# ==================================================
# DASHBOARD - PODSTAWOWE WSKAŹNIKI
# ==================================================

st.header("📊 Dashboard magazynowy")

towary = st.session_state.towary

liczba_produktow = len(towary)
liczba_sztuk = int(towary["liczba"].sum())
wartosc_magazynu = float(towary["wartosc"].sum())

liczba_niskich_stanow = int(
    (towary["liczba"] < 10).sum()
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Rodzaje produktów",
    liczba_produktow
)

col2.metric(
    "Liczba sztuk",
    liczba_sztuk
)

col3.metric(
    "Wartość magazynu",
    f"{wartosc_magazynu:,.2f} zł"
)

col4.metric(
    "Niskie stany",
    liczba_niskich_stanow
)


st.divider()


# ==================================================
# NISKIE STANY MAGAZYNOWE
# ==================================================

st.header("⚠️ Kontrola stanów magazynowych")

niskie_stany = towary[
    towary["liczba"] < 10
].copy()

if not niskie_stany.empty:

    st.warning(
        "Uwaga! Produkty ze stanem poniżej 10 sztuk "
        "wymagają uzupełnienia."
    )

    st.dataframe(
        niskie_stany,
        use_container_width=True,
        hide_index=True
    )

else:

    st.success("Wszystkie stany magazynowe są prawidłowe.")


st.divider()


# ==================================================
# SORTOWANIE STANÓW MAGAZYNOWYCH
# ==================================================

st.header("📋 Stan magazynowy i sortowanie")

col1, col2 = st.columns(2)

with col1:

    sortowanie = st.selectbox(
        "Sortuj według:",
        [
            "nazwa",
            "liczba",
            "cena_jednostkowa",
            "wartosc"
        ],
        format_func=lambda x: {
            "nazwa": "Nazwa produktu",
            "liczba": "Stan magazynowy",
            "cena_jednostkowa": "Cena jednostkowa",
            "wartosc": "Wartość zapasu"
        }[x]
    )

with col2:

    kierunek = st.selectbox(
        "Kolejność:",
        ["Rosnąco", "Malejąco"]
    )

posortowane = st.session_state.towary.sort_values(
    by=sortowanie,
    ascending=(kierunek == "Rosnąco")
)

st.dataframe(
    posortowane,
    use_container_width=True,
    hide_index=True,
    column_config={
        "nazwa": st.column_config.TextColumn(
            "Produkt"
        ),
        "liczba": st.column_config.NumberColumn(
            "Stan magazynowy",
            format="%d szt."
        ),
        "cena_jednostkowa": st.column_config.NumberColumn(
            "Cena jednostkowa",
            format="%.2f zł"
        ),
        "wartosc": st.column_config.NumberColumn(
            "Wartość zapasu",
            format="%.2f zł"
        )
    }
)


st.divider()


# ==================================================
# PRZYJĘCIE I WYDANIE TOWARÓW
# ==================================================

st.header("📦 Operacje magazynowe")

with st.form("formularz_magazynowy"):

    nazwa = st.text_input(
        "Towar",
        placeholder="Np. Mleko"
    )

    ilosc = st.number_input(
        "Ilość sztuk",
        min_value=1,
        value=1,
        step=1
    )

    operacja = st.radio(
        "Rodzaj operacji",
        ["Przyjęcie", "Wydanie"],
        horizontal=True
    )

    cena = st.number_input(
        "Cena jednostkowa nowego produktu (zł)",
        min_value=0.01,
        value=5.00,
        step=0.50
    )

    zatwierdz = st.form_submit_button(
        "Zatwierdź operację",
        use_container_width=True
    )


if zatwierdz:

    try:

        if operacja == "Przyjęcie":

            st.session_state.towary = przyjecie(
                st.session_state.towary,
                nazwa,
                int(ilosc),
                float(cena)
            )

        else:

            st.session_state.towary = wydanie(
                st.session_state.towary,
                nazwa,
                int(ilosc)
            )

        st.session_state.historia.append({
            "operacja": operacja,
            "nazwa": nazwa.strip(),
            "ilosc": int(ilosc),
            "data": datetime.now()
        })

        st.success("Operacja wykonana poprawnie.")

        st.rerun()

    except ValueError as blad:

        st.error(str(blad))


st.divider()


# ==================================================
# ZMIANA CENY PRODUKTU
# ==================================================

st.header("💰 Zarządzanie cenami produktów")

lista_towarow = st.session_state.towary["nazwa"].tolist()

with st.form("formularz_ceny"):

    wybrany_towar = st.selectbox(
        "Wybierz produkt",
        lista_towarow,
        key="wybor_ceny"
    )

    aktualna_cena = float(
        st.session_state.towary.loc[
            st.session_state.towary["nazwa"] == wybrany_towar,
            "cena_jednostkowa"
        ].iloc[0]
    )

    st.info(
        f"Aktualna cena produktu: {aktualna_cena:.2f} zł"
    )

    nowa_cena = st.number_input(
        "Nowa cena jednostkowa (zł)",
        min_value=0.01,
        value=max(0.01, aktualna_cena),
        step=0.50,
        format="%.2f"
    )

    zmien = st.form_submit_button(
        "Zmień cenę produktu",
        use_container_width=True
    )


if zmien:

    try:

        st.session_state.towary = zmien_cene(
            st.session_state.towary,
            wybrany_towar,
            float(nowa_cena)
        )

        st.session_state.historia_cen.append({
            "nazwa": wybrany_towar,
            "cena": float(nowa_cena),
            "data": datetime.now()
        })

        st.success(
            f"Cena produktu {wybrany_towar} została zmieniona."
        )

        st.rerun()

    except ValueError as blad:

        st.error(str(blad))


st.divider()


# ==================================================
# WYKRES HISTORII CEN
# ==================================================

st.header("📈 Historia cen wybranego produktu")

lista_towarow = st.session_state.towary["nazwa"].tolist()

produkt_wykresu = st.selectbox(
    "Wybierz produkt do analizy ceny",
    lista_towarow,
    key="produkt_wykresu"
)

okres = st.selectbox(
    "Wybierz okres analizy",
    [
        "Cała historia",
        "Ostatnie 7 dni",
        "Ostatnie 30 dni",
        "Ostatnie 90 dni"
    ]
)

historia_cen = pd.DataFrame(
    st.session_state.historia_cen
)

dane_cen = historia_cen[
    historia_cen["nazwa"] == produkt_wykresu
].copy()

if not dane_cen.empty:

    if okres != "Cała historia":

        dni = {
            "Ostatnie 7 dni": 7,
            "Ostatnie 30 dni": 30,
            "Ostatnie 90 dni": 90
        }[okres]

        data_od = datetime.now() - timedelta(days=dni)

        dane_cen = dane_cen[
            dane_cen["data"] >= data_od
        ]

    dane_cen = dane_cen.sort_values("data")

    if not dane_cen.empty:

        dane_cen = dane_cen.set_index("data")

        st.line_chart(
            dane_cen[["cena"]],
            color="#9333EA",
            x_label="Data zmiany ceny",
            y_label="Cena jednostkowa (zł)"
        )

        st.metric(
            "Aktualna cena",
            f"{float(dane_cen['cena'].iloc[-1]):.2f} zł"
        )

        st.dataframe(
            dane_cen.reset_index(),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "Brak zmian cen w wybranym okresie."
        )


st.divider()


# ==================================================
# WYKRES ROTACJI TOWARÓW
# ==================================================

st.header("📊 Rotacja towarów")

historia = pd.DataFrame(
    st.session_state.historia
)

if not historia.empty:

    wydania = historia[
        historia["operacja"] == "Wydanie"
    ]

    if not wydania.empty:

        rotacja = (
            wydania.groupby("nazwa")["ilosc"]
            .sum()
            .reset_index()
            .sort_values("ilosc", ascending=False)
        )

        st.bar_chart(
            rotacja.set_index("nazwa")["ilosc"],
            color="#16A34A",
            x_label="Produkt",
            y_label="Liczba wydanych sztuk"
        )

    else:

        st.info("Brak danych o wydaniach produktów.")

else:

    st.info("Wykres pojawi się po pierwszym wydaniu.")


st.divider()


# ==================================================
# RANKING TOP 5
# ==================================================

st.header("🏆 TOP 5 najczęściej wydawanych produktów")

if not historia.empty:

    wydania = historia[
        historia["operacja"] == "Wydanie"
    ]

    if not wydania.empty:

        ranking = (
            wydania.groupby("nazwa")["ilosc"]
            .sum()
            .reset_index()
            .sort_values(
                "ilosc",
                ascending=False
            )
            .head(5)
        )

        st.bar_chart(
            ranking.set_index("nazwa")["ilosc"],
            color="#F59E0B",
            x_label="Produkt",
            y_label="Liczba wydanych sztuk"
        )

        st.dataframe(
            ranking.rename(columns={
                "nazwa": "Produkt",
                "ilosc": "Liczba wydanych sztuk"
            }),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("Brak produktów w rankingu.")

else:

    st.info("Ranking pojawi się po pierwszym wydaniu.")


st.divider()


# ==================================================
# HISTORIA OPERACJI
# ==================================================

with st.expander("📑 Historia operacji magazynowych"):

    if not historia.empty:

        st.dataframe(
            historia,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("Brak zarejestrowanych operacji.")
