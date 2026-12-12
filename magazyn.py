import pandas as pd
import random
import math


def przelicz_wartosc(df):
    """Oblicza wartość zapasu każdego produktu."""

    wynik = df.copy()

    wynik["wartosc"] = (
        wynik["liczba"] * wynik["cena_jednostkowa"]
    ).round(2)

    return wynik


def generuj_towary(seed=42):
    """Generuje przykładowe towary spożywcze."""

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

    ceny = [
        round(generator.uniform(2, 30), 2)
        for _ in nazwy
    ]

    df = pd.DataFrame({
        "nazwa": nazwy,
        "liczba": liczby,
        "cena_jednostkowa": ceny
    })

    return przelicz_wartosc(df)


def przyjecie(df, nazwa, n, cena=0.0):
    """Zwiększa stan magazynowy lub dodaje nowy produkt."""

    if n < 1:
        raise ValueError("Ilość musi być większa od zera.")

    if not isinstance(nazwa, str) or not nazwa.strip():
        raise ValueError("Podaj poprawną nazwę towaru.")

    nazwa = nazwa.strip()
    wynik = df.copy()

    maska = wynik["nazwa"] == nazwa

    if maska.any():

        wynik.loc[maska, "liczba"] += n

    else:

        if not math.isfinite(cena) or cena <= 0:
            raise ValueError(
                "Cena nowego produktu musi być większa od zera."
            )

        nowy_towar = pd.DataFrame({
            "nazwa": [nazwa],
            "liczba": [n],
            "cena_jednostkowa": [round(cena, 2)],
            "wartosc": [round(n * cena, 2)]
        })

        wynik = pd.concat(
            [wynik, nowy_towar],
            ignore_index=True
        )

    return przelicz_wartosc(wynik)


def wydanie(df, nazwa, n):
    """Zmniejsza stan magazynowy produktu."""

    if n < 1:
        raise ValueError("Ilość musi być większa od zera.")

    if not isinstance(nazwa, str) or not nazwa.strip():
        raise ValueError("Podaj poprawną nazwę towaru.")

    nazwa = nazwa.strip()
    wynik = df.copy()

    maska = wynik["nazwa"] == nazwa

    if not maska.any():
        raise ValueError(
            "Nie ma takiego towaru w magazynie."
        )

    stan = wynik.loc[maska, "liczba"].iloc[0]

    if stan < n:
        raise ValueError(
            f"Za mało towaru! Dostępna ilość: {stan}."
        )

    wynik.loc[maska, "liczba"] -= n

    return przelicz_wartosc(wynik)


def zmien_cene(df, nazwa, nowa_cena):
    """Zmienia cenę wybranego produktu."""

    if not isinstance(nowa_cena, (int, float)):
        raise ValueError("Cena musi być liczbą.")

    if not math.isfinite(nowa_cena) or nowa_cena <= 0:
        raise ValueError("Cena musi być większa od zera.")

    if not isinstance(nazwa, str) or not nazwa.strip():
        raise ValueError("Podaj nazwę produktu.")

    wynik = df.copy()
    maska = wynik["nazwa"] == nazwa.strip()

    if not maska.any():
        raise ValueError("Nie znaleziono takiego produktu.")

    wynik.loc[maska, "cena_jednostkowa"] = round(
        float(nowa_cena), 2
    )

    return przelicz_wartosc(wynik)
