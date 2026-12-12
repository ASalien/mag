import pandas as pd
import random


def generuj_towary(seed=42):
    """
    Generuje przykładowe towary spożywcze.
    Dane są powtarzalne dzięki zastosowaniu seed.
    """

    generator = random.Random(seed)

    nazwy = [
        "Mleko",
        "Chleb",
        "Masło",
        "Ser żółty",
        "Jogurt naturalny",
        "Jabłka",
        "Ryż",
        "Makaron"
    ]

    liczby = [
        generator.randint(0, 100)
        for _ in nazwy
    ]

    df = pd.DataFrame({
        "nazwa": nazwy,
        "liczba": liczby
    })

    return df


def przyjecie(df, nazwa, n):
    """
    Zwiększa stan magazynowy wybranego towaru.
    Zwraca nowy DataFrame.
    """

    if n < 1:
        raise ValueError("Ilość musi być większa od zera.")

    if not isinstance(nazwa, str) or not nazwa.strip():
        raise ValueError("Podaj poprawną nazwę towaru.")

    wynik = df.copy()

    # Sprawdzenie, czy towar już znajduje się w magazynie
    maska = wynik["nazwa"] == nazwa

    if maska.any():
        wynik.loc[maska, "liczba"] += n
    else:
        # Dopisanie nowego towaru
        nowy_towar = pd.DataFrame({
            "nazwa": [nazwa],
            "liczba": [n]
        })

        wynik = pd.concat(
            [wynik, nowy_towar],
            ignore_index=True
        )

    return wynik


def wydanie(df, nazwa, n):
    """
    Zmniejsza stan magazynowy wybranego towaru.
    Zwraca nowy DataFrame.
    """

    if n < 1:
        raise ValueError("Ilość musi być większa od zera.")

    if not isinstance(nazwa, str) or not nazwa.strip():
        raise ValueError("Podaj poprawną nazwę towaru.")

    wynik = df.copy()

    maska = wynik["nazwa"] == nazwa

    # Sprawdzenie, czy towar istnieje
    if not maska.any():
        raise ValueError("Nie ma takiego towaru w magazynie.")

    # Sprawdzenie dostępnej ilości
    stan = wynik.loc[maska, "liczba"].iloc[0]

    if stan < n:
        raise ValueError(
            f"Za mało towaru! Dostępna ilość: {stan}."
        )

    # Zmniejszenie stanu magazynowego
    wynik.loc[maska, "liczba"] -= n

    # Towar pozostaje w tabeli nawet przy stanie 0
    return wynik
