import streamlit as st
import pandas as pd

from magazyn import generuj_towary, przyjecie, wydanie


# --------------------------------------------------
# KONFIGURACJA APLIKACJI
# --------------------------------------------------

st.set_page_config(
    page_title="Magazyn spożywczy",
    page_icon="📦",
    layout="wide"
)

st.title("📦 SYSTEM ZARZĄDZANIA MAGAZYNEM SPOŻYWCZYM")

st.write(
    "Panel zarządzania stanami magazynowymi, "
    "przyjęciami, wydaniami i rotacją towarów."
)


# --------------------------------------------------
# INICJALIZACJA DANYCH W PAMIĘCI SESJI
# --------------------------------------------------

if "towary" not in st.session_state:
    st.session_state.towary = generuj_towary(seed=42)

if "historia" not in st.session_state:
    st.session_state.historia = []


# --------------------------------------------------
# DASHBOARD - WSKAŹNIKI MAGAZYNOWE
# --------------------------------------------------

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
    "Liczba wszystkich sztuk",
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


# --------------------------------------------------
# OSTRZEŻENIA O NISKICH STANACH MAGAZYNOWYCH
# --------------------------------------------------

st.header("⚠️ Kontrola stanów magazynowych")

niskie_stany = towary[
    towary["liczba"] < 10
].copy()

if not niskie_stany.empty:

    st.warning(
        "Uwaga! Niektóre produkty mają mniej niż "
        "10 sztuk. Należy uzupełnić ich stan magazynowy!"
    )

    st.dataframe(
        niskie_stany,
        use_container_width=True,
        hide_index=True
    )

else:

    st.success(
        "Wszystkie produkty mają stan magazynowy "
        "wynoszący co najmniej 10 sztuk."
    )


st.divider()


# --------------------------------------------------
# ROTACJA TOWARÓW
# --------------------------------------------------

st.header("📈 Rotacja towarów")

historia = pd.DataFrame(st.session_state.historia)

if not historia.empty:

    wydania = historia[
        historia["operacja"] == "Wydanie"
    ]

    if not wydania.empty:

        rotacja = (
            wydania.groupby("nazwa")["ilosc"]
            .sum()
            .reset_index()
        )

        rotacja = rotacja.sort_values(
            "ilosc",
            ascending=False
        )

        st.caption(
            "Rotacja przedstawia łączną liczbę sztuk "
            "wydanych z magazynu od początku sesji."
        )

        st.bar_chart(
            rotacja.set_index("nazwa")["ilosc"],
            x_label="Produkt",
            y_label="Liczba wydanych sztuk",
            color="#2E8B57"
        )

    else:

        st.info(
            "Brak wydań. Wykres pojawi się po pierwszej "
            "operacji wydania towaru."
        )

else:

    st.info(
        "Brak historii operacji. Wykres pojawi się "
        "po wykonaniu pierwszej operacji."
    )


st.divider()


# --------------------------------------------------
# RANKING TOP 5 SPRZEDAJĄCYCH SIĘ PRODUKTÓW
# --------------------------------------------------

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
        )

        ranking = ranking.sort_values(
            "ilosc",
            ascending=False
        ).head(5)

        ranking = ranking.reset_index(drop=True)

        ranking.index = ranking.index + 1

        ranking.index.name = "Miejsce"

        ranking = ranking.rename(
            columns={
                "nazwa": "Produkt",
                "ilosc": "Liczba wydanych sztuk"
            }
        )

        st.dataframe(
            ranking,
            use_container_width=True
        )

    else:

        st.info("Nie ma jeszcze produktów w rankingu.")

else:

    st.info("Ranking pojawi się po pierwszym wydaniu.")


st.divider()


# --------------------------------------------------
# FORMULARZ PRZYJĘCIA I WYDANIA TOWARÓW
# --------------------------------------------------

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
        "Cena jednej sztuki (zł) - dla nowego produktu",
        min_value=0.01,
        value=5.00,
        step=0.50
    )

    zatwierdz = st.form_submit_button(
        "Zatwierdź operację",
        use_container_width=True
    )


# --------------------------------------------------
# OBSŁUGA OPERACJI
# --------------------------------------------------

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

        # Zapis operacji w historii sesji
        st.session_state.historia.append({
            "operacja": operacja,
            "nazwa": nazwa.strip(),
            "ilosc": int(ilosc)
        })

        st.success(
            f"Operacja {operacja.lower()} została wykonana poprawnie."
        )

        # Odświeżenie aplikacji i dashboardu
        st.rerun()

    except ValueError as blad:

        st.error(str(blad))


st.divider()


# --------------------------------------------------
# AKTUALNA TABELA MAGAZYNOWA
# --------------------------------------------------

st.header("📋 Aktualny stan magazynowy")

st.dataframe(
    st.session_state.towary,
    use_container_width=True,
    hide_index=True,
    column_config={
        "nazwa": st.column_config.TextColumn(
            "Nazwa produktu"
        ),
        "liczba": st.column_config.NumberColumn(
            "Stan magazynowy",
            format="%d szt."
        ),
        "cena_jednostkowa": st.column_config.NumberColumn(
            "Cena za sztukę",
            format="%.2f zł"
        ),
        "wartosc": st.column_config.NumberColumn(
            "Wartość zapasu",
            format="%.2f zł"
        )
    }
)


# --------------------------------------------------
# HISTORIA OPERACJI
# --------------------------------------------------

with st.expander("📑 Historia operacji magazynowych"):

    if st.session_state.historia:

        historia_tabela = pd.DataFrame(
            st.session_state.historia
        )

        historia_tabela = historia_tabela.rename(
            columns={
                "operacja": "Rodzaj operacji",
                "nazwa": "Produkt",
                "ilosc": "Ilość sztuk"
            }
        )

        st.dataframe(
            historia_tabela,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("Brak zarejestrowanych operacji.")
