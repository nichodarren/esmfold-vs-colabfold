"""Dashboard hasil: ESMFold vs ColabFold.

Jalankan:  streamlit run dashboard/app.py

Semua angka dibaca dari dashboard/data/dashboard.json, yang dibangun oleh
code/tools/build_dashboard_data.py dari tabel hasil run Colab 19 Des 2026.
Aplikasi ini sengaja hanya butuh streamlit + pandas + plotly.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

DATA = Path(__file__).parent / "data"
INK, MUTE, LINE, PAPER = "#13161C", "#6B7280", "#E6E8EC", "#FFFFFF"

st.set_page_config(page_title="ESMFold vs ColabFold", page_icon="🧬", layout="wide")


# ---------------------------------------------------------------- data & style

@st.cache_data
def load() -> dict:
    d = json.loads((DATA / "dashboard.json").read_text(encoding="utf-8"))
    d["by_target"] = {p["target"]: p for p in d["proteins"]}
    return d


@st.cache_data
def structure(name: str) -> str:
    return (DATA / "structures" / f"{name}.pdb").read_text(encoding="utf-8")


D = load()
C = D["colors"]
LABELS = D["cond_labels"]
PROTEINS = D["proteins"]
ORDER = sorted(PROTEINS, key=lambda p: -p["neff80"])  # MSA tebal -> tipis

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
      html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif; }
      .block-container { padding-top: 2.2rem; max-width: 1180px; }
      h1, h2, h3 { letter-spacing: -0.02em; color: #13161C; }
      .eyebrow { font-size: .78rem; letter-spacing: .14em; text-transform: uppercase;
                 color: #6B7280; font-weight: 600; margin-bottom: .1rem; }
      .lede { font-size: 1.06rem; color: #3C4149; line-height: 1.6; max-width: 62rem; }
      .callout { border-left: 3px solid #13161C; background: #F7F8FA; padding: .9rem 1.1rem;
                 border-radius: 0 8px 8px 0; margin: .6rem 0 .2rem 0; }
      .callout .k { font-size: .74rem; letter-spacing: .12em; text-transform: uppercase;
                    color: #6B7280; font-weight: 600; }
      .callout p { margin: .3rem 0 0 0; color: #13161C; font-size: 1rem; line-height: 1.55; }
      .note { color: #6B7280; font-size: .88rem; line-height: 1.5; }
      .chip { display: inline-block; padding: .18rem .6rem; border-radius: 999px;
              font-size: .78rem; font-weight: 600; background: #F0F1F4; color: #3C4149;
              margin-right: .35rem; }
      [data-testid="stMetricValue"] { font-size: 1.9rem; }
      hr { margin: 1.4rem 0; border-color: #E6E8EC; }
      section[data-testid="stSidebar"] { background: #FBFBFC; border-right: 1px solid #E6E8EC; }
    </style>
    """,
    unsafe_allow_html=True,
)


def head(eyebrow: str, title: str, lede: str = "") -> None:
    st.markdown(f'<div class="eyebrow">{eyebrow}</div>', unsafe_allow_html=True)
    st.markdown(f"## {title}")
    if lede:
        st.markdown(f'<p class="lede">{lede}</p>', unsafe_allow_html=True)
    st.write("")


def callout(kind: str, text: str) -> None:
    st.markdown(f'<div class="callout"><span class="k">{kind}</span><p>{text}</p></div>',
                unsafe_allow_html=True)


def note(text: str) -> None:
    st.markdown(f'<p class="note">{text}</p>', unsafe_allow_html=True)


def base_layout(fig: go.Figure, height: int = 420, **kw) -> go.Figure:
    fig.update_layout(
        height=height, paper_bgcolor=PAPER, plot_bgcolor=PAPER,
        font=dict(family="Plus Jakarta Sans, Segoe UI, sans-serif", color=INK, size=13),
        margin=dict(l=10, r=20, t=40, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title_text=""),
        hoverlabel=dict(bgcolor="white", font_size=13, bordercolor=LINE),
        **kw,
    )
    fig.update_xaxes(gridcolor=LINE, zerolinecolor=LINE, linecolor=LINE)
    fig.update_yaxes(gridcolor=LINE, zerolinecolor=LINE, linecolor=LINE)
    return fig


