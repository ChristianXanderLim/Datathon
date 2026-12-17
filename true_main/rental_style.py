import json
from urllib.parse import quote
import streamlit as st

def paint():
    #page color design
    # hiding the header also hid the button to get the sidebar back. very clever of us
    st.markdown("""
    <style>
        :root {
            --immersive-black: #090909;
            --immersive-gray: #5b5b58;
            --immersive-white: #f4f1e8;
        }

        html,
        body,
        [data-testid="stApp"],
        [data-testid="stAppViewContainer"],
          [data-testid="stMain"] {
            background: linear-gradient(
                180deg,
                #f2f0e8 0%,
                #d9d8d1 18%,
                #aaa9a3 38%,
                #555552 62%,
                #1b1b1a 82%,
                 var(--immersive-black) 100%
            ) fixed !important;
        }


    [data-testid="stMain"] {color:#f4f1e8}
    .st-key-report {background:rgba(7,9,7,.87);padding:1.1rem 1.4rem 1.5rem;border-radius:18px;border:1px solid #ffffff25}
    [data-testid="stMetric"] {box-shadow:0 12px 28px #09090924}
    header[data-testid="stHeader"] button {color:#171715}
    @media(max-width:600px){.st-key-report{padding:.6rem}}

    header[data-testid="stHeader"] {background:transparent;z-index:990;visibility:visible}
    [data-testid="stSidebarCollapsedControl"],[data-testid="collapsedControl"] {
        visibility:visible!important;opacity:1!important;pointer-events:auto!important;
        color:#eee5c8!important;background:#272725;border-radius:10px}
    [data-testid="stSidebarCollapsedControl"] button,[data-testid="collapsedControl"] button {
        color:#eee5c8!important;opacity:1!important;visibility:visible!important}
    [data-testid="stSidebar"] {background:rgba(7,9,7,.88);border-right:1px solid #50504d;color:#f4f1e8}
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {color:#eee5c8;font-weight:500}
    [data-testid="stMainBlockContainer"] {padding:4.4rem 3.5vw 4rem;max-width:1550px}
    [data-testid="stMain"] h2,[data-testid="stMain"] h3 {letter-spacing:-.035em;color:#f4f1e8}
    [data-testid="stMain"] h3 {font-size:1.22rem}
    [data-testid="stCaptionContainer"] p {color:#d9d8d1}
    [data-testid="stMetric"] {background:rgba(7,9,7,.78);border:1px solid #50504d;
        padding:15px 18px;border-radius:15px;min-height:108px;color:#f4f1e8}
    [data-testid="stMetricLabel"] p {color:#d9d8d1;font-size:.86rem}
    [data-testid="stMetricValue"] {font-size:clamp(1.45rem,2vw,2.05rem);font-weight:600;letter-spacing:-.04em}
    [data-baseweb="tab-list"] {gap:1.4rem}
    [data-baseweb="tab"] {color:#d9d8d1}
    [data-baseweb="tab"][aria-selected="true"] {color:#eee5c8}
    [data-baseweb="tab-highlight"] {background:#eee5c8}
    .rt-brand {display:flex;gap:10px;align-items:center;font-size:1.36rem;font-weight:700;letter-spacing:-.04em;margin-bottom:8px}
    .rt-brand i {width:26px;height:25px;background:#eee5c8;clip-path:polygon(0 100%,0 52%,26% 52%,26% 100%,37% 100%,37% 24%,63% 24%,63% 100%,74% 100%,74% 0,100% 0,100% 100%)}
    .st-key-summary {background:rgba(7,9,7,.82);border-radius:16px;padding:16px 0}
    .st-key-summary [data-testid="stMetric"] {background:transparent;border:0;
        border-radius:0;box-shadow:none;min-height:0;padding:0 1.2rem}
    .st-key-summary [data-testid="stHorizontalBlock"] {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0}
    .st-key-summary [data-testid="stColumn"] {width:100%;min-width:0;border-left:1px solid #ffffff30}
    .st-key-summary [data-testid="stColumn"]:first-child {border:0}
    .rt-item {margin:12px 0 16px}
    .rt-line {display:flex;justify-content:space-between;font-size:.9rem;gap:8px}
    .rt-line b {color:#eee5c8;font-variant-numeric:tabular-nums}
    .rt-track {margin-top:6px;background:#50504d;border-radius:6px;height:6px}
    .rt-fill {background:#eee5c8;height:6px;border-radius:6px}
    @media(max-width:1050px){
    .st-key-summary [data-testid="stHorizontalBlock"] {grid-template-columns:repeat(2,minmax(0,1fr));row-gap:14px}
    .st-key-summary [data-testid="stColumn"]:nth-child(odd) {border:0}
    .st-key-summary [data-testid="stMetric"] {padding:0 .7rem}
    .st-key-summary [data-testid="stMetricLabel"] p {font-size:.76rem}
    [data-testid="stMainBlockContainer"] {padding:4.25rem 1rem 2rem}
    [data-testid="stMetric"] {min-height:0;padding:10px 14px}
    [data-baseweb="tab-list"] {gap:1rem}
    }
    </style>
    """,unsafe_allow_html=True)

# end of style
#end of design

