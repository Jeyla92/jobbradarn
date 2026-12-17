import httpx
import streamlit as st

from jobbradarn.analysis import count_skills
from jobbradarn.embeddings import embed, load_model
from jobbradarn.llm import ask
from jobbradarn.match import build_prompt, cv_vector, missing_skills
from jobbradarn.search import best_chunks_for_ad, top_ads, update_chunks
from jobbradarn.storage import connect, load_ads, load_chunks

st.set_page_config(page_title="Jobbradarn", page_icon="🔎", layout="wide")


@st.cache_resource
def get_model():
    return load_model()


@st.cache_resource
def get_data():
    conn = connect()
    update_chunks(conn, get_model())
    chunks, vectors = load_chunks(conn)
    ads = load_ads(conn)
    conn.close()
    return ads, chunks, vectors


def show_ad(ad: dict, score: float) -> None:
    st.markdown(f"**{ad['headline']}**")
    st.caption(f"{ad['employer']} · {ad['municipality']} · Matchning {score:.2f}")


st.title("🔎 Jobbradarn")
st.caption(
    "Analys av svenska jobbannonser och CV-matchning med RAG. "
    "Allt körs lokalt på din dator."
)

with st.spinner("Laddar AI-modellen och annonserna..."):
    model = get_model()
    ads, chunks, vectors = get_data()

if not ads:
    st.warning("Databasen är tom. Hämta annonser först: uv run jobbradarn python")
    st.stop()

ads_by_id = {ad["id"]: ad for ad in ads}

tab_stats, tab_search, tab_match = st.tabs(["📊 Statistik", "🔍 Sök", "📄 Matcha CV"])

with tab_stats:
    st.metric("Annonser i databasen", len(ads))
    rows = []
    for skill, count in count_skills(ads).most_common(15):
        rows.append(
            {"Kompetens": skill, "Annonser": count, "Andel": 100 * count / len(ads)}
        )
    st.dataframe(
        rows,
        hide_index=True,
        width="stretch",
        column_config={
            "Andel": st.column_config.ProgressColumn(
                min_value=0, max_value=100, format="%.0f %%"
            )
        },
    )

with tab_search:
    query = st.text_input(
        "Beskriv vad du söker med egna ord",
        placeholder="jag kan Python och vill jobba med data",
    )
    if query:
        query_vector = embed(model, [query])[0]
        for ad, score, text in top_ads(query_vector, chunks, vectors, ads_by_id, k=10):
            with st.container(border=True):
                show_ad(ad, score)
                st.write(f"Matchande del: {text[:250]}...")
                st.markdown(f"[Visa annonsen]({ad['url']})")

with tab_match:
    st.write("Ditt CV sparas inte och lämnar aldrig din dator.")
    cv_text = st.text_area("Klistra in ditt CV", height=250)
    use_ai = st.checkbox("Låt AI-coachen skriva en bedömning (kräver Ollama)", True)

    if st.button("Matcha", type="primary") and cv_text.strip():
        query_vector = cv_vector(model, cv_text)
        for ad, score, _ in top_ads(query_vector, chunks, vectors, ads_by_id, k=3):
            with st.container(border=True):
                show_ad(ad, score)
                missing = missing_skills(cv_text, ad)
                st.write(
                    f"**Saknas i ditt CV:** {', '.join(missing) or 'inget från listan'}"
                )
                st.markdown(f"[Visa annonsen]({ad['url']})")

                if use_ai:
                    excerpts = best_chunks_for_ad(
                        query_vector, chunks, vectors, ad["id"]
                    )
                    with st.spinner("AI-coachen funderar..."):
                        try:
                            st.markdown(
                                ask(build_prompt(cv_text, ad, excerpts, missing))
                            )
                        except httpx.ConnectError:
                            st.error(
                                "Kunde inte nå Ollama. Kontrollera att den är igång."
                            )
                            break