def viewer(entries: list[tuple[str, str]], height: int = 440, key: str = "") -> None:
    """entries: (nama file struktur, gaya 3Dmol). Tampil sebagai kartun yang bisa diputar."""
    models = "\n".join(
        f'v.addModel({json.dumps(structure(name))}, "pdb"); v.setStyle({{model:-1}}, {style});'
        for name, style in entries
    )
    html = f"""
    <div id="v{key}" style="width:100%;height:{height}px;position:relative;
         border:1px solid {LINE};border-radius:10px;overflow:hidden"></div>
    <script src="https://cdn.jsdelivr.net/npm/3dmol@2.1.0/build/3Dmol-min.js"></script>
    <script>
      (function(){{
        var el = document.getElementById("v{key}");
        var v = $3Dmol.createViewer(el, {{backgroundColor: "white"}});
        {models}
        v.zoomTo({{model:0}}); v.render(); v.zoom(1.1); v.spin(false);
      }})();
    </script>
    """
    components.html(html, height=height + 8)


def ribu(n: int) -> str:
    """Angka dengan pemisah ribuan gaya Indonesia: 15972 -> 15.972."""
    return f"{n:,}".replace(",", ".")


def koma(v: float, n: int = 3) -> str:
    """Desimal gaya Indonesia: 0.866 -> 0,866."""
    return f"{v:.{n}f}".replace(".", ",")


def tm_chip(value: float) -> str:
    if value >= 0.8:
        return "lipatan benar dan rapi"
    if value >= 0.5:
        return "lipatan dasar benar"
    return "lipatan salah"


# ---------------------------------------------------------------- halaman

def page_pertanyaan() -> None:
    head("Latar", "Dua cara membaca evolusi",
         "Keduanya menebak bentuk 3D protein dari urutan asam amino, tapi sumber petunjuknya berbeda. "
         "ColabFold mencari kerabat protein di database saat diminta menebak. ESMFold tidak mencari "
         "apa pun: pengetahuan evolusi sudah tertanam di dalam modelnya. Pertanyaan kami: kapan "
         "perbedaan itu benar-benar terasa?")

    a, b, c = st.columns(3)
    with a:
        st.markdown("##### ColabFold")
        note("AlphaFold2 + pencarian MSA cepat. Butuh kerabat; mencarinya butuh waktu.")
    with b:
        st.markdown("##### ColabFold tanpa MSA")
        note("Tool yang sama, kerabatnya dicabut. Ini alat ukur kami: berapa besar sebetulnya "
             "sumbangan MSA?")
    with c:
        st.markdown("##### ESMFold")
        note("Model bahasa protein ESM-2. Satu urutan masuk, struktur keluar. Tanpa pencarian.")

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("##### Tujuh protein, dipilih supaya perbedaannya kelihatan")
    note("Diurutkan dari kerabat terbanyak ke paling sedikit. Neff80 = jumlah kerabat efektif "
         "setelah urutan yang nyaris kembar dihitung satu. Ambang kritis AlphaFold2 ada di sekitar 30.")

    rows = []
    for p in ORDER:
        n = max(p["leak_af2"] or 0, p["leak_esm"] or 0)
        rows.append({
            "Protein": p["name"], "PDB": p["pdb"], "Panjang": p["length"],
            "Kerabat efektif": ribu(p["neff80"]), "Kategori": p["category"],
            "Kerabat di data latih": ribu(n) if n else "tidak ada",
            "Alasan dipilih": p["why"],
        })
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
    note("Kolom terakhir sebelum alasan: berapa banyak protein serupa yang sudah ada di PDB "
         "sebelum tool ini dilatih. Ubiquitin sudah dilihat ratusan kali; Desain 2026 belum pernah.")

    callout("Kenapa ini penting",
            "Kalau kami hanya menguji ubiquitin, kedua tool akan tampak sama hebat. Perbedaan dua "
            "pendekatan ini hanya muncul di protein yang kerabatnya sedikit, yang bentuknya berubah-ubah, "
            "atau yang belum pernah dilihat saat pelatihan. Makanya setnya dibuat ekstrem di kedua ujung.")


def page_hasil() -> None:
    head("Hasil", "Seberapa benar tebakannya",
         "TM-score mengukur kemiripan bentuk dengan struktur asli dari eksperimen. "
         "Di atas 0,5 artinya lipatannya sudah benar; di atas 0,8 sudah rapi sampai detail.")

    pilih = st.multiselect("Kondisi yang ditampilkan", list(LABELS),
                           default=list(LABELS), format_func=lambda k: LABELS[k])
    if not pilih:
        st.info("Pilih minimal satu kondisi.")
        return

    names = [p["name"] for p in ORDER][::-1]
    fig = go.Figure()
    for key in list(LABELS):
        if key not in pilih:
            continue
        vals = [p["cond"][key]["tm"] for p in ORDER][::-1]
        fig.add_bar(y=names, x=vals, orientation="h", name=LABELS[key],
                    marker=dict(color=C[key], line=dict(color=PAPER, width=2)),
                    text=[koma(v) for v in vals], textposition="outside",
                    textfont=dict(size=12),
                    hovertemplate="%{y} · " + LABELS[key] + "<br>TM-score %{x:.3f}<extra></extra>")
    fig.add_vline(x=0.5, line=dict(color=MUTE, width=1, dash="dot"))
    fig.add_annotation(x=0.5, y=1.04, yref="paper", text="batas lipatan benar",
                       showarrow=False, font=dict(size=11, color=MUTE), xanchor="left")
    base_layout(fig, height=520, barmode="group", bargap=0.28, bargroupgap=0.08,
            legend_traceorder="reversed")
    fig.update_xaxes(range=[0, 1.08], title_text="TM-score terhadap struktur asli")
    fig.update_yaxes(gridcolor=PAPER)
    st.plotly_chart(fig, use_container_width=True)

    note("Urutan dari atas: kerabat paling banyak ke paling sedikit.")
    callout("Yang langsung terlihat",
            "Tiga hal. <b>Satu</b>, dua protein gagal total di semua kondisi: ORF8 dan Polyhedrin. "
            "<b>Dua</b>, hanya satu protein yang punya jurang besar antar kondisi, yaitu RfaH. "
            "<b>Tiga</b>, di lima protein sisanya ketiga batang praktis sama panjang. "
            "Tiga hal itu yang kami bedah di halaman berikutnya.")


