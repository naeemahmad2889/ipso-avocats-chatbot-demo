import streamlit as st
import anthropic
import json
import re
from datetime import datetime

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="IPSO · Assistant Juridique",
    page_icon="⚖️",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
#  IPSO BRAND CSS
#  Colors extracted from ipso.pro:
#   deep navy  #1A2340
#   warm gold  #C5A46B
#   off-white  #F7F4EF
#   mid-grey   #8A8A8A
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,600;1,400&family=Jost:wght@300;400;500&display=swap');

/* ── Root reset ── */
html, body, [class*="css"] {
    font-family: 'Jost', sans-serif;
    background-color: #F7F4EF !important;
    color: #1A2340;
}

/* ── Header ── */
.ipso-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 1.2rem 2rem;
    background: #1A2340;
    border-radius: 12px 12px 0 0;
    margin-bottom: 0;
}
.ipso-wordmark {
    font-family: 'Cormorant Garamond', serif;
    font-size: 1.9rem;
    font-weight: 600;
    color: #C5A46B;
    letter-spacing: 0.15em;
    text-transform: uppercase;
}
.ipso-subtitle {
    font-family: 'Jost', sans-serif;
    font-size: 0.65rem;
    font-weight: 300;
    color: #a0a8b8;
    letter-spacing: 0.25em;
    text-transform: uppercase;
    margin-top: 2px;
}
.ipso-badge {
    background: #C5A46B22;
    border: 1px solid #C5A46B55;
    border-radius: 20px;
    padding: 4px 12px;
    font-size: 0.65rem;
    color: #C5A46B;
    letter-spacing: 0.1em;
}

/* ── Chat container ── */
.chat-wrap {
    background: #FFFFFF;
    border-left: 1px solid #E5E0D8;
    border-right: 1px solid #E5E0D8;
    padding: 1.5rem 2rem;
    min-height: 420px;
    max-height: 480px;
    overflow-y: auto;
}

/* ── Messages ── */
.msg-bot {
    display: flex;
    gap: 10px;
    margin-bottom: 1.1rem;
    align-items: flex-start;
}
.msg-user {
    display: flex;
    gap: 10px;
    margin-bottom: 1.1rem;
    align-items: flex-start;
    flex-direction: row-reverse;
}
.avatar-bot {
    width: 32px; height: 32px; min-width: 32px;
    background: #1A2340;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 0.75rem; color: #C5A46B;
    font-family: 'Cormorant Garamond', serif;
    font-weight: 600;
}
.avatar-user {
    width: 32px; height: 32px; min-width: 32px;
    background: #C5A46B;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 0.75rem; color: #1A2340;
    font-weight: 600;
}
.bubble-bot {
    background: #F7F4EF;
    border: 1px solid #E5E0D8;
    border-radius: 4px 14px 14px 14px;
    padding: 0.75rem 1rem;
    max-width: 82%;
    font-size: 0.88rem;
    line-height: 1.6;
    color: #1A2340;
}
.bubble-user {
    background: #1A2340;
    border-radius: 14px 4px 14px 14px;
    padding: 0.75rem 1rem;
    max-width: 82%;
    font-size: 0.88rem;
    line-height: 1.6;
    color: #F7F4EF;
}

/* ── Input bar ── */
.input-bar {
    background: #FFFFFF;
    border: 1px solid #E5E0D8;
    border-top: 2px solid #C5A46B;
    border-radius: 0 0 12px 12px;
    padding: 1rem 1.5rem;
}

/* ── GDPR banner ── */
.gdpr-banner {
    background: #1A234008;
    border: 1px solid #C5A46B55;
    border-left: 3px solid #C5A46B;
    border-radius: 6px;
    padding: 0.75rem 1rem;
    font-size: 0.78rem;
    color: #4A5568;
    margin-bottom: 1rem;
    line-height: 1.5;
}

/* ── Lead capture ── */
.lead-form {
    background: #F7F4EF;
    border: 1px solid #E5E0D8;
    border-top: 3px solid #C5A46B;
    border-radius: 8px;
    padding: 1.2rem 1.5rem;
    margin: 0.5rem 0;
}
.lead-title {
    font-family: 'Cormorant Garamond', serif;
    font-size: 1.1rem;
    color: #1A2340;
    font-weight: 600;
    margin-bottom: 0.8rem;
}