#wiki images
NEIGHBORHOOD_IMAGES = {
    "ANG MO KIO": "Ang Mo Kio Avenue 8.jpg",
    "BEDOK": "North-eastern shore of Bedok Reservoir.jpg",
    "BISHAN": "Bishan HDB apartment block 501.jpg",
    "BUKIT BATOK": "Little Guilin.jpg",
    "BUKIT MERAH": "Singapore Harbourfront 2010.JPG",
    "BUKIT PANJANG": "Bukit Panjang Park.jpg",
    "BUKIT TIMAH": "国家初级学院.JPG",
    "CENTRAL": "Marina Bay Singapore-3499.jpg",
    "CHOA CHU KANG": "Choa Chu Kang, Singapore - 1996.jpg",
    "CLEMENTI": "Clementi HDB 2.JPG",
    "GEYLANG": "Geylang-Road-By-Night-2008.jpg",
    "HOUGANG": "Hougang Central, Oct 06.JPG",
    "JURONG EAST": "Chinese Garden.JPG",
    "JURONG WEST": "HDB flats in Jurong West Central 2025.JPG",
    "KALLANG/WHAMPOA": "Tanjong Rhu Suspension Bridge.jpg",
    "LIM CHU KANG": "Koon Lee Nursery, Lim Chu Kang Road.jpg",
    "MARINE PARADE": "Marine Parade Promeanade 2.JPG",
    "PASIR RIS": "Pasir Ris HDB 8.JPG",
    "PUNGGOL": "Punggol Town Centre.jpg",
    "QUEENSTOWN": "Block 45 Stirling Road, Singapore.jpg",
    "SEMBAWANG": "HDB flats along Sembawang Drive.jpg",
    "SENGKANG": "Compassvale Court, Sep 06.JPG",
    "SERANGOON": "Serangoon North HDB.JPG",
    "TAMPINES": "Tampines Boulevard Park.jpg",
    "TOA PAYOH": "Toa Payoh Mall 10.JPG",
    "WOODLANDS": "TE2 Woodlands MRT Exit 6 20201118 121225.jpg",
    "YISHUN": "KhatibHDB.JPG",
}
#end of wiki images


# neighbourhood pictuews
def town_photos(town):
    towns = list(NEIGHBORHOOD_IMAGES) if town == "All towns" else [town]
    photos = []
    for area in towns:
        name = quote(NEIGHBORHOOD_IMAGES[area].replace(" ", "_"))
        photos.append([area.title().replace("/", " / "), name])

    st.html("""
    <section id="hdb-photos" aria-label="Neighbourhood photos">
        <div class="hdb-header">Rentalytics</div>
        <h1></h1>
        <a target="_blank" rel="noopener noreferrer" hidden>Wikimedia Commons ↗</a>
    </section>
    <style>
    #hdb-photos {
        position:relative; isolation:isolate; overflow:hidden;
        height:clamp(330px,65vh,790px); border-radius:0 0 32px 32px;
        background:linear-gradient(155deg,#86847b,#22221e);
        box-shadow:0 18px 40px #09090930; margin-bottom:1rem;
    }
    #hdb-photos img {position:absolute;inset:0;width:100%;height:100%;object-fit:cover;
        object-position:center 58%;opacity:0;transition:opacity .85s;z-index:-2}
    #hdb-photos img.show {opacity:1}
    #hdb-photos:after {content:"";position:absolute;inset:0;z-index:-1;
        background:linear-gradient(90deg,#0009,transparent 80%),linear-gradient(#0005,transparent 48%,#000b)}
    #hdb-photos .hdb-header {position:absolute;top:6%;left:5%;right:5%;color:#f4efdc;
        font-size:clamp(1.2rem,2vw,2rem);font-weight:700;text-transform:uppercase;
        letter-spacing:.1em;padding-bottom:1rem;border-bottom:1px solid #eee5c866}
    #hdb-photos h1 {position:absolute;bottom:10%;left:6%;right:5%;margin:0;padding:0;
        color:#f8f3df;font:500 clamp(2.3rem,6vw,7.2rem)/1 Georgia,serif;letter-spacing:-.055em}
    #hdb-photos a {position:absolute;right:4%;bottom:3%;font-size:.72rem;color:#fff}
    @media(prefers-reduced-motion:reduce){#hdb-photos img{transition:none}}
    </style>
    <script>
    (() => {
        const box = document.getElementById("hdb-photos");
        const photos = PHOTO_LIST;
        const title = box.querySelector("h1");
        const link = box.querySelector("a");
        const wiki = "https://commons.wikimedia.org/wiki/";
        const run = Symbol();
        box.photoRun = run;
        title.textContent = photos.length === 1 ? photos[0][0] : "Singapore HDB rentals";
        link.hidden = true;
        box.querySelectorAll("img").forEach(img => img.remove());
        let nextTime = 0;
        const active = () => box.isConnected && box.photoRun === run;
        function load(i, missed) {
            if (!active() || missed >= photos.length) return;
            const [town, file] = photos[i];
            const next = (i + 1) % photos.length;
            const img = new Image();
            img.alt = town;
            img.onload = () => {
                setTimeout(() => {
                    if (!active()) return;
                    const old = box.querySelector("img.show");
                    box.appendChild(img);
                    img.getBoundingClientRect();
                    img.className = "show";
                    if (old) setTimeout(() => old.remove(), 900);
                    title.textContent = town;
                    link.href = wiki + "File:" + file;
                    link.hidden = false;
                    nextTime = Date.now() + 5000;
                    if (photos.length > 1) load(next, 0);
                }, Math.max(0, nextTime - Date.now()));
            };
            img.onerror = () => load(next, missed + 1);
            img.src = wiki + "Special:FilePath/" + file + "?width=1280";
        }
        load(0, 0);
    })();
    </script>
    """.replace("PHOTO_LIST", json.dumps(photos)), unsafe_allow_javascript=True)