def page_protein() -> None:
    head("Bedah", "Satu protein, dari dekat",
         "Pilih protein, lalu lihat tebakannya ditumpuk di atas struktur asli. "
         "Abu-abu = struktur asli dari eksperimen; berwarna = tebakan.")

    opsi = {p["target"]: f"{p['name']} · {ribu(p['neff80'])} kerabat efektif" for p in ORDER}
    target = st.selectbox("Protein", list(opsi), index=list(opsi).index("2OUG_A"),
                          format_func=lambda t: opsi[t])
    p = D["by_target"][target]

    st.markdown(f"<span class='chip'>{p['category']}</span>"
                f"<span class='chip'>{p['length']} asam amino</span>"
                f"<span class='chip'>{p['cond']['esmfold']['n_observed']} residu dinilai</span>",
                unsafe_allow_html=True)
    note(p["why"])
    st.write("")

    cols = st.columns(3)
    for col, key in zip(cols, LABELS):
        c = p["cond"][key]
        with col:
            st.markdown(f"**{LABELS[key]}**")
            viewer([(f"{target}__ref", '{cartoon:{color:"#C8CDD4"}}'),
                    (f"{target}__{key}", f'{{cartoon:{{color:"{C[key]}"}}}}')],
                   height=330, key=f"{target}_{key}")
            st.metric("TM-score", koma(c["tm"]), help=tm_chip(c["tm"]))
            note(f"RMSD {koma(c['rmsd'], 2)} Å · keyakinan rata-rata {c['plddt']:.0f}/100")

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("##### Keyakinan model di sepanjang rantai")
    note("pLDDT adalah nilai keyakinan yang dikeluarkan tool sendiri, sebelum tahu jawabannya. "
         "Di bawah 50 berarti tool itu sendiri menganggap bagian itu tidak bisa ditebak.")

    fig = go.Figure()
    for key in LABELS:
        y = p["plddt"][key]
        fig.add_scatter(x=list(range(1, len(y) + 1)), y=y, mode="lines", name=LABELS[key],
                        line=dict(color=C[key], width=2),
                        hovertemplate="posisi %{x} · pLDDT %{y:.0f}<extra></extra>")
    if target == "2OUG_A":
        fig.add_vrect(x0=100, x1=p["length"], fillcolor="#F3F4F6", line_width=0, layer="below")
        fig.add_annotation(x=131, y=98, text="domain C · bagian yang berganti lipatan",
                           showarrow=False, font=dict(size=11, color=MUTE))
    base_layout(fig, height=300)
    fig.update_xaxes(range=[1, p["length"]], title_text="posisi asam amino")
    fig.update_yaxes(range=[0, 100], title_text="pLDDT")
    st.plotly_chart(fig, use_container_width=True)

    if target == "2OUG_A":
        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown("##### RfaH dinilai per domain")
        note("RfaH punya dua bagian. Domain N selalu berbentuk sama. Domain C melipat ulang jadi "
             "bentuk yang sama sekali lain ketika protein ini bekerja. Kalau dinilai utuh, "
             "kegagalan di domain C tersamar oleh keberhasilan di domain N.")
        dom = D["rfah_domains"]
        doms = list(next(iter(dom.values())))
        fig = go.Figure()
        for key in LABELS:
            vals = [dom[LABELS[key]][d] for d in doms]
            fig.add_bar(x=doms, y=vals, name=LABELS[key],
                        marker=dict(color=C[key], line=dict(color=PAPER, width=2)),
                        text=[koma(v) for v in vals], textposition="outside",
                        hovertemplate="%{x} · " + LABELS[key] + "<br>TM %{y:.3f}<extra></extra>")
        base_layout(fig, height=380, barmode="group", bargap=0.45)
        fig.update_yaxes(range=[0, 1.0], title_text="TM-score domain")
        st.plotly_chart(fig, use_container_width=True)
        callout("Temuan",
                "ESMFold menyamai ColabFold di domain N (0,812 lawan 0,832) dan jatuh <b>hanya</b> di "
                "domain C (0,318 lawan 0,785). Jadi satu-satunya kekalahan ESMFold yang bermakna di "
                "seluruh set ini terletak persis di bagian yang paling bergantung pada sinyal "
                "koevolusi antar kerabat. Dan tanpa MSA, ColabFold justru jauh lebih hancur di kedua "
                "domain daripada ESMFold.")


def page_msa() -> None:
    head("Temuan 1", "MSA adalah bahan bakar AlphaFold2, tapi hanya kalau tangkinya penuh",
         "Kami mencabut MSA dari ColabFold dan menjalankannya lagi pada protein yang sama. "
         "Selisihnya adalah sumbangan MSA yang terukur, bukan dugaan.")

    names = [p["name"] for p in ORDER]
    drop = [p["cond"]["colabfold"]["tm"] - p["cond"]["colabfold_nomsa"]["tm"] for p in ORDER]
    neff = [p["neff80"] for p in ORDER]

    fig = go.Figure()
    fig.add_bar(x=names, y=drop, marker=dict(color=C["colabfold"], line=dict(color=PAPER, width=2)),
                text=[("+" if v >= 0 else "") + koma(v) for v in drop], textposition="outside",
                hovertemplate="%{x}<br>sumbangan MSA %{y:.3f}<extra></extra>")
    base_layout(fig, height=430, showlegend=False)
    fig.update_xaxes(ticktext=[f"{n}<br><span style='color:{MUTE};font-size:11px'>{ribu(k)} kerabat</span>"
                               for n, k in zip(names, neff)], tickvals=names)
    fig.update_yaxes(range=[-0.07, 0.72], title_text="TM dengan MSA  −  TM tanpa MSA")
    st.plotly_chart(fig, use_container_width=True)

    a, b = st.columns(2)
    with a:
        st.metric("RfaH kehilangan", "0,622")
        note("kerabat efektif 4.243")
    with b:
        st.metric("Empat protein ber-MSA tipis kehilangan", "± 0,00")
        note("kerabat efektif 1 sampai 10")

    callout("Implikasi",
            "Pada protein ber-MSA tipis, ColabFold <b>praktis sudah berjalan dalam modus sekuens "
            "tunggal</b>. Tidak ada yang bisa hilang karena memang tidak ada yang dipakai. Jadi "
            "keunggulan utama AlphaFold2 lenyap tepat di kasus yang paling butuh bantuan: protein "
            "baru, protein rancangan, protein virus yang berevolusi cepat. Di situlah ESMFold punya "
            "alasan untuk ada.")
    note("Catatan jujur: ini juga berarti ablasi MSA kami hanya bisa membuktikan sesuatu pada "
         "protein ber-MSA tebal. Pada yang tipis, hasil 'tidak berubah' memang yang diharapkan.")