/* ── Quick reply chips ── */
.chip-row { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
.chip {
    background: #F7F4EF;
    border: 1px solid #C5A46B88;
    color: #1A2340;
    border-radius: 20px;
    padding: 4px 12px;
    font-size: 0.75rem;
    cursor: pointer;
}

/* ── Streamlit overrides ── */
section[data-testid="stTextInput"] input {
    border: 1px solid #D5D0C8 !important;
    border-radius: 8px !important;
    background: #FAFAF8 !important;
    font-family: 'Jost', sans-serif !important;
    font-size: 0.88rem !important;
    color: #1A2340 !important;
    padding: 0.6rem 1rem !important;
}
section[data-testid="stTextInput"] input:focus {
    border-color: #C5A46B !important;
    box-shadow: 0 0 0 2px #C5A46B22 !important;
}
.stButton > button {
    background: #1A2340 !important;
    color: #C5A46B !important;
    border: 1px solid #1A2340 !important;
    border-radius: 8px !important;
    font-family: 'Jost', sans-serif !important;
    font-weight: 500 !important;
    font-size: 0.85rem !important;
    letter-spacing: 0.08em !important;
    padding: 0.5rem 1.5rem !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    background: #C5A46B !important;
    color: #1A2340 !important;
    border-color: #C5A46B !important;
}
/* Hide Streamlit branding */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1rem !important; max-width: 760px !important; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  IPSO FAQ KNOWLEDGE BASE
# ─────────────────────────────────────────────
IPSO_KNOWLEDGE = """
Tu es l'assistant juridique numérique d'IPSO, cabinet d'avocats spécialisé en Propriété Intellectuelle
fondé en 1993, situé au 5 rue Murillo, 75008 Paris. Les associés sont Maître Pascal BECKER et Maître Casey JOLY.

DOMAINES D'EXPERTISE : Marques & Signes Distinctifs, Droits d'Auteur, Droits de la Personnalité, 
Nouvelles Technologies, Concurrence Déloyale.

INSTRUCTIONS IMPORTANTES :
- Tu ne donnes PAS de conseils juridiques formels — tu guides et orientes vers les avocats.
- Tu poses des questions pour qualifier le besoin avant de répondre.
- Tu es courtois, précis, et tu reflètes l'excellence du cabinet.
- Tu réponds TOUJOURS en français.
- Si une question dépasse ta capacité d'information, tu proposes un rendez-vous avec les avocats.
- Tu DOIS mentionner le RGPD/confidentialité quand tu collectes des données.
- Tu ne fournis JAMAIS d'avis juridique définitif — tu orientes et qualifies.

FAQ CONNUE (exemples de réponses types) :
- Marque : protection dès le lancement, recherche d'antériorité, classes NICE, délais 6-12 mois
- Droit d'auteur : droits appartiennent au créateur, cession écrite nécessaire, logiciels créés par salarié = droits à l'employeur
- Nom de domaine ≠ marque, mais peut prouver usage antérieur
- Contrefaçon : constat d'huissier recommandé, blockchain admise comme preuve
- Protection internationale : marque nationale / UE / OMPI selon la stratégie

PROCESSUS DE QUALIFICATION :
1. Accueille chaleureusement
2. Identifie le domaine (marque, droit d'auteur, etc.)
3. Pose 1-2 questions de qualification
4. Donne une orientation générale (NON un conseil définitif)
5. Propose de collecter les coordonnées pour un suivi personnalisé
6. Si besoin urgent, oriente vers contact@ipso.pro ou 01 53 93 65 05

ESCALADE : Pour toute question complexe, urgente, ou contentieux en cours → orienter vers les avocats.
"""

# ─────────────────────────────────────────────
#  SESSION STATE
# ─────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "gdpr_accepted" not in st.session_state:
    st.session_state.gdpr_accepted = False
if "lead_captured" not in st.session_state:
    st.session_state.lead_captured = False
if "show_lead_form" not in st.session_state:
    st.session_state.show_lead_form = False
if "leads" not in st.session_state:
    st.session_state.leads = []
if "step" not in st.session_state:
    st.session_state.step = "gdpr"  # gdpr → chat

# ─────────────────────────────────────────────
#  HEADER
# ─────────────────────────────────────────────
st.markdown("""
<div class="ipso-header">
  <div>
    <div class="ipso-wordmark">ip·SO</div>
    <div class="ipso-subtitle">Propriété Intellectuelle · Paris 8</div>
  </div>
  <div class="ipso-badge">⚖️ Assistant Juridique</div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  GDPR CONSENT
# ─────────────────────────────────────────────
if st.session_state.step == "gdpr":
    st.markdown('<div class="chat-wrap">', unsafe_allow_html=True)
    st.markdown("""
    <div class="msg-bot">
      <div class="avatar-bot">IP</div>
      <div class="bubble-bot">
        Bonjour et bienvenue chez <strong>IPSO Avocats</strong>.<br><br>
        Je suis votre assistant juridique numérique. Je peux vous orienter sur vos questions 
        en matière de <strong>propriété intellectuelle</strong> — marques, droits d'auteur, 
        nouvelles technologies, et plus encore.<br><br>
        Avant de commencer, merci de prendre connaissance de notre politique de confidentialité.
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="input-bar">
      <div class="gdpr-banner">
        🔒 <strong>Confidentialité & RGPD</strong><br>
        Les informations que vous partagez dans cette conversation sont traitées de manière confidentielle, 
        conformément au <strong>Règlement Général sur la Protection des Données (RGPD)</strong>. 
        Vos données ne seront pas partagées avec des tiers sans votre consentement. 
        Cette conversation peut être conservée pour améliorer notre service.
        <br><br>
        ℹ️ <em>Cet assistant fournit des orientations générales et ne constitue pas un avis juridique.</em>
      </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([2, 1])
    with col1:
        if st.button("✓ J'accepte — Commencer la conversation", use_container_width=True):
            st.session_state.gdpr_accepted = True
            st.session_state.step = "chat"
            st.session_state.messages.append({
                "role": "assistant",
                "content": "Merci pour votre confiance. Comment puis-je vous aider aujourd'hui ?\n\nQuel est le sujet de votre question ?\n\n• 📋 **Marques & Signes distinctifs**\n• ✍️ **Droits d'auteur & création**\n• 💻 **Nouvelles technologies & logiciels**\n• 👤 **Droits de la personnalité**\n• ⚠️ **Concurrence déloyale**\n• 🌐 **Autre question IP**"
            })
            st.rerun()

# ─────────────────────────────────────────────
#  CHAT
# ─────────────────────────────────────────────
elif st.session_state.step == "chat":

    # --- Render messages ---
    st.markdown('<div class="chat-wrap" id="chat-bottom">', unsafe_allow_html=True)

    for msg in st.session_state.messages:
        role = msg["role"]
        content = msg["content"]
        # Convert **bold** to <strong>
        content_html = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', content)
        content_html = content_html.replace("\n", "<br>")

        if role == "assistant":
            st.markdown(f"""
            <div class="msg-bot">
              <div class="avatar-bot">IP</div>
              <div class="bubble-bot">{content_html}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="msg-user">
              <div class="avatar-user">V</div>
              <div class="bubble-user">{content_html}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # --- Lead capture form ---
    if st.session_state.show_lead_form and not st.session_state.lead_captured:
        st.markdown('<div class="lead-form">', unsafe_allow_html=True)
        st.markdown('<div class="lead-title">📬 Être recontacté par un avocat IPSO</div>', unsafe_allow_html=True)

        with st.form("lead_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                lead_name = st.text_input("Votre nom *", placeholder="ex. Marie Dupont")
            with col2:
                lead_email = st.text_input("Email *", placeholder="ex. marie@entreprise.fr")
            lead_issue = st.text_area("Décrivez brièvement votre besoin", 
                                       placeholder="Ex : Je souhaite déposer une marque pour ma start-up...",
                                       height=80)
            gdpr_check = st.checkbox("J'accepte que mes données soient utilisées pour me recontacter (RGPD)")
            submitted = st.form_submit_button("Envoyer ma demande →", use_container_width=True)

            if submitted:
                if lead_name and lead_email and gdpr_check:
                    st.session_state.leads.append({
                        "name": lead_name,
                        "email": lead_email,
                        "issue": lead_issue,
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
                    })
                    st.session_state.lead_captured = True
                    st.session_state.show_lead_form = False
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": f"Merci **{lead_name}** ! Votre demande a bien été enregistrée. ✅\n\nUn avocat IPSO vous contactera à l'adresse **{lead_email}** dans les plus brefs délais.\n\nEn attendant, n'hésitez pas à nous appeler directement :\n📞 **01 53 93 65 05**\n📧 contact.fr@ipso.pro"
                    })
                    st.rerun()
                else:
                    st.error("Veuillez remplir les champs obligatoires et accepter les conditions.")

        st.markdown('</div>', unsafe_allow_html=True)

    # --- Input bar ---
    st.markdown('<div class="input-bar">', unsafe_allow_html=True)

    col_inp, col_btn = st.columns([5, 1])
    with col_inp:
        user_input = st.text_input(
            label="",
            placeholder="Posez votre question en propriété intellectuelle...",
            label_visibility="collapsed",
            key="user_input"
        )
    with col_btn:
        send = st.button("Envoyer", use_container_width=True)

    # Quick suggestion chips (only at start)
    if len(st.session_state.messages) <= 1:
        st.markdown("""
        <div style="margin-top:6px; font-size:0.72rem; color:#8A8A8A; margin-bottom:4px;">Suggestions rapides :</div>
        """, unsafe_allow_html=True)
        cols = st.columns(3)
        suggestions = [
            "Protéger mon nom de marque",
            "Droits sur mon logiciel",
            "Contrefaçon de mon site web",
        ]
        for i, sug in enumerate(suggestions):
            with cols[i]:
                if st.button(sug, key=f"sug_{i}", use_container_width=True):
                    user_input = sug
                    send = True

    st.markdown('</div>', unsafe_allow_html=True)

    # --- Contact escalation sidebar ---
    with st.expander("📞 Contacter IPSO directement", expanded=False):
        st.markdown("""
        <div style="font-size:0.85rem; line-height:1.8; color:#1A2340;">
        <strong>IPSO Avocats</strong><br>
        5 rue Murillo, 75008 Paris<br><br>
        📞 <a href="tel:0153936505" style="color:#C5A46B;">01 53 93 65 05</a><br>
        📧 <a href="mailto:contact.fr@ipso.pro" style="color:#C5A46B;">contact.fr@ipso.pro</a><br><br>
        <em style="color:#8A8A8A; font-size:0.78rem;">Maître Pascal BECKER · Maître Casey JOLY</em>
        </div>
        """, unsafe_allow_html=True)

    # --- Process send ---
    if (send or user_input) and user_input.strip():
        st.session_state.messages.append({"role": "user", "content": user_input})

        # Build message history for API
        api_messages = []
        for m in st.session_state.messages:
            api_messages.append({"role": m["role"], "content": m["content"]})

        # Detect if lead form should appear
        trigger_keywords = ["contacter", "rendez-vous", "consultation", "avocat", "rappeler", 
                            "coordonnées", "email", "recontact", "aide", "urgent", "parler"]
        should_show_lead = any(kw in user_input.lower() for kw in trigger_keywords)
        if len(st.session_state.messages) > 4:
            should_show_lead = True  # After 4 turns, always offer lead capture

        try:
            client = anthropic.Anthropic()
            response = client.messages.create(
                model="claude-opus-4-5",
                max_tokens=500,
                system=IPSO_KNOWLEDGE,
                messages=api_messages
            )
            assistant_reply = response.content[0].text

            # Check if AI itself suggests contacting
            contact_signals = ["contacter", "rendez-vous", "avocat", "01 53", "contact.fr@ipso.pro", "consultation"]
            if any(sig in assistant_reply.lower() for sig in contact_signals):
                should_show_lead = True

            st.session_state.messages.append({"role": "assistant", "content": assistant_reply})
            if should_show_lead and not st.session_state.lead_captured:
                st.session_state.show_lead_form = True

        except Exception as e:
            st.session_state.messages.append({
                "role": "assistant",
                "content": "Je rencontre une difficulté technique momentanée. Veuillez contacter directement le cabinet :\n📞 **01 53 93 65 05**\n📧 contact.fr@ipso.pro"
            })

        st.rerun()

# ─────────────────────────────────────────────
#  ADMIN LEADS PANEL (sidebar)
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 📊 Leads capturés")
    if st.session_state.leads:
        for i, lead in enumerate(st.session_state.leads):
            st.markdown(f"""
            **{lead['name']}**  
            📧 {lead['email']}  
            📝 {lead['issue'][:60]}...  
            🕐 {lead['timestamp']}
            ---
            """)
    else:
        st.info("Aucun lead capturé pour l'instant.")

    st.markdown("---")
    st.markdown("**IPSO Assistant Demo**")
    st.markdown("*Développé par Muhammad Hamza*")
    st.markdown("v1.0 · 2025")
