import warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)
import streamlit as st
import json, os, time
from datetime import datetime

st.set_page_config(page_title="Menu AI - Restaurant Assistant", page_icon="\U0001f37d\ufe0f", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    .stApp { background: linear-gradient(135deg, #E8EAF6 0%, #E3F2FD 40%, #F3E5F5 100%); }
    .stMainBlockContainer { padding-top: 1rem !important; }
    .block-container { padding-top: 1rem !important; }
    .stAppHeader { background: transparent !important; border-bottom: none !important; height: 2.5rem !important; min-height: 2.5rem !important; }
    button[data-testid="stSidebarCollapseButton"], button[data-testid="stSidebarExpandButton"] { display: block !important; visibility: visible !important; color: #1A237E !important; background: rgba(26,35,126,0.08) !important; border-radius: 8px !important; border: 1px solid rgba(26,35,126,0.15) !important; }
    section[data-testid="stSidebar"] { background: linear-gradient(180deg, #0D1B2A 0%, #1B2838 60%, #1A1A40 100%) !important; }
    section[data-testid="stSidebar"] * { color: #C5CAE9 !important; }
    section[data-testid="stSidebar"] .stDivider { border-color: rgba(255,255,255,0.08) !important; }
    section[data-testid="stSidebar"] .stButton > button { background: rgba(255,255,255,0.06) !important; color: #FFD54F !important; border: 1px solid rgba(255,213,79,0.2) !important; border-radius: 10px !important; font-weight: 600 !important; }
    section[data-testid="stSidebar"] .stButton > button:hover { background: rgba(255,213,79,0.12) !important; border-color: #FFD54F !important; }
    .welcome-card { background: linear-gradient(135deg, #1A237E 0%, #283593 40%, #3949AB 100%); padding: 2.5rem 2rem; border-radius: 24px; text-align: center; margin: 0 0 1.5rem 0; box-shadow: 0 12px 40px rgba(26,35,126,0.25); }
    .welcome-card h1 { color: #FFD54F; font-size: 2.5rem; margin-bottom: 0.5rem; font-weight: 800; }
    .welcome-card p { color: #C5CAE9; font-size: 1.1rem; }
    .service-card { background: white; border-radius: 16px; padding: 1.3rem 1rem; text-align: center; border: 2px solid #E8EAF6; min-height: 130px; transition: all 0.3s ease; box-shadow: 0 2px 12px rgba(0,0,0,0.04); }
    .service-card:hover { border-color: #5C6BC0; transform: translateY(-4px); box-shadow: 0 8px 30px rgba(92,107,192,0.15); }
    .service-icon { font-size: 2.2rem; margin-bottom: 0.4rem; }
    .service-title { font-weight: 700; color: #1A237E; font-size: 0.95rem; margin: 0.3rem 0; }
    .service-desc { color: #7986CB; font-size: 0.78rem; line-height: 1.3; }
    .category-card { background: linear-gradient(135deg, #E8EAF6, #C5CAE9); border-radius: 16px; padding: 1.5rem; text-align: center; margin: 0.5rem 0; border: 2px solid #9FA8DA; }
    .category-icon { font-size: 3rem; margin-bottom: 0.3rem; }
    .category-title { font-weight: 700; color: #1A237E; font-size: 1.1rem; }
    .user-card { background: linear-gradient(135deg, #1A237E 0%, #283593 100%); border-radius: 16px; padding: 1.2rem; margin: 0.3rem 0 0.8rem 0; box-shadow: 0 4px 20px rgba(26,35,126,0.25); }
    .user-card-name { font-size: 1.15rem; font-weight: 700; color: #FFD54F !important; margin: 0; }
    .user-card-badge { display: inline-block; background: linear-gradient(135deg, #FFD54F, #FFB300); color: #1A237E !important; padding: 0.15rem 0.6rem; border-radius: 12px; font-size: 0.7rem; font-weight: 700; margin-top: 0.3rem; }
    .user-card-stats { display: flex; justify-content: space-between; margin-top: 0.8rem; gap: 0.4rem; }
    .user-stat-box { background: rgba(255,255,255,0.1); border-radius: 10px; padding: 0.5rem 0.3rem; text-align: center; flex: 1; }
    .user-stat-value { font-size: 1.1rem; font-weight: 700; color: #FFD54F !important; margin: 0; }
    .user-stat-label { font-size: 0.6rem; color: #C5CAE9 !important; text-transform: uppercase; letter-spacing: 0.5px; margin: 0; }
    .sidebar-order-card { background: rgba(255,255,255,0.06); border-radius: 10px; padding: 0.6rem 0.8rem; margin: 0.3rem 0; border-left: 3px solid #FFB300; }
    .sidebar-order-id { font-size: 0.72rem; font-weight: 700; color: #FFD54F !important; margin: 0; }
    .sidebar-order-items { font-size: 0.68rem; color: #C5CAE9 !important; margin: 0.1rem 0; }
    .sidebar-order-amount { font-size: 0.75rem; font-weight: 700; color: #FFB300 !important; margin: 0; }
    .sidebar-metric { background: rgba(255,255,255,0.06); border-radius: 10px; padding: 0.6rem; text-align: center; border: 1px solid rgba(255,255,255,0.08); }
    .sidebar-metric-val { font-size: 1.3rem; font-weight: 700; color: #FFD54F !important; margin: 0; }
    .sidebar-metric-lbl { font-size: 0.6rem; color: #C5CAE9 !important; text-transform: uppercase; margin: 0; }
    .sidebar-info-box { background: rgba(255,255,255,0.05); border-radius: 12px; padding: 0.8rem; border: 1px solid rgba(255,213,79,0.15); margin: 0.3rem 0; }
    .sidebar-info-title { font-size: 0.75rem; font-weight: 700; color: #FFD54F !important; margin: 0 0 0.4rem 0; }
    .sidebar-info-item { font-size: 0.7rem; color: #C5CAE9 !important; margin: 0.15rem 0; padding-left: 0.3rem; }
    .order-success { background: linear-gradient(135deg, #C8E6C9, #A5D6A7); border-radius: 14px; padding: 1.2rem; text-align: center; border-left: 5px solid #2E7D32; margin: 0.5rem 0; }
    .discount-banner { background: linear-gradient(135deg, #FF7043 0%, #F44336 100%); color: white !important; padding: 0.8rem 1.2rem; border-radius: 14px; text-align: center; font-weight: 600; margin: 0.5rem 0; }
    .history-item { background: white; border-radius: 10px; padding: 0.8rem 1rem; margin: 0.4rem 0; border-left: 4px solid #3949AB; font-size: 0.85rem; }
    .history-item * { color: #333 !important; }
    .home-btn-container .stButton > button { background: linear-gradient(135deg, #FFD54F, #FFB300) !important; color: #1A237E !important; border: none !important; font-weight: 800 !important; font-size: 0.9rem !important; border-radius: 12px !important; padding: 0.6rem !important; }
    .home-btn-container .stButton > button:hover { background: linear-gradient(135deg, #FFB300, #FF8F00) !important; }
    .agent-cards-row { display: flex; gap: 1rem; justify-content: center; margin: 1rem 0 1.5rem 0; flex-wrap: wrap; }
    .agent-card { background: linear-gradient(135deg, #1A237E, #283593); border-radius: 16px; padding: 1.2rem 1rem; text-align: center; min-width: 150px; flex: 1; max-width: 200px; box-shadow: 0 4px 15px rgba(26,35,126,0.3); border: 1px solid rgba(255,255,255,0.1); }
    .agent-card-icon { font-size: 2rem; margin-bottom: 0.3rem; }
    .agent-card-name { font-size: 0.85rem; font-weight: 700; color: #FFD54F; margin: 0.2rem 0; }
    .agent-card-desc { font-size: 0.68rem; color: #C5CAE9; }
    .pipeline-container { display: flex; align-items: center; justify-content: center; gap: 0.3rem; padding: 0.7rem 1rem; margin: 0.5rem 0 0.8rem 0; background: linear-gradient(135deg, #E8EAF6, #E3F2FD); border-radius: 14px; border: 1px solid #C5CAE9; }
    .pipeline-step { padding: 0.35rem 0.7rem; border-radius: 20px; font-size: 0.72rem; font-weight: 700; background: #E0E0E0; color: #757575; white-space: nowrap; }
    .pipeline-step.done { background: linear-gradient(135deg, #00C853, #00E676); color: white; box-shadow: 0 2px 8px rgba(0,200,83,0.25); }
    .pipeline-step.active { background: linear-gradient(135deg, #FF9800, #FFB74D); color: white; box-shadow: 0 2px 8px rgba(255,152,0,0.3); animation: pulse 1s infinite; }
    .pipeline-arrow { color: #9FA8DA; font-size: 0.9rem; font-weight: 700; }
    @keyframes pulse { 0%,100% { opacity: 1; } 50% { opacity: 0.6; } }
    .metrics-card { background: linear-gradient(135deg, #1A237E 0%, #283593 100%); border-radius: 16px; padding: 1rem 1.2rem; margin: 0.8rem 0; box-shadow: 0 4px 20px rgba(26,35,126,0.2); }
    .metrics-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.5rem; }
    .metrics-accuracy { font-size: 2rem; font-weight: 800; margin: 0; }
    .metrics-accuracy.high { color: #00E676; } .metrics-accuracy.medium { color: #FFD54F; } .metrics-accuracy.low { color: #FF5252; }
    .metrics-conf-badge { padding: 0.25rem 0.7rem; border-radius: 20px; font-size: 0.68rem; font-weight: 700; text-transform: uppercase; }
    .metrics-conf-badge.high { background: rgba(0,230,118,0.15); color: #00E676; border: 1px solid #00E676; }
    .metrics-conf-badge.medium { background: rgba(255,213,79,0.15); color: #FFD54F; border: 1px solid #FFD54F; }
    .metrics-conf-badge.low { background: rgba(255,82,82,0.15); color: #FF5252; border: 1px solid #FF5252; }
    .metrics-scores { display: flex; gap: 0.4rem; flex-wrap: wrap; }
    .metrics-badge { padding: 0.2rem 0.55rem; border-radius: 10px; font-size: 0.65rem; font-weight: 600; background: rgba(255,255,255,0.1); color: #C5CAE9; }
    .sidebar-feedback-card { background: rgba(255,255,255,0.06); border-radius: 10px; padding: 0.45rem 0.65rem; margin: 0.2rem 0; border-left: 3px solid #FFD54F; }
    .sidebar-feedback-query { font-size: 0.62rem; color: #C5CAE9 !important; margin: 0; }
    .sidebar-feedback-stars { font-size: 0.72rem; color: #FFD54F !important; margin: 0; font-weight: 700; }
    .feedback-thanks { background: linear-gradient(135deg, #E8F5E9, #C8E6C9); border-radius: 12px; padding: 0.8rem 1rem; text-align: center; border: 1px solid #81C784; margin: 0.5rem 0; }
    .feedback-thanks p { color: #2E7D32 !important; font-weight: 600; font-size: 0.9rem; margin: 0; }
</style>
""", unsafe_allow_html=True)

from graph.workflow import run_query
from utils.embeddings import MenuVectorStore
from db.sqlite_logger import AccuracyLogger
from db.order_manager import OrderManager
from agents.accuracy_checker import AccuracyCheckerAgent
from config import RESTAURANT_NAME, RESTAURANT_TAGLINE, RESTAURANT_EMOJI

@st.cache_resource
def init_vector_store():
    try:
        vs = MenuVectorStore()
        if vs.get_count() == 0: vs.ingest_menu_data()
        return vs
    except Exception as e:
        st.error(f"Vector Store Error: {e}")
        return None
@st.cache_resource
def init_logger(): return AccuracyLogger()
@st.cache_resource
def init_order_manager(): return OrderManager()
@st.cache_resource
def init_accuracy_agent():
    try: return AccuracyCheckerAgent()
    except Exception as e:
        st.error(f"Accuracy Agent Error: {e}")
        return None

if not os.path.exists("data/menu_data.json"):
    st.error("Menu data not found!")
    st.stop()

vector_store = init_vector_store()
logger = init_logger()
order_mgr = init_order_manager()
accuracy_agent = init_accuracy_agent()

menu_cuisines = set()
menu_price_range = {"min": 0, "max": 0}
try:
    with open("data/menu_data.json", "r", encoding="utf-8") as f_menu:
        menu_items = json.load(f_menu)
    for item in menu_items:
        if item.get("cuisine"): menu_cuisines.add(item["cuisine"])
    prices = [item.get("price", 0) for item in menu_items if item.get("price")]
    if prices: menu_price_range = {"min": int(min(prices)), "max": int(max(prices))}
except Exception: menu_items = []

THALI_ITEMS = [
    {"dish_name": "Steamed Rice", "price": 80, "quantity": 1, "cuisine": "North Indian", "dietary_tags": ["vegetarian", "vegan"], "allergens": ["none"]},
    {"dish_name": "Mixed Vegetable Curry", "price": 150, "quantity": 1, "cuisine": "North Indian", "dietary_tags": ["vegetarian", "vegan"], "allergens": ["none"]},
    {"dish_name": "Dal Tadka", "price": 80, "quantity": 1, "cuisine": "North Indian", "dietary_tags": ["vegetarian", "vegan"], "allergens": ["none"]},
    {"dish_name": "Butter Roti", "price": 40, "quantity": 1, "cuisine": "North Indian", "dietary_tags": ["vegetarian"], "allergens": ["gluten", "dairy"]},
    {"dish_name": "Gulab Jamun", "price": 80, "quantity": 1, "cuisine": "North Indian", "dietary_tags": ["vegetarian"], "allergens": ["dairy", "gluten"]},
    {"dish_name": "Fresh Raita", "price": 60, "quantity": 1, "cuisine": "North Indian", "dietary_tags": ["vegetarian"], "allergens": ["dairy"]},
]
THALI_COMBO_PRICE = 299

for _k, _v in [("messages",[]),("user_logged_in",False),("username",""),("user_data",None),("pending_order",None),("show_welcome",True),("query_count",0),("current_page","Chat"),("trigger_query",None),("show_category_picker",False),("show_allergen_picker",False),("show_nutrition_picker",False),("show_spice_picker",False)]:
    if _k not in st.session_state: st.session_state[_k] = _v

def _reset_pickers():
    st.session_state.show_category_picker = False
    st.session_state.show_allergen_picker = False
    st.session_state.show_nutrition_picker = False
    st.session_state.show_spice_picker = False

def on_service_click(query):
    st.session_state.trigger_query = query
    st.session_state.show_welcome = False
    _reset_pickers()

def on_popular_items_click():
    _reset_pickers()
    st.session_state.show_category_picker = True
    st.session_state.show_welcome = False

def on_allergen_click():
    _reset_pickers()
    st.session_state.show_allergen_picker = True
    st.session_state.show_welcome = False

def on_nutrition_click():
    _reset_pickers()
    st.session_state.show_nutrition_picker = True
    st.session_state.show_welcome = False

def on_spice_click():
    _reset_pickers()
    st.session_state.show_spice_picker = True
    st.session_state.show_welcome = False

def on_allergen_select(t):
    q = {"dairy_free": f"List ALL dairy-free dishes from {RESTAURANT_NAME}. For EACH dish show: dish name, cuisine, price, rating, allergens. Show all in a numbered list.",
         "nut_free": f"List ALL nut-free dishes from {RESTAURANT_NAME}. For EACH dish show: dish name, cuisine, price, rating, allergens. Show all in a numbered list.",
         "gluten_free": f"List ALL gluten-free dishes from {RESTAURANT_NAME}. For EACH dish show: dish name, cuisine, price, rating, allergens. Show all in a numbered list.",
         "vegan": f"List ALL vegan dishes from {RESTAURANT_NAME}. For EACH dish show: dish name, cuisine, price, rating, allergens. Show all in a numbered list.",
         "low_calorie": f"List ALL low-calorie dishes under 300 calories from {RESTAURANT_NAME}. For EACH dish show: dish name, cuisine, price, calories, allergens. Show all in a numbered list.",
         "all_safe": f"List ALL dishes with NO allergens (allergens listed as none) from {RESTAURANT_NAME}. For EACH dish show: dish name, cuisine, price, rating, dietary tags. Show all in a numbered list."}
    st.session_state.trigger_query = q.get(t, q["all_safe"])
    st.session_state.show_welcome = False
    _reset_pickers()

def on_nutrition_select(t):
    q = {"low_cal": f"List ALL dishes with calories under 300 from {RESTAURANT_NAME}. For EACH dish show: dish name, cuisine, price, calories, dietary tags. Show all in a numbered list.",
         "ultra_low": f"List ALL dishes with calories under 200 from {RESTAURANT_NAME}. For EACH dish show: dish name, cuisine, price, calories, dietary tags. Show all in a numbered list.",
         "high_cal": f"List ALL dishes with calories above 500 from {RESTAURANT_NAME}. For EACH dish show: dish name, cuisine, price, calories, dietary tags. Show all in a numbered list.",
         "veg_healthy": f"List ALL vegetarian low-calorie dishes from {RESTAURANT_NAME}. For EACH dish show: dish name, cuisine, price, calories, dietary tags. Show all in a numbered list.",
         "nonveg_healthy": f"List ALL non-vegetarian low-calorie dishes from {RESTAURANT_NAME}. For EACH dish show: dish name, cuisine, price, calories, dietary tags. Show all in a numbered list.",
         "all_nutrition": f"List the top 10 dishes from {RESTAURANT_NAME} sorted by lowest calories. For EACH dish show: dish name, cuisine, price, calories, dietary tags, rating. Show ALL 10 in a numbered list."}
    st.session_state.trigger_query = q.get(t, q["all_nutrition"])
    st.session_state.show_welcome = False
    _reset_pickers()

def on_spice_select(t):
    q = {"mild": f"List ONLY dishes with spice level exactly 'mild' from {RESTAURANT_NAME}. Do NOT include medium, spicy, or extra spicy dishes. For EACH dish show: dish name, cuisine, price, spice level, rating. Show all in a numbered list.",
         "medium": f"List ONLY dishes with spice level exactly 'medium' from {RESTAURANT_NAME}. Do NOT include mild, spicy, or extra spicy dishes. For EACH dish show: dish name, cuisine, price, spice level, rating. Show all in a numbered list.",
         "spicy": f"List ONLY dishes with spice level exactly 'spicy' from {RESTAURANT_NAME}. Do NOT include mild, medium, or extra spicy dishes. For EACH dish show: dish name, cuisine, price, spice level, rating. Show all in a numbered list.",
         "extra_spicy": f"List ONLY dishes with spice level exactly 'extra spicy' from {RESTAURANT_NAME}. Do NOT include mild, medium, or spicy dishes. For EACH dish show: dish name, cuisine, price, spice level, rating. Show all in a numbered list."}
    st.session_state.trigger_query = q.get(t, q["mild"])
    st.session_state.show_welcome = False
    _reset_pickers()

def on_category_select(c):
    q = {"veg": f"List the top 10 most popular vegetarian dishes from {RESTAURANT_NAME}. For EACH dish show: dish name, cuisine, price, rating, dietary tags. Show ALL 10 in a numbered list.",
         "nonveg": f"List the top 10 most popular non-vegetarian dishes from {RESTAURANT_NAME}. For EACH dish show: dish name, cuisine, price, rating, dietary tags. Show ALL 10 in a numbered list.",
         "all": f"List the top 10 highest rated dishes from {RESTAURANT_NAME}. For EACH dish show: dish name, cuisine, price, rating, dietary tags. Show ALL 10 in a numbered list."}
    st.session_state.trigger_query = q.get(c, q["all"])
    st.session_state.show_welcome = False
    _reset_pickers()

def on_go_home():
    st.session_state.show_welcome = True
    _reset_pickers()
    st.session_state.pending_order = None
    st.session_state.trigger_query = None
    st.session_state.current_page = "Chat"

def on_clear_chat():
    st.session_state.messages = []
    st.session_state.show_welcome = True
    st.session_state.pending_order = None
    st.session_state.trigger_query = None
    _reset_pickers()

def render_agent_cards():
    st.markdown('<p style="text-align:center;color:#5C6BC0;font-weight:700;font-size:0.95rem;margin-bottom:0.3rem;">\u2699\ufe0f Powered by Multi-Agent RAG Pipeline</p>', unsafe_allow_html=True)
    st.markdown('<div class="agent-cards-row"><div class="agent-card"><div class="agent-card-icon">\U0001f468\u200d\U0001f4bc</div><div class="agent-card-name">Supervisor Agent</div><div class="agent-card-desc">Routes your queries</div></div><div class="agent-card"><div class="agent-card-icon">\U0001f50d</div><div class="agent-card-name">Retriever Agent</div><div class="agent-card-desc">Searches menu database</div></div><div class="agent-card"><div class="agent-card-icon">\u2705</div><div class="agent-card-name">Validator Agent</div><div class="agent-card-desc">Validates retrieved data</div></div><div class="agent-card"><div class="agent-card-icon">\U0001f3af</div><div class="agent-card-name">Response Generator</div><div class="agent-card-desc">Crafts your answer</div></div><div class="agent-card"><div class="agent-card-icon">\U0001f4ca</div><div class="agent-card-name">Accuracy Checker</div><div class="agent-card-desc">Scores response quality</div></div></div>', unsafe_allow_html=True)

def get_pipeline_html(active_step=0):
    steps = [("\U0001f468\u200d\U0001f4bc","Supervisor"),("\U0001f50d","Retriever"),("\u2705","Validator"),("\U0001f3af","Generator"),("\U0001f4ca","Accuracy")]
    html = '<div class="pipeline-container">'
    for i,(icon,label) in enumerate(steps):
        s = i + 1
        cls = "done" if s < active_step else ("active" if s == active_step else "")
        html += f'<div class="pipeline-step {cls}">{icon} {label}</div>'
        if i < len(steps) - 1: html += '<span class="pipeline-arrow">\u2192</span>'
    html += '</div>'
    return html

def render_metrics_card(a):
    o=a.get("overall_accuracy",0); fa=a.get("faithfulness_score",0); r=a.get("relevance_score",0); c=a.get("source_coverage",0); co=a.get("confidence_level","N/A"); s=a.get("sources_used",[])
    lv = co.lower() if co in ["HIGH","MEDIUM","LOW"] else "low"
    st.markdown(f'<div class="metrics-card"><div class="metrics-header"><p class="metrics-accuracy {lv}">{o}%</p><span class="metrics-conf-badge {lv}">\U0001f6e1 {co} Confidence</span></div><div class="metrics-scores"><span class="metrics-badge">\U0001f4ca Faithful {fa}%</span><span class="metrics-badge">\U0001f517 Relevant {r}%</span><span class="metrics-badge">\U0001f4d1 Coverage {c}%</span><span class="metrics-badge">\U0001f4da {len(s)} Sources</span></div></div>', unsafe_allow_html=True)

def render_rating_bar(log_id, qc):
    st.markdown("---")
    fk = f"rated_{log_id}_{qc}"
    ar = st.session_state.get(fk, 0)
    if ar > 0:
        st.markdown(f'<div class="feedback-thanks"><p>\U0001f389 Thank you for your valuable feedback! You rated {ar}/5 \u2b50</p></div>', unsafe_allow_html=True)
    else:
        st.markdown("**\u2b50 Rate this response:**")
        cols = st.columns([1,1,1,1,1,2])
        for rating in range(1, 6):
            with cols[rating-1]:
                if st.button("\u2605"*rating, key=f"fb_{log_id}_{rating}_{qc}", use_container_width=True):
                    if log_id and accuracy_agent: accuracy_agent.record_user_feedback(log_id, rating)
                    st.session_state[fk] = rating
                    st.rerun()

def display_order_receipt(od):
    st.markdown(f'<div class="order-success">\u2705 <strong>Order {od.get("order_id","N/A")}</strong> \u2014 \u20b9{od.get("final_amount",0)}</div>', unsafe_allow_html=True)

def handle_thali_order():
    td = {"order_valid": True, "items": [{"dish_name": it["dish_name"], "price": it["price"], "quantity": 1, "cuisine": it["cuisine"], "dietary_tags": it["dietary_tags"], "allergens": it["allergens"]} for it in THALI_ITEMS], "special_instructions": "Special Thali Combo", "combo_price": THALI_COMBO_PRICE}
    rp = ["### \U0001f371 Special Thali \u2014 Complete Meal Combo\n", "Here's what's included:\n"]
    ind = 0
    for i, item in enumerate(THALI_ITEMS, 1):
        ind += item["price"]; rp.append(f"**{i}. {item['dish_name']}** \u2014 \u20b9{item['price']}")
    rp.append(f"\n~~Individual Total: \u20b9{ind}~~")
    rp.append(f"### \U0001f4b0 Combo Price: \u20b9{THALI_COMBO_PRICE} (You save \u20b9{ind - THALI_COMBO_PRICE}!)")
    rp.append(f"\n\u2705 **Would you like to confirm?** (Type 'confirm' or 'yes')")
    st.session_state.pending_order = td
    st.session_state.messages.append({"role": "user", "content": "I want to order the Special Thali"})
    st.session_state.messages.append({"role": "assistant", "content": "\n\n".join(rp), "metrics_data": {}, "qc": 0})

def is_thali_query(t):
    t = t.lower()
    return "thali" in t and any(kw in t for kw in ["order", "book", "want", "get", "give"])

def process_order_confirmation():
    p = st.session_state.pending_order
    if not p: return
    ud = st.session_state.user_data; items = p.get("items", [])
    if p.get("combo_price"):
        c = p["combo_price"]; it = sum(i["price"] for i in items)
        if it > 0:
            for item in items: item["price"] = round(item["price"] * c / it, 1)
    o = order_mgr.place_order(user_id=ud["user_id"], items=items, special_instructions=p.get("special_instructions", ""))
    rl = [f"## \u2705 Order Confirmed!", f"**Order ID:** `{o['order_id']}`", f"**Date:** {o['timestamp']}", "---", "### \U0001f4e6 Order Details"]
    for i, item in enumerate(o["items"], 1):
        q=item.get("quantity",1); pr=item.get("price",0)
        rl.append(f"**{i}.** {item['dish_name']} | Qty: {q} x \u20b9{pr} = **\u20b9{round(q*pr,1)}**")
    rl.append(""); rl.append(f"**Subtotal:** \u20b9{o['subtotal']}")
    if o["discount"] > 0: rl.append(f"\U0001f389 **Loyalty Discount ({o['discount_percent']}%):** -\u20b9{o['discount']}")
    rl.append(f"### \U0001f4b0 Total: \u20b9{o['final_amount']}"); rl.append("---")
    rl.append(f"\U0001f389 **Thank you, {st.session_state.username}!** Your food is being prepared! \U0001f60b")
    uu = order_mgr.get_user_stats(ud["user_id"])
    if uu and uu.get("total_orders") == 3: rl.append("\n\U0001f3c6 **Congratulations!** You unlocked **Loyalty Member** \u2014 **10% OFF** on all future orders!")
    st.session_state.user_data = uu or ud; st.session_state.pending_order = None
    st.session_state.messages.append({"role": "user", "content": "\u2705 Confirm Order"})
    st.session_state.messages.append({"role": "assistant", "content": "\n\n".join(rl), "order_receipt": o, "metrics_data": {}, "qc": 0})

def show_order_history_chat():
    orders = order_mgr.get_order_history(st.session_state.user_data["user_id"])
    with st.chat_message("assistant", avatar="\U0001f916"):
        if orders:
            st.markdown(f"### \U0001f4dc Order History ({len(orders)} orders)")
            for o in orders:
                st.markdown(f"**\U0001f9fe {o['order_id']}** \u2014 {o['date'][:10]}\n\n- Items: {', '.join(o['items'])}\n- Amount: **\u20b9{o['final_amount']}**\n- Status: \u2705 {o['status']}\n\n---")
            st.markdown(f"**\U0001f4b0 Total Spent: \u20b9{sum(x['final_amount'] for x in orders)}**")
        else: st.markdown("\U0001f4ed No orders yet. Try **'I want to order Paneer Tikka'**!")
    st.session_state.messages.append({"role": "assistant", "content": f"Showed {len(orders)} orders" if orders else "No orders yet", "metrics_data": {}, "qc": 0})

def process_query(user_input):
    if is_thali_query(user_input): handle_thali_order(); st.rerun(); return
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user", avatar="\U0001f9d1\u200d\U0001f4bb"): st.markdown(user_input)
    if any(kw in user_input.lower() for kw in ["order history", "my orders", "past orders", "previous orders", "show orders"]):
        show_order_history_chat(); return
    with st.chat_message("assistant", avatar="\U0001f916"):
        pb = st.empty()
        pb.markdown(get_pipeline_html(1), unsafe_allow_html=True); time.sleep(0.3)
        pb.markdown(get_pipeline_html(2), unsafe_allow_html=True); time.sleep(0.2)
        pb.markdown(get_pipeline_html(3), unsafe_allow_html=True)
        result = run_query(user_input)
        pb.markdown(get_pipeline_html(4), unsafe_allow_html=True); time.sleep(0.2)
        pb.markdown(get_pipeline_html(5), unsafe_allow_html=True); time.sleep(0.3)
        pb.markdown(get_pipeline_html(5), unsafe_allow_html=True)
        fr = result.get("final_response", "No response generated."); st.markdown(fr)
        od = result.get("order_data", {})
        if result.get("is_order") and od.get("order_valid"): st.session_state.pending_order = od
        acc = result.get("accuracy_metrics", {}); io = result.get("is_order", False)
        if acc and not io:
            render_metrics_card(acc); render_rating_bar(acc.get("log_id"), st.session_state.query_count)
        st.session_state.messages.append({"role": "assistant", "content": fr, "metrics_data": acc if not io else {}, "qc": st.session_state.query_count})

with st.sidebar:
    if st.session_state.user_logged_in and st.session_state.user_data:
        ud = st.session_state.user_data; to = ud.get("total_orders",0); ts = ud.get("total_spent",0)
        il = ud.get("is_loyalty_member") or to >= 3; bh = ""
        if il: bh = '<div class="user-card-badge">\u2b50 LOYALTY MEMBER \u2014 10% OFF</div>'
        elif to > 0:
            rem = 3 - to; bh = f'<div class="user-card-badge" style="background:linear-gradient(135deg,#90CAF9,#64B5F6);color:#1A237E !important;">{rem} more order{"s" if rem > 1 else ""} for Loyalty!</div>'
        dc = "10%" if il else "0%"
        st.markdown(f'<div class="user-card"><p class="user-card-name">\U0001f464 {ud.get("username","Guest")}</p>{bh}<div class="user-card-stats"><div class="user-stat-box"><p class="user-stat-value">{to}</p><p class="user-stat-label">Orders</p></div><div class="user-stat-box"><p class="user-stat-value">\u20b9{ts}</p><p class="user-stat-label">Spent</p></div><div class="user-stat-box"><p class="user-stat-value">{dc}</p><p class="user-stat-label">Discount</p></div></div></div>', unsafe_allow_html=True)
        reco = order_mgr.get_order_history(ud["user_id"], limit=3)
        if reco:
            st.markdown('<p style="font-size:0.8rem;font-weight:700;color:#FFD54F !important;margin:0.6rem 0 0.3rem 0;">\U0001f9fe Recent Orders</p>', unsafe_allow_html=True)
            for order in reco:
                istr = ", ".join(order["items"][:2])
                if len(order["items"]) > 2: istr += f" +{len(order['items'])-2} more"
                od = order["date"][:10] if order["date"] else ""
                st.markdown(f'<div class="sidebar-order-card"><p class="sidebar-order-id">{order["order_id"]} \u2014 {od}</p><p class="sidebar-order-items">{istr}</p><p class="sidebar-order-amount">\u20b9{order["final_amount"]} \u2705</p></div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div style="text-align:center;padding:1rem 0;"><span style="font-size:2rem;">{RESTAURANT_EMOJI}</span><p style="font-size:1rem;font-weight:700;color:#FFD54F !important;margin:0.2rem 0;">{RESTAURANT_NAME}</p></div>', unsafe_allow_html=True)
    st.divider()
    st.markdown('<div class="home-btn-container">', unsafe_allow_html=True)
    st.button("\U0001f3e0 Dashboard \u2014 Go Home", key="btn_home", use_container_width=True, on_click=on_go_home)
    st.markdown('</div>', unsafe_allow_html=True)
    st.divider()
    page = st.radio("Navigate", ["\U0001f4ac Chat", "\U0001f4dc Orders", "\U0001f4ca Analytics"], label_visibility="collapsed")
    page_map = {"\U0001f4ac Chat": "Chat", "\U0001f4dc Orders": "Orders", "\U0001f4ca Analytics": "Analytics"}
    st.session_state.current_page = page_map.get(page, "Chat")
    st.divider()
    st.markdown('<p style="font-size:0.85rem;font-weight:700;color:#FFD54F !important;">\U0001f4c8 AI Performance</p>', unsafe_allow_html=True)
    metrics = logger.get_average_metrics()
    sm1, sm2 = st.columns(2)
    with sm1: st.markdown(f'<div class="sidebar-metric"><p class="sidebar-metric-val">{metrics["avg_accuracy"]}%</p><p class="sidebar-metric-lbl">Accuracy</p></div>', unsafe_allow_html=True)
    with sm2: st.markdown(f'<div class="sidebar-metric"><p class="sidebar-metric-val">{metrics["total_queries"]}</p><p class="sidebar-metric-lbl">Queries</p></div>', unsafe_allow_html=True)
    sm3, sm4 = st.columns(2)
    with sm3:
        dbc = vector_store.get_count() if vector_store else 0
        st.markdown(f'<div class="sidebar-metric"><p class="sidebar-metric-val">{dbc}</p><p class="sidebar-metric-lbl">Menu Items</p></div>', unsafe_allow_html=True)
    with sm4:
        ar = metrics.get("avg_user_rating", 0); rd = f"{ar}\u2b50" if ar > 0 else "N/A"
        st.markdown(f'<div class="sidebar-metric"><p class="sidebar-metric-val">{rd}</p><p class="sidebar-metric-lbl">Avg Rating</p></div>', unsafe_allow_html=True)
    st.divider()
    rlogs = logger.get_recent_logs(5)
    rlr = [l for l in (rlogs or []) if l.get("user_rating")]
    if rlr:
        st.markdown('<p style="font-size:0.8rem;font-weight:700;color:#FFD54F !important;">\U0001f4ac Recent Feedback</p>', unsafe_allow_html=True)
        for log in rlr[:3]:
            qt = log.get("query","")[:40]; r = log.get("user_rating",0)
            st.markdown(f'<div class="sidebar-feedback-card"><p class="sidebar-feedback-query">{qt}...</p><p class="sidebar-feedback-stars">{"\u2b50"*r} ({r}/5)</p></div>', unsafe_allow_html=True)
        st.divider()
    st.markdown(f'<p style="font-size:0.85rem;font-weight:700;color:#FFD54F !important;">{RESTAURANT_EMOJI} {RESTAURANT_NAME}</p>', unsafe_allow_html=True)
    st.markdown(f'<div class="sidebar-info-box"><p class="sidebar-info-title">\U0001f4ca Menu Stats</p><p class="sidebar-info-item">\U0001f37d\ufe0f Total Dishes: <strong>{len(menu_items)}</strong></p><p class="sidebar-info-item">\U0001f30d Cuisines: <strong>{len(menu_cuisines)}</strong></p><p class="sidebar-info-item">\U0001f4b0 Price Range: <strong>\u20b9{menu_price_range["min"]} \u2014 \u20b9{menu_price_range["max"]}</strong></p></div>', unsafe_allow_html=True)
    st.divider()
    st.markdown('<p style="font-size:0.85rem;font-weight:700;color:#FFD54F !important;">\U0001f4a1 How to Use</p>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-info-box"><p class="sidebar-info-title">\U0001f6d2 Order a Dish</p><p class="sidebar-info-item">Type: <em>"I want to order Paneer Tikka"</em></p><p class="sidebar-info-item">Then type: <em>"confirm"</em> to place it</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-info-box"><p class="sidebar-info-title">\U0001f50d Ask Questions</p><p class="sidebar-info-item"><em>"Vegan dishes under \u20b9300"</em></p><p class="sidebar-info-item"><em>"Dishes without nuts"</em></p></div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-info-box"><p class="sidebar-info-title">\u2b50 Loyalty Program</p><p class="sidebar-info-item">Place 3 orders to unlock <strong>10% OFF</strong></p></div>', unsafe_allow_html=True)
    st.divider()
    st.button("\U0001f5d1\ufe0f Clear Chat", use_container_width=True, on_click=on_clear_chat)

if not st.session_state.user_logged_in:
    st.markdown(f'<div class="welcome-card"><h1>{RESTAURANT_EMOJI} Welcome to {RESTAURANT_NAME}</h1><p>{RESTAURANT_TAGLINE} \u2014 Powered by AI</p></div>', unsafe_allow_html=True)
    render_agent_cards()
    st.markdown("### \U0001f464 Enter your name to get started")
    _, lc, _ = st.columns([1, 2, 1])
    with lc:
        username = st.text_input("Your Name", placeholder="e.g., Nipun", label_visibility="collapsed")
        if st.button("\U0001f680 Start Ordering", use_container_width=True, type="primary"):
            if username.strip():
                ud = order_mgr.get_or_create_user(username.strip())
                st.session_state.user_logged_in = True; st.session_state.username = username.strip(); st.session_state.user_data = ud; st.rerun()
            else: st.warning("Please enter your name!")
    st.stop()

pending_trigger = st.session_state.trigger_query
if pending_trigger: st.session_state.trigger_query = None

if st.session_state.current_page == "Chat":
    if st.session_state.show_nutrition_picker and not pending_trigger:
        st.markdown(f'<div class="welcome-card"><h1>\U0001f4ca {RESTAURANT_NAME} \u2014 Nutrition Info</h1><p>Choose a nutrition filter to find the right dishes!</p></div>', unsafe_allow_html=True)
        st.markdown("### \U0001f50d Choose Nutrition Filter")
        n1, n2, n3 = st.columns(3)
        with n1:
            st.markdown('<div class="category-card"><div class="category-icon">\U0001f957</div><div class="category-title">Under 300 Cal</div></div>', unsafe_allow_html=True)
            st.button("\U0001f957 Under 300 Calories", key="nut_low", use_container_width=True, on_click=on_nutrition_select, args=("low_cal",))
        with n2:
            st.markdown('<div class="category-card"><div class="category-icon">\U0001f96c</div><div class="category-title">Under 200 Cal</div></div>', unsafe_allow_html=True)
            st.button("\U0001f96c Under 200 Calories", key="nut_ultra", use_container_width=True, on_click=on_nutrition_select, args=("ultra_low",))
        with n3:
            st.markdown('<div class="category-card"><div class="category-icon">\U0001f4aa</div><div class="category-title">High Calorie (500+)</div></div>', unsafe_allow_html=True)
            st.button("\U0001f4aa High Calorie Dishes", key="nut_high", use_container_width=True, on_click=on_nutrition_select, args=("high_cal",))
        n4, n5, n6 = st.columns(3)
        with n4:
            st.markdown('<div class="category-card"><div class="category-icon">\U0001f966</div><div class="category-title">Veg Healthy</div></div>', unsafe_allow_html=True)
            st.button("\U0001f966 Veg Low-Calorie", key="nut_vegh", use_container_width=True, on_click=on_nutrition_select, args=("veg_healthy",))
        with n5:
            st.markdown('<div class="category-card"><div class="category-icon">\U0001f357</div><div class="category-title">Non-Veg Healthy</div></div>', unsafe_allow_html=True)
            st.button("\U0001f357 Non-Veg Low-Cal", key="nut_nvh", use_container_width=True, on_click=on_nutrition_select, args=("nonveg_healthy",))
        with n6:
            st.markdown('<div class="category-card"><div class="category-icon">\U0001f4ca</div><div class="category-title">All Nutrition</div></div>', unsafe_allow_html=True)
            st.button("\U0001f4ca Full Nutrition List", key="nut_all", use_container_width=True, on_click=on_nutrition_select, args=("all_nutrition",))
        st.divider()
        st.markdown("\U0001f4ac **Or type your specific nutrition query below!**")
    elif st.session_state.show_spice_picker and not pending_trigger:
        st.markdown(f'<div class="welcome-card"><h1>\U0001f336\ufe0f {RESTAURANT_NAME} \u2014 Spice Levels</h1><p>Choose your preferred spice level!</p></div>', unsafe_allow_html=True)
        st.markdown("### \U0001f525 Choose Spice Level")
        s1, s2, s3, s4 = st.columns(4)
        with s1:
            st.markdown('<div class="category-card"><div class="category-icon">\U0001f33f</div><div class="category-title">Mild</div></div>', unsafe_allow_html=True)
            st.button("\U0001f33f Mild", key="sp_mild", use_container_width=True, on_click=on_spice_select, args=("mild",))
        with s2:
            st.markdown('<div class="category-card"><div class="category-icon">\U0001f336\ufe0f</div><div class="category-title">Medium</div></div>', unsafe_allow_html=True)
            st.button("\U0001f336\ufe0f Medium", key="sp_med", use_container_width=True, on_click=on_spice_select, args=("medium",))
        with s3:
            st.markdown('<div class="category-card"><div class="category-icon">\U0001f525</div><div class="category-title">Spicy</div></div>', unsafe_allow_html=True)
            st.button("\U0001f525 Spicy", key="sp_spicy", use_container_width=True, on_click=on_spice_select, args=("spicy",))
        with s4:
            st.markdown('<div class="category-card"><div class="category-icon">\U0001f480</div><div class="category-title">Extra Spicy</div></div>', unsafe_allow_html=True)
            st.button("\U0001f480 Extra Spicy", key="sp_extra", use_container_width=True, on_click=on_spice_select, args=("extra_spicy",))
        st.divider()
        st.markdown("\U0001f4ac **Or type your own spice query below!**")
    elif st.session_state.show_allergen_picker and not pending_trigger:
        st.markdown(f'<div class="welcome-card"><h1>\u26a0\ufe0f {RESTAURANT_NAME} \u2014 Allergen Check</h1><p>Select your dietary requirement to find safe dishes!</p></div>', unsafe_allow_html=True)
        st.markdown("### \U0001f50d Choose Allergen Filter")
        a1, a2, a3 = st.columns(3)
        with a1:
            st.markdown('<div class="category-card"><div class="category-icon">\U0001f95b</div><div class="category-title">Dairy-Free</div></div>', unsafe_allow_html=True)
            st.button("\U0001f95b Dairy-Free", key="alg_dairy", use_container_width=True, on_click=on_allergen_select, args=("dairy_free",))
        with a2:
            st.markdown('<div class="category-card"><div class="category-icon">\U0001f95c</div><div class="category-title">Nut-Free</div></div>', unsafe_allow_html=True)
            st.button("\U0001f95c Nut-Free", key="alg_nut", use_container_width=True, on_click=on_allergen_select, args=("nut_free",))
        with a3:
            st.markdown('<div class="category-card"><div class="category-icon">\U0001f33e</div><div class="category-title">Gluten-Free</div></div>', unsafe_allow_html=True)
            st.button("\U0001f33e Gluten-Free", key="alg_gluten", use_container_width=True, on_click=on_allergen_select, args=("gluten_free",))
        a4, a5, a6 = st.columns(3)
        with a4:
            st.markdown('<div class="category-card"><div class="category-icon">\U0001f331</div><div class="category-title">Vegan</div></div>', unsafe_allow_html=True)
            st.button("\U0001f331 Vegan", key="alg_vegan", use_container_width=True, on_click=on_allergen_select, args=("vegan",))
        with a5:
            st.markdown('<div class="category-card"><div class="category-icon">\U0001f4aa</div><div class="category-title">Low Calorie</div></div>', unsafe_allow_html=True)
            st.button("\U0001f4aa Low Calorie", key="alg_lowcal", use_container_width=True, on_click=on_allergen_select, args=("low_calorie",))
        with a6:
            st.markdown('<div class="category-card"><div class="category-icon">\u2705</div><div class="category-title">No Allergens</div></div>', unsafe_allow_html=True)
            st.button("\u2705 All-Safe", key="alg_safe", use_container_width=True, on_click=on_allergen_select, args=("all_safe",))
        st.divider()
        st.markdown("\U0001f4ac **Or type your specific allergen query below!**")
    elif st.session_state.show_category_picker and not pending_trigger:
        st.markdown(f'<div class="welcome-card"><h1>\U0001f3c6 {RESTAURANT_NAME} \u2014 Popular Items</h1><p>Choose a category!</p></div>', unsafe_allow_html=True)
        cat1, cat2, cat3 = st.columns(3)
        with cat1:
            st.markdown('<div class="category-card"><div class="category-icon">\U0001f96c</div><div class="category-title">Vegetarian</div></div>', unsafe_allow_html=True)
            st.button("\U0001f96c Veg Items", key="cat_veg", use_container_width=True, on_click=on_category_select, args=("veg",))
        with cat2:
            st.markdown('<div class="category-card"><div class="category-icon">\U0001f357</div><div class="category-title">Non-Vegetarian</div></div>', unsafe_allow_html=True)
            st.button("\U0001f357 Non-Veg Items", key="cat_nonveg", use_container_width=True, on_click=on_category_select, args=("nonveg",))
        with cat3:
            st.markdown('<div class="category-card"><div class="category-icon">\U0001f37d\ufe0f</div><div class="category-title">All Categories</div></div>', unsafe_allow_html=True)
            st.button("\U0001f37d\ufe0f All Items", key="cat_all", use_container_width=True, on_click=on_category_select, args=("all",))
        st.divider()
        st.markdown("\U0001f4ac **Or type your own query below!**")
    elif st.session_state.show_welcome and not pending_trigger:
        ud = st.session_state.user_data
        if ud.get("is_returning"):
            wo = ud.get("total_orders", 0)
            st.markdown(f'<div class="welcome-card"><h1>{RESTAURANT_EMOJI} Welcome Back, {st.session_state.username}! \U0001f44b</h1><p>You have made {wo} orders with us.</p></div>', unsafe_allow_html=True)
            if wo >= 3: st.markdown('<div class="discount-banner">\U0001f389 LOYALTY REWARD! <strong>10% OFF</strong> on your next order! \U0001f389</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="welcome-card"><h1>{RESTAURANT_EMOJI} Hi {st.session_state.username}! Welcome to {RESTAURANT_NAME} \U0001f44b</h1><p>I am your intelligent menu assistant. Here is how I can help:</p></div>', unsafe_allow_html=True)
        render_agent_cards()
        st.markdown("### \U0001f3af Our Services")
        r1c1, r1c2, r1c3, r1c4 = st.columns(4)
        with r1c1:
            st.markdown('<div class="service-card"><div class="service-icon">\U0001f371</div><div class="service-title">Special Thali</div><div class="service-desc">6-item combo \u2014 \u20b9299</div></div>', unsafe_allow_html=True)
            st.button("Select", key="svc_thali", use_container_width=True, on_click=on_service_click, args=("I want to order the Special Thali combo meal",))
        with r1c2:
            st.markdown('<div class="service-card"><div class="service-icon">\U0001f3c6</div><div class="service-title">Popular Items</div><div class="service-desc">Top dishes by category</div></div>', unsafe_allow_html=True)
            st.button("Select", key="svc_popular", use_container_width=True, on_click=on_popular_items_click)
        with r1c3:
            st.markdown('<div class="service-card"><div class="service-icon">\u26a0\ufe0f</div><div class="service-title">Allergen Check</div><div class="service-desc">Safe dining options</div></div>', unsafe_allow_html=True)
            st.button("Select", key="svc_allergen", use_container_width=True, on_click=on_allergen_click)
        with r1c4:
            st.markdown('<div class="service-card"><div class="service-icon">\u2b50</div><div class="service-title">Recommendations</div><div class="service-desc">Top rated dishes</div></div>', unsafe_allow_html=True)
            st.button("Select", key="svc_recommend", use_container_width=True, on_click=on_service_click, args=("List the top 10 highest rated dishes with rating above 4 stars. For EACH dish show: dish name, cuisine, price, rating. Show ALL 10 in a numbered list.",))
        r2c1, r2c2, r2c3, r2c4 = st.columns(4)
        with r2c1:
            st.markdown('<div class="service-card"><div class="service-icon">\U0001f4b0</div><div class="service-title">Budget Friendly</div><div class="service-desc">Dishes within budget</div></div>', unsafe_allow_html=True)
            st.button("Select", key="svc_budget", use_container_width=True, on_click=on_service_click, args=("List ALL vegetarian dishes priced under 200 rupees. For EACH dish show: dish name, cuisine, price, rating. Show all in a numbered list.",))
        with r2c2:
            st.markdown('<div class="service-card"><div class="service-icon">\U0001f336\ufe0f</div><div class="service-title">Spice Levels</div><div class="service-desc">Filter by spice level</div></div>', unsafe_allow_html=True)
            st.button("Select", key="svc_spice", use_container_width=True, on_click=on_spice_click)
        with r2c3:
            st.markdown('<div class="service-card"><div class="service-icon">\U0001f4ca</div><div class="service-title">Nutrition Info</div><div class="service-desc">Calories & healthy choices</div></div>', unsafe_allow_html=True)
            st.button("Select", key="svc_nutrition", use_container_width=True, on_click=on_nutrition_click)
        with r2c4:
            st.markdown('<div class="service-card"><div class="service-icon">\U0001f370</div><div class="service-title">Desserts & Drinks</div><div class="service-desc">Sweet treats & beverages</div></div>', unsafe_allow_html=True)
            st.button("Select", key="svc_dessert", use_container_width=True, on_click=on_service_click, args=("List ALL desserts and beverages available. For EACH item show: dish name, cuisine, price, calories. Show all in a numbered list.",))
        st.divider()
        st.markdown("\U0001f4ac **Or just type your question below!**")
    for msg in st.session_state.messages:
        avatar = "\U0001f9d1\u200d\U0001f4bb" if msg["role"] == "user" else "\U0001f916"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])
            if msg.get("order_receipt"): display_order_receipt(msg["order_receipt"])
            if msg["role"] == "assistant" and msg.get("metrics_data"):
                m = msg["metrics_data"]
                if m.get("overall_accuracy"):
                    render_metrics_card(m)
                    render_rating_bar(m.get("log_id"), msg.get("qc", 0))
    user_input = st.chat_input(f"Ask about {RESTAURANT_NAME} menu, place an order, check allergens...")
    if pending_trigger: user_input = pending_trigger
    if user_input:
        st.session_state.show_welcome = False; _reset_pickers(); st.session_state.query_count += 1
        confirm_keywords = ["confirm order", "yes", "confirm", "place order", "yes please", "y", "ok", "sure"]
        if st.session_state.pending_order and user_input.lower().strip() in confirm_keywords:
            process_order_confirmation(); st.rerun()
        else:
            st.session_state.pending_order = None; process_query(user_input)

elif st.session_state.current_page == "Orders":
    st.markdown(f"## \U0001f4dc Order History at {RESTAURANT_NAME}")
    ud = st.session_state.user_data
    if ud:
        stats = order_mgr.get_user_stats(ud["user_id"])
        if stats:
            oc1, oc2, oc3, oc4 = st.columns(4)
            oc1.metric("\U0001f4e6 Total Orders", stats["total_orders"])
            oc2.metric("\U0001f4b0 Total Spent", f"\u20b9{stats['total_spent']}")
            oc3.metric("\U0001f3c6 Loyalty", "\u2b50 Yes" if stats["is_loyalty_member"] else "Not yet")
            oc4.metric("\U0001f381 Discount", f"{stats['discount_percent']}%")
            st.divider()
        orders = order_mgr.get_order_history(ud["user_id"])
        if orders:
            for o in orders:
                with st.expander(f"\U0001f9fe {o['order_id']} \u2014 \u20b9{o['final_amount']} \u2014 {o['status'].upper()}"):
                    st.write(f"**Date:** {o['date']}"); st.write(f"**Items:** {', '.join(o['items'])}")
                    st.write(f"**Subtotal:** \u20b9{o['subtotal']}")
                    if o["discount"] > 0: st.write(f"**Discount:** -\u20b9{o['discount']} (Loyalty)")
                    st.write(f"**Final:** \u20b9{o['final_amount']}"); st.write(f"**Status:** \u2705 {o['status']}")
        else: st.info("\U0001f4ed No orders yet!")

elif st.session_state.current_page == "Analytics":
    st.markdown(f"## \U0001f4ca {RESTAURANT_NAME} \u2014 Analytics Dashboard")
    ak1, ak2, ak3, ak4, ak5 = st.columns(5)
    ak1.metric("Total Queries", metrics["total_queries"]); ak2.metric("Avg Accuracy", f"{metrics['avg_accuracy']}%")
    ak3.metric("Avg Faithfulness", f"{metrics['avg_faithfulness']}%"); ak4.metric("Avg Relevance", f"{metrics['avg_relevance']}%")
    rv = f"{metrics['avg_user_rating']}\u2b50" if metrics["avg_user_rating"] > 0 else "N/A"
    ak5.metric("Avg Rating", rv)
    st.divider(); st.markdown("### \U0001f4dc Recent Query Logs")
    logs = logger.get_recent_logs(15)
    if logs:
        for log in logs:
            qt = log.get("query","N/A")[:80]; acc = log.get("overall_accuracy",0); vr = log.get("validation_result","N/A"); ur = log.get("user_rating") or "N/A"
            st.markdown(f'<div class="history-item"><strong>Q:</strong> {qt}... | \U0001f3af {acc}% | \u2705 {vr} | \u2b50 {ur}</div>', unsafe_allow_html=True)
    else: st.info("No logs yet!")