def page_derau() -> None:
    head("Temuan 2", "Setara, bukan menang",
         "Setiap tool punya derau internalnya sendiri. ColabFold menghasilkan lima model yang "
         "berbeda-beda; ESMFold memberi hasil berbeda pada tiap putaran daur ulang. Selisih antar "
         "tool baru berarti kalau lebih besar daripada derau itu.")

    rows = []
    for p in ORDER:
        diff = round(p["cond"]["colabfold"]["tm"] - p["cond"]["esmfold"]["tm"], 3)
        noise = max(p["noise"]["af2_models"], p["noise"]["esm_recycles"])
        rows.append((p["name"], diff, noise, abs(diff) > noise + 1e-9))

    fig = go.Figure()
    for name, diff, noise, signif in rows[::-1]:
        fig.add_scatter(x=[-noise, noise], y=[name, name], mode="lines",
                        line=dict(color=LINE, width=9), showlegend=False, hoverinfo="skip")
    fig.add_scatter(
        x=[r[1] for r in rows[::-1]], y=[r[0] for r in rows[::-1]], mode="markers",
        marker=dict(size=13, color=[INK if r[3] else MUTE for r in rows[::-1]],
                    line=dict(color=PAPER, width=2)),
        showlegend=False,
        customdata=[[r[2]] for r in rows[::-1]],
        hovertemplate="%{y}<br>selisih ColabFold − ESMFold %{x:+.3f}"
                      "<br>derau internal ±%{customdata[0]:.3f}<extra></extra>")
    fig.add_vline(x=0, line=dict(color=MUTE, width=1))
    base_layout(fig, height=430)
    fig.update_xaxes(title_text="selisih TM-score: ColabFold − ESMFold", range=[-0.2, 0.2])
    fig.update_yaxes(gridcolor=PAPER)
    st.plotly_chart(fig, use_container_width=True)
    note("Batang abu-abu = rentang derau internal. Titik abu-abu di dalam batang berarti selisihnya "
         "tenggelam dalam derau alias setara; titik hitam di luar batang berarti selisihnya nyata. "
         "Di kanan nol = ColabFold unggul, di kiri nol = ESMFold unggul.")

    callout("Implikasi",
            "Hanya <b>RfaH</b> yang keluar dari batang derau. Enam protein lainnya harus dilaporkan "
            "sebagai <b>setara</b>. Ini membalik kesimpulan yang tadinya mau kami tulis: EntV136, "
            "Desain 2026, dan Top7 sempat terlihat sebagai 'kemenangan ESMFold', padahal selisihnya "
            "lebih kecil daripada sebaran lima model AlphaFold2 pada protein yang sama. "
            "Audit ini kami jalankan justru karena hasilnya terlihat terlalu enak dipakai.")
    note("Hipotesis awal kami, mengikuti CASP15, adalah selisihnya melebar saat MSA menipis. "
         "Dengan n = 7 dan derau sebesar ini, yang jujur adalah: tidak terbukti, dan juga tidak "
         "terbantah. Set kami tidak menunjukkannya.")


