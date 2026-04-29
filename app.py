import streamlit as st
import pandas as pd

st.title("Robot Süpürge Başlangıç Analizi")

satir = st.number_input("Oda satır sayısı", min_value=2, max_value=20, value=6)
sutun = st.number_input("Oda sütun sayısı", min_value=2, max_value=20, value=5)

st.write("Karelere tıklayarak eşya/engel işaretle:")

if "engeller" not in st.session_state:
    st.session_state.engeller = set()

def hucre_degistir(i, j):
    if (i, j) in st.session_state.engeller:
        st.session_state.engeller.remove((i, j))
    else:
        st.session_state.engeller.add((i, j))

for i in range(satir):
    cols = st.columns(sutun)
    for j in range(sutun):
        with cols[j]:
            sembol = "⬛" if (i, j) in st.session_state.engeller else "⬜"
            st.button(
                sembol,
                key=f"cell_{i}_{j}",
                on_click=hucre_degistir,
                args=(i, j),
                use_container_width=True
            )

engeller = st.session_state.engeller


def komsular(konum):
    r, c = konum
    adaylar = [
        (r-1, c),
        (r, c+1),
        (r, c-1),
        (r+1, c)
    ]
    return [
        x for x in adaylar
        if 0 <= x[0] < satir and 0 <= x[1] < sutun and x not in engeller
    ]


def puan_hesapla(baslangic):
    boslar = {
        (i, j)
        for i in range(satir)
        for j in range(sutun)
        if (i, j) not in engeller
    }

    ziyaret = {k: 0 for k in boslar}
    konum = baslangic
    ziyaret[konum] = 1
    rota = [konum]

    while any(ziyaret[k] == 0 for k in boslar):
        k_list = komsular(konum)

        if len(k_list) == 0:
            return "Ulaşılamaz"

        ziyaret_edilmemis = [k for k in k_list if ziyaret[k] == 0]

        if ziyaret_edilmemis:
            for aday in [
                (konum[0]-1, konum[1]),
                (konum[0], konum[1]+1),
                (konum[0], konum[1]-1),
                (konum[0]+1, konum[1])
            ]:
                if aday in ziyaret_edilmemis:
                    yeni = aday
                    break
        else:
            min_deger = min(ziyaret[k] for k in k_list)
            adaylar = [k for k in k_list if ziyaret[k] == min_deger]

            for aday in [
                (konum[0]+1, konum[1]),
                (konum[0], konum[1]-1),
                (konum[0], konum[1]+1),
                (konum[0]-1, konum[1])
            ]:
                if aday in adaylar:
                    yeni = aday
                    break

        konum = yeni
        ziyaret[konum] += 1
        rota.append(konum)

        if len(rota) > satir * sutun * 100:
            return "Ulaşılamaz"

    return len(rota)


if st.button("Puanları Hesapla"):
    tablo = []
    sonuc_listesi = []

    for i in range(satir):
        satir_liste = []
        for j in range(sutun):
            if (i, j) in engeller:
                satir_liste.append("X")
            else:
                puan = puan_hesapla((i, j))
                satir_liste.append(puan)
                if isinstance(puan, int):
                    sonuc_listesi.append(((i+1, j+1), puan))
        tablo.append(satir_liste)

    df = pd.DataFrame(
        tablo,
        index=[f"{i+1}. satır" for i in range(satir)],
        columns=[f"{j+1}. sütun" for j in range(sutun)]
    )

    st.subheader("Puan Tablosu")
    st.dataframe(df)

    if sonuc_listesi:
        sirali = sorted(sonuc_listesi, key=lambda x: x[1])
        st.subheader("En düşük 5 başlangıç noktası")
        for koordinat, puan in sirali[:5]:
            st.write(f"{koordinat} → {puan} puan")