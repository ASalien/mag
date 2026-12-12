import streamlit as st
from magazyn import generuj_towary, przyjecie, wydanie


# Konfiguracja strony
st.set_page_config(
    page_title="Magazyn spożywczy",
    page_icon="📦",
    layout="centered"
)


# Tytuł aplikacji
st.title("📦 Magazyn towarów spożywczych")

st.write(
    "Aplikacja do kontrolowania stanów magazynowych, "
    "przyjmowania i wydawania produktów spożywczych."
)


# Inicjalizacja danych tylko raz na sesję
if "towary" not in st.session_state:
    st.session_state.towary = generuj_towary(seed=42)


# Formularz operacji magazynowych
st.subheader("Operacje magazynowe")

with st.form("formularz_magazynowy"):

    nazwa = st.text_input(
        "Towar",
        placeholder="Np. Mleko"
    )

    ilosc = st.number_input(
        "Ilość",
        min_value=1,
        step=1,
        value=1
    )

    operacja = st.radio(
        "Rodzaj operacji",
        ["Przyjęcie", "Wydanie"]
    )

    zatwierdz = st.form_submit_button(
        "Zatwierdź operację"
    )


# Obsługa formularza
if zatwierdz:

    try:
        if operacja == "Przyjęcie":

            st.session_state.towary = przyjecie(
                st.session_state.towary,
                nazwa.strip(),
                int(ilosc)
            )

            st.success(
                f"Przyjęto {ilosc} szt. produktu: {nazwa}."
            )

        elif operacja == "Wydanie":

            st.session_state.towary = wydanie(
                st.session_state.towary,
                nazwa.strip(),
                int(ilosc)
            )

            st.success(
                f"Wydano {ilosc} szt. produktu: {nazwa}."
            )

    except ValueError as blad:
        st.error(str(blad))


# Aktualny stan magazynowy
st.divider()

st.subheader("Aktualny stan magazynowy")

st.dataframe(
    st.session_state.towary,
    use_container_width=True,
    hide_index=True
)


# Podsumowanie magazynu
st.subheader("Podsumowanie")

liczba_towarow = len(st.session_state.towary)

liczba_sztuk = int(
    st.session_state.towary["liczba"].sum()
)

col1, col2 = st.columns(2)

with col1:
    st.metric(
        "Liczba rodzajów towarów",
        liczba_towarow
    )

with col2:
    st.metric(
        "Łączna liczba sztuk",
        liczba_sztuk
    )