def page_cepat() -> None:
    head("Temuan 3", "Jauh lebih cepat, dan sama-sama bisa gagal",
         "Waktu ColabFold dihitung penuh: pencarian MSA ditambah inferensi, persis yang dialami "
         "pengguna. Keduanya jalan di GPU yang sama, Tesla T4 gratisan di Colab.")

    by_len = sorted(PROTEINS, key=lambda p: p["length"])
    names = [f"{p['name']} ({p['length']} aa)" for p in by_len]
    fig = go.Figure()
    for key in ("colabfold", "esmfold"):
        fig.add_bar(y=names, x=[p["cond"][key]["t_total"] for p in by_len], orientation="h",
                    name=LABELS[key], marker=dict(color=C[key], line=dict(color=PAPER, width=2)),
                    hovertemplate="%{y} · " + LABELS[key] + "<br>%{x:.0f} detik<extra></extra>")
    base_layout(fig, height=430, barmode="group", bargap=0.3)
    fig.update_xaxes(title_text="detik sampai struktur jadi")
    fig.update_yaxes(gridcolor=PAPER, autorange="reversed")
    st.plotly_chart(fig, use_container_width=True)

    rasio = [p["cond"]["colabfold"]["t_total"] / p["cond"]["esmfold"]["t_total"] for p in PROTEINS]
    a, b = st.columns(2)
    with a:
        st.metric("ESMFold lebih cepat", f"{min(rasio):.0f}-{max(rasio):.0f}x")
        note("selisihnya melebar pada protein panjang")
    with b:
        st.metric("Polyhedrin, 241 asam amino", "405 dtk lawan 15 dtk")
        note("protein terpanjang di set kami")

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("##### Dua protein mengalahkan keduanya")
    g1, g2 = st.columns(2)
    for col, t in ((g1, "7JTL_A"), (g2, "8BBT_A")):
        p = D["by_target"][t]
        with col:
            st.markdown(f"**{p['name']}** · {p['why']}")
            vals = " · ".join(f"{LABELS[k]} {koma(p['cond'][k]['tm'])}" for k in LABELS)
            note(vals)
            viewer([(f"{t}__ref", '{cartoon:{color:"#C8CDD4"}}'),
                    (f"{t}__colabfold", f'{{cartoon:{{color:"{C["colabfold"]}"}}}}')],
                  height=300, key=f"fail_{t}")

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("##### Apakah tool-nya tahu kalau sedang salah?")
    rows = []
    for p in ORDER:
        r = {"Protein": p["name"]}
        for key in ("colabfold", "esmfold"):
            r[LABELS[key]] = p["cond"][key]["calib"]["bias"]
        rows.append(r)
    df = pd.DataFrame(rows)
    st.dataframe(df, hide_index=True, use_container_width=True,
                 column_config={c: st.column_config.NumberColumn(format="%+.1f")
                                for c in df.columns if c != "Protein"})
    note("Angka = keyakinan dikurangi ketepatan sebenarnya. Negatif berarti tool terlalu merendah; "
         "positif berarti terlalu percaya diri.")
    callout("Implikasi",
            "Rata-rata keduanya justru terlalu merendah, dan selisih kalibrasi antar tool "
            "(6,8 lawan 6,5) terlalu kecil untuk disebut berbeda. Tapi lihat ORF8: di satu-satunya "
            "protein yang paling gagal, <b>keduanya terlalu percaya diri</b> (+9,1 dan +7,7). "
            "Itu kasus terburuk bagi pengguna: tool salah, dan skor keyakinannya tidak memperingatkan.")


def page_kesimpulan() -> None:
    head("Penutup", "Yang boleh kami klaim, dan yang tidak",
         "Daftar ini disusun setelah audit, bukan sebelumnya. Beberapa klaim yang tadinya kami "
         "tulis harus dicabut karena tidak lolos uji derau.")

    a, b = st.columns(2)
    with a:
        st.markdown("##### Kuat, didukung data kami")
        st.markdown(
            "1. MSA adalah sumber kekuatan AlphaFold2, terbukti lewat ablasi: RfaH turun 0,622.\n"
            "2. Pada protein ber-MSA tipis, ColabFold praktis sudah berjalan tanpa MSA.\n"
            "3. ESMFold setara ColabFold di 6 dari 7 protein; kalah jelas hanya di RfaH, "
            "dan hanya di domain yang berganti lipatan.\n"
            "4. Ubiquitin tanpa MSA tetap 0,958: bukti kasatmata adanya kebocoran data latih.\n"
            "5. ESMFold 26–58× lebih cepat, dan selisihnya melebar pada protein panjang.\n"
            "6. Keduanya gagal pada ORF8 dan Polyhedrin, dan terlalu percaya diri di ORF8.")
    with b:
        st.markdown("##### Tidak bisa kami simpulkan")
        st.markdown(
            "1. Arah perubahan selisih terhadap kedalaman MSA. Derau lebih besar daripada efeknya.\n"
            "2. Perbedaan kalibrasi pLDDT antar tool. Tidak terdeteksi.\n"
            "3. Mana yang 'lebih baik' secara umum. Pertanyaannya memang salah.")
        st.markdown("##### Keterbatasan")
        note("n = 7 protein, satu seed, satu kali run. · ESMFold memberi satu model, ColabFold "
             "lima; kami memakai rank-1, yang didapat pengguna biasa, bukan yang terbaik. · Derau "
             "diukur dari dua sumber berbeda jenis, jadi hanya perkiraan kasar. · Cabang validasi "
             "ke server resmi ESM tidak bisa menguji 4 protein baru karena API-nya dimatikan "
             "19 Desember 2026.")

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("##### Jadi, pilih yang mana?")
    x, y = st.columns(2)
    with x:
        st.markdown(f"<span class='chip' style='background:{C['colabfold']}20'>ColabFold</span>",
                    unsafe_allow_html=True)
        note("Kalau proteinnya punya banyak kerabat, dan akurasi tiap residu lebih penting "
             "daripada waktu. Juga kalau bentuknya diketahui bergantung pada pasangan kontak yang "
             "halus, seperti domain C RfaH.")
    with y:
        st.markdown(f"<span class='chip' style='background:{C['esmfold']}20'>ESMFold</span>",
                    unsafe_allow_html=True)
        note("Kalau kerabatnya sedikit atau tidak ada, atau proteinnya ribuan sehingga waktu jadi "
             "penentu. Pada set kami, akurasinya setara di enam dari tujuh protein dengan ongkos "
             "sepersekian puluh.")

    st.markdown("<hr>", unsafe_allow_html=True)
    with st.expander("Uji konsistensi yang kami jalankan sebelum memakai angka-angka ini"):
        cc = pd.DataFrame(D["consistency"])[["target", "check", "tm_score", "mean_abs_dplddt",
                                             "passed"]]
        cc.columns = ["Protein", "Pemeriksaan", "TM", "Selisih pLDDT", "Lolos"]
        st.dataframe(cc, hide_index=True, use_container_width=True)
        note("Selain ini: TM-score kami dihitung ulang dengan pengoptimal numerik mandiri pada 15 "
             "pasang struktur, selisih maksimum 0,0015; pencocokan urutan terhadap struktur acuan "
             "dicek persis untuk ketujuh protein; dan runtuhnya ColabFold tanpa MSA diuji ulang "
             "dengan model terbaik dari lima, bukan rank-1, dan tetap runtuh.")


PAGES = [
    ("Dua cara membaca evolusi", page_pertanyaan),
    ("Hasil: seberapa benar", page_hasil),
    ("Bedah satu protein", page_protein),
    ("Temuan 1 · MSA", page_msa),
    ("Temuan 2 · setara", page_derau),
    ("Temuan 3 · cepat & gagal", page_cepat),
    ("Kesimpulan", page_kesimpulan),
]

# ---------------------------------------------------------------- navigasi

if "page" not in st.session_state:
    st.session_state.page = 0

with st.sidebar:
    st.markdown("### Protein Modeling")
    note("ESMFold lawan ColabFold · hasil run 7 protein di Colab T4")
    st.write("")
    for i, (label, _) in enumerate(PAGES):
        if st.button(f"{i + 1}.  {label}", key=f"nav{i}", use_container_width=True,
                     type="primary" if i == st.session_state.page else "secondary"):
            st.session_state.page = i
            st.rerun()
    st.write("")
    note(f"Data dibangun {D['built']} dari analysis/tables. "
         "Semua angka berasal dari run kami sendiri.")

PAGES[st.session_state.page][1]()

st.markdown("<hr>", unsafe_allow_html=True)
prev, mid, nxt = st.columns([1, 3, 1])
with prev:
    if st.session_state.page > 0 and st.button("← Sebelumnya", use_container_width=True):
        st.session_state.page -= 1
        st.rerun()
with mid:
    st.markdown(f"<p class='note' style='text-align:center'>"
                f"{st.session_state.page + 1} dari {len(PAGES)}</p>", unsafe_allow_html=True)
with nxt:
    if st.session_state.page < len(PAGES) - 1 and st.button("Berikutnya →",
                                                            use_container_width=True):
        st.session_state.page += 1
        st.rerun()
