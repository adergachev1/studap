import streamlit as st
import time
import requests
import json
import uuid

# ---------- КОНФИГ ----------
st.set_page_config(
    page_title="СТУДАП",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------- ИНИЦИАЛИЗАЦИЯ ----------
if 'page' not in st.session_state:
    st.session_state.page = 'login'
if 'mode' not in st.session_state:
    st.session_state.mode = "Препод-Дьявол"
if 'app_mode' not in st.session_state:
    st.session_state.app_mode = "check"
if 'giga_token' not in st.session_state:
    st.session_state.giga_token = None
if 'giga_token_expires' not in st.session_state:
    st.session_state.giga_token_expires = 0
if 'gen_style' not in st.session_state:
    st.session_state.gen_style = "Научный"
if 'last_gen_style' not in st.session_state:
    st.session_state.last_gen_style = ""
if 'input_key' not in st.session_state:
    st.session_state.input_key = 0

if 'chat_history' not in st.session_state:
    st.session_state.chat_history = {
        "Препод-Дьявол": [],
        "Детектор воды": [],
        "Антиплагиат": [],
        "Стиль профессора": []
    }
if 'generated_text' not in st.session_state:
    st.session_state.generated_text = ""

GIGA_AUTH = "MDFhMDRjZTItNmUyZi03MjRiLWJhNzctYmExNGI4ODQyZDQxOjA4NTg4NzE4LTk2MDYtNDY1Zi1iZjE1LWQ4YzA5NDRmMjA3Yw=="

# ---------- ФУНКЦИИ GIGACHAT ----------
def get_giga_token():
    url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "application/json",
        "RqUID": str(uuid.uuid4()),
        "Authorization": f"Basic {GIGA_AUTH}"
    }
    data = {"grant_type": "client_credentials", "scope": "GIGACHAT_API_PERS"}
    try:
        response = requests.post(url, headers=headers, data=data, verify=False)
        if response.status_code == 200:
            token_data = response.json()
            st.session_state.giga_token = token_data["access_token"]
            st.session_state.giga_token_expires = time.time() + token_data["expires_at"] - 10
            return token_data["access_token"]
        else:
            return None
    except:
        return None

def ask_gigachat(prompt, mode="Препод-Дьявол", is_generation=False):
    if not st.session_state.giga_token or time.time() > st.session_state.giga_token_expires:
        token = get_giga_token()
        if not token:
            return "❌ Ошибка: не удалось получить токен доступа к GigaChat."
    
    url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"
    
    if is_generation:
        system_prompt = "Ты — профессиональный писатель и генератор текстов. Создай текст по запросу пользователя в указанном стиле. Отвечай только текстом, без пояснений."
    else:
        system_prompts = {
            "Препод-Дьявол": "Ты — строгий профессор-дьявол. Находишь малейшие ошибки, логические противоречия и слабые места в тексте. Максимально жесткий и требовательный. Отвечай на русском языке. Дай конкретные советы по улучшению.",
            "Детектор воды": "Ты — эксперт по анализу текста. Находи 'воду' — пустые фразы, повторы, штампы, слова-паразиты. Покажи процент воды. Предлагай замены. Отвечай на русском.",
            "Антиплагиат": "Ты — детектор плагиата. Анализируй текст на уникальность. Отмечай подозрительные фразы, клише. Оцени уникальность в процентах. Предлагай переформулировки. Отвечай на русском.",
            "Стиль профессора": "Ты — стилист. Анализируй стиль текста: длина предложений, словарный запас, академичность. Находи несоответствия, предлагай улучшения. Отвечай на русском."
        }
        system_prompt = system_prompts.get(mode, system_prompts["Препод-Дьявол"])
    
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Authorization": f"Bearer {st.session_state.giga_token}"
    }
    
    data = {
        "model": "GigaChat",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.8 if is_generation else 0.7,
        "max_tokens": 2000,
        "stream": False
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, verify=False)
        if response.status_code == 200:
            result = response.json()
            return result["choices"][0]["message"]["content"]
        else:
            return f"❌ Ошибка API: {response.status_code}"
    except Exception as e:
        return f"❌ Ошибка: {str(e)}"

# ============================================
# ========== СТРАНИЦА 1: ЛОГИН ==============
# ============================================
def login_page():
    st.markdown("""
    <div style="text-align:center; padding: 40px 20px 20px 20px;">
        <div style="font-size:72px; font-weight:900; letter-spacing:4px; color: #0284c7;">
            🎓 СТУДАП
        </div>
        <div style="color:#0c4a6e; font-size:20px; font-weight:500; margin-top:10px;">
            Определи уровень <span style="color:#0284c7; font-weight:700;">плагиата</span> и лишней <span style="color:#0284c7; font-weight:700;">воды</span> в своем тексте с помощью ИИ
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("---")
        
        if st.button("✍️ Генерация текста", use_container_width=True):
            st.session_state.page = 'main'
            st.session_state.app_mode = 'generate'
            st.rerun()
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        if st.button("🔍 Проверка текста", use_container_width=True):
            st.session_state.page = 'main'
            st.session_state.app_mode = 'check'
            st.rerun()
    
    st.markdown("""
    <style>
        .stButton button {
            border-radius: 16px !important;
            font-size: 18px !important;
            font-weight: 600 !important;
            padding: 18px 30px !important;
            transition: all 0.3s ease !important;
            border: none !important;
            width: 100% !important;
            box-shadow: 0 4px 20px rgba(0,0,0,0.15) !important;
        }
        .stButton button:first-of-type {
            background: linear-gradient(135deg, #8b5cf6, #6d28d9) !important;
            color: white !important;
        }
        .stButton button:first-of-type:hover {
            transform: translateY(-3px) scale(1.02) !important;
            box-shadow: 0 8px 30px rgba(139, 92, 246, 0.5) !important;
        }
        .stButton button:last-of-type {
            background: linear-gradient(135deg, #0ea5e9, #0284c7) !important;
            color: white !important;
        }
        .stButton button:last-of-type:hover {
            transform: translateY(-3px) scale(1.02) !important;
            box-shadow: 0 8px 30px rgba(14, 165, 233, 0.5) !important;
        }
        .stButton {
            text-align: center !important;
        }
    </style>
    """, unsafe_allow_html=True)

# ============================================
# ========== СТРАНИЦА 2: ОСНОВНАЯ ===========
# ============================================
def main_page():
    modes = [
        {"id": "Препод-Дьявол", "icon": "👿", "desc": "Максимально жесткая проверка", "badge": "HARD"},
        {"id": "Детектор воды", "icon": "💧", "desc": "Найдет лишнюю воду", "badge": ""},
        {"id": "Антиплагиат", "icon": "🔥", "desc": "Проверит уникальность", "badge": ""},
        {"id": "Стиль профессора", "icon": "🎯", "desc": "Сравнит стиль", "badge": "BETA"},
    ]
    
    gen_styles = [
        {"id": "Научный", "icon": "🔬", "desc": "Академический, с терминами"},
        {"id": "Разговорный", "icon": "💬", "desc": "Простой, как в блоге"},
        {"id": "Деловой", "icon": "💼", "desc": "Официально-деловой стиль"},
        {"id": "Художественный", "icon": "🎨", "desc": "Литературный, образный"},
        {"id": "Новостной", "icon": "📰", "desc": "Как в СМИ"},
        {"id": "Философский", "icon": "🧠", "desc": "Глубокий, размышления"},
    ]
    
    left_col, right_col = st.columns([1, 3])
    
    # ---------- ЛЕВАЯ КОЛОНКА ----------
    with left_col:
        if st.button("🏠 Главная", use_container_width=True):
            st.session_state.page = 'login'
            st.rerun()
        
        st.markdown("<hr style='border-color:#e2e8f0; margin:12px 0;'>", unsafe_allow_html=True)
        
        if st.session_state.app_mode == "check":
            st.markdown("""
            <div style="background: #dbeafe; border-radius: 12px; padding: 10px; text-align: center; border: 2px solid #0284c7; margin-bottom: 12px;">
                <span style="color: #0284c7; font-weight: 700;">🔍 ПРОВЕРКА</span>
            </div>
            """, unsafe_allow_html=True)
            
            for m in modes:
                is_active = st.session_state.mode == m["id"]
                msg_count = len(st.session_state.chat_history.get(m["id"], []))
                
                bg = "#bae6fd" if is_active else "white"
                border = "2px solid #0284c7" if is_active else "1px solid #e2e8f0"
                text_color = "#0c4a6e" if is_active else "#475569"
                
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.markdown(f"""
                    <div style="background:{bg}; border-radius:12px; padding:12px 16px; border:{border};">
                        <div style="display:flex; align-items:center; justify-content:space-between;">
                            <span style="font-weight:600; font-size:15px; color:{text_color};">{m['icon']} {m['id']}</span>
                            <span style="background:#0284c7; color:white; font-size:10px; padding:2px 10px; border-radius:20px;">{m['badge']}</span>
                        </div>
                        <div style="font-size:12px; color:#64748b; margin-top:2px;">{m['desc']}</div>
                        <div style="font-size:11px; color:#94a3b8; margin-top:2px;">💬 {msg_count} сообщений</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col2:
                    if st.button("▶", key=f"mode_{m['id']}"):
                        if st.session_state.mode != m['id']:
                            st.session_state.mode = m['id']
                            st.rerun()
        
        else:
            st.markdown("""
            <div style="background: #ede9fe; border-radius: 12px; padding: 10px; text-align: center; border: 2px solid #7c3aed; margin-bottom: 12px;">
                <span style="color: #6d28d9; font-weight: 700;">✍️ ГЕНЕРАЦИЯ</span>
            </div>
            """, unsafe_allow_html=True)
            
            for s in gen_styles:
                is_active = st.session_state.gen_style == s["id"]
                bg = "#ede9fe" if is_active else "white"
                border = "2px solid #7c3aed" if is_active else "1px solid #e2e8f0"
                text_color = "#4c1d95" if is_active else "#475569"
                
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.markdown(f"""
                    <div style="background:{bg}; border-radius:12px; padding:12px 16px; border:{border};">
                        <div style="font-weight:600; font-size:15px; color:{text_color};">{s['icon']} {s['id']}</div>
                        <div style="font-size:12px; color:#64748b; margin-top:2px;">{s['desc']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col2:
                    if st.button("▶", key=f"gen_{s['id']}"):
                        if st.session_state.gen_style != s["id"]:
                            st.session_state.gen_style = s["id"]
                            st.session_state.generated_text = ""
                            st.session_state.last_gen_style = ""
                            st.rerun()
        
        st.markdown("<hr style='border-color:#e2e8f0; margin:16px 0;'>", unsafe_allow_html=True)
        if st.button("⬅️ Выйти", use_container_width=True):
            st.session_state.page = 'login'
            st.rerun()
        
        st.markdown("""
        <div style="background:#f0f9ff; border-radius:12px; padding:10px; text-align:center; margin-top:10px; border:1px solid #bae6fd;">
            <span style="color:#0284c7; font-size:13px;">🤖 GigaChat активен</span>
        </div>
        """, unsafe_allow_html=True)
    
    # ---------- ПРАВАЯ КОЛОНКА ----------
    with right_col:
        if st.session_state.app_mode == "check":
            # Режим ПРОВЕРКИ
            mode_icons = {"Препод-Дьявол": "👿", "Детектор воды": "💧", "Антиплагиат": "🔥", "Стиль профессора": "🎯"}
            mode_colors = {
                "Препод-Дьявол": "#dc2626", 
                "Детектор воды": "#0284c7", 
                "Антиплагиат": "#f59e0b", 
                "Стиль профессора": "#8b5cf6"
            }
            mode_descs = {
                "Препод-Дьявол": "Максимально жесткая проверка",
                "Детектор воды": "Найдет пустые фразы и повторы",
                "Антиплагиат": "Проверит уникальность текста",
                "Стиль профессора": "Сравнит с академическим стилем"
            }
            
            current_icon = mode_icons.get(st.session_state.mode, "🤖")
            current_color = mode_colors.get(st.session_state.mode, "#0284c7")
            current_desc = mode_descs.get(st.session_state.mode, "")
            current_messages = st.session_state.chat_history.get(st.session_state.mode, [])
            
            st.markdown(f"""
            <div style="background: white; border-radius: 16px; padding: 16px 24px; border: 2px solid #bae6fd; margin-bottom: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.05);">
                <div style="display: flex; align-items: center; gap: 12px;">
                    <span style="font-size: 32px;">{current_icon}</span>
                    <div>
                        <div style="color: #0c4a6e; font-size: 20px; font-weight: 700;">{st.session_state.mode}</div>
                        <div style="color: {current_color}; font-size: 13px; font-weight: 500;">{current_desc}</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # ---------- ЧАТ ----------
            if not current_messages:
                st.markdown("""
                <div style="text-align:center; padding:60px 20px; color:#94a3b8;">
                    <div style="font-size:56px; margin-bottom:12px;">💬</div>
                    <div style="font-size:18px; font-weight:500; color:#475569;">Начните диалог</div>
                    <div style="font-size:14px; opacity:0.6; color:#94a3b8; margin-top:6px;">Вставьте текст в поле ниже</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                for msg in current_messages:
                    if msg["role"] == "user":
                        st.markdown(f"""
                        <div style="background:#dbeafe; color:#0c4a6e; padding:12px 18px; border-radius:18px 18px 4px 18px; margin:8px 0 8px auto; max-width:85%; font-size:15px; line-height:1.6; white-space:pre-wrap; word-wrap:break-word; box-shadow:0 2px 8px rgba(0,0,0,0.06); border:1px solid #bfdbfe;">
                            {msg["content"]}
                            <div style="font-size:10px; color:#94a3b8; margin-top:4px; text-align:right;">{msg.get("time", "")}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div style="background:white; color:#1e293b; padding:12px 18px; border-radius:18px 18px 18px 4px; margin:8px auto 8px 0; max-width:85%; font-size:15px; line-height:1.6; white-space:pre-wrap; word-wrap:break-word; box-shadow:0 2px 8px rgba(0,0,0,0.06); border:1px solid #e2e8f0;">
                            {msg["content"]}
                            <div style="font-size:10px; color:#94a3b8; margin-top:4px; text-align:right;">{msg.get("time", "")}</div>
                        </div>
                        """, unsafe_allow_html=True)
            
            # ---------- ПОЛЕ ВВОДА ----------
            col1, col2 = st.columns([5, 1])
            with col1:
                user_input = st.text_area(
                    "",
                    placeholder="📝 Вставьте текст для анализа...",
                    key=f"user_text_{st.session_state.input_key}",
                    height=80,
                    label_visibility="collapsed"
                )
            with col2:
                st.write("")
                st.write("")
                send_btn = st.button("📤 Отправить", key="send_btn", use_container_width=True)
            
            if send_btn and user_input.strip():
                text_to_send = user_input.strip()
                current_mode = st.session_state.mode
                
                st.session_state.chat_history[current_mode].append({
                    "role": "user",
                    "content": text_to_send,
                    "time": time.strftime("%H:%M")
                })
                
                with st.spinner("🧠 Анализирую..."):
                    response = ask_gigachat(text_to_send, current_mode, is_generation=False)
                    st.session_state.chat_history[current_mode].append({
                        "role": "ai",
                        "content": response,
                        "time": time.strftime("%H:%M")
                    })
                
                # Меняем ключ, чтобы создать новое поле ввода (очищаем)
                st.session_state.input_key += 1
                st.rerun()
        
        else:
            # ---------- РЕЖИМ ГЕНЕРАЦИИ ----------
            gen_style = st.session_state.gen_style
            
            st.markdown(f"""
            <div style="background: white; border-radius: 16px; padding: 16px 24px; border: 2px solid #ede9fe; margin-bottom: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.05);">
                <div style="display: flex; align-items: center; gap: 12px;">
                    <span style="font-size: 32px;">✍️</span>
                    <div>
                        <div style="color: #4c1d95; font-size: 20px; font-weight: 700;">Генерация текста</div>
                        <div style="color: #7c3aed; font-size: 13px; font-weight: 500;">Стиль: {gen_style}</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Поле для темы
            topic_key = f"topic_input_{gen_style}"
            
            if topic_key not in st.session_state:
                st.session_state[topic_key] = ""
            
            topic_input = st.text_input(
                "Тема текста:",
                placeholder="Например: Влияние искусственного интеллекта на образование",
                key=topic_key
            )
            
            # КНОПКА ГЕНЕРАЦИИ
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                gen_btn = st.button("🚀 Сгенерировать текст", use_container_width=True)
            
            if gen_btn and topic_input.strip():
                with st.spinner("✍️ Создаю текст..."):
                    prompt = f"""Создай текст в стиле "{gen_style}" на тему: {topic_input.strip()}
                    Требования:
                    - Объем: 200-300 слов
                    - Стиль: {gen_style}
                    - Язык: русский
                    - Только текст, без пояснений
                    """
                    response = ask_gigachat(prompt, is_generation=True)
                    st.session_state.generated_text = response
                    st.session_state.last_gen_style = gen_style
                    st.session_state[topic_key] = ""
                    st.rerun()
            
            elif gen_btn and not topic_input.strip():
                st.warning("⚠️ Введите тему текста!")
            
            # Показываем сохраненный текст
            if st.session_state.generated_text and st.session_state.last_gen_style == gen_style:
                st.markdown(f"""
                <div style="background: white; border-radius: 16px; padding: 20px; border: 2px solid #ede9fe; margin-top: 16px; box-shadow: 0 2px 8px rgba(0,0,0,0.05);">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
                        <span style="color:#4c1d95; font-weight:700;">📄 Сгенерированный текст</span>
                        <span style="background:#ede9fe; color:#6d28d9; font-size:12px; padding:4px 12px; border-radius:20px;">{gen_style}</span>
                    </div>
                    <div style="color:#1e293b; font-size:15px; line-height:1.8; white-space:pre-wrap; word-wrap:break-word; background:#f8fafc; padding:16px; border-radius:12px; border:1px solid #e2e8f0;">
                        {st.session_state.generated_text}
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.session_state.generated_text = ""
    
    # ---------- СТИЛИ ----------
    st.markdown("""
    <style>
        .stTextArea textarea {
            border-radius: 12px !important;
            border: 2px solid #bae6fd !important;
            background: white !important;
            color: #0c4a6e !important;
            font-size: 15px !important;
        }
        .stTextArea textarea:focus {
            border-color: #0284c7 !important;
            box-shadow: 0 0 0 4px rgba(14, 165, 233, 0.1) !important;
        }
        .stTextInput input {
            border-radius: 12px !important;
            border: 2px solid #ede9fe !important;
            background: white !important;
            color: #1e293b !important;
            font-size: 15px !important;
            padding: 12px 16px !important;
        }
        .stTextInput input:focus {
            border-color: #7c3aed !important;
            box-shadow: 0 0 0 4px rgba(124, 58, 237, 0.1) !important;
        }
        .stButton button {
            border-radius: 12px !important;
            font-weight: 600 !important;
            transition: all 0.3s ease !important;
            border: none !important;
        }
        .stButton button:not([kind="secondaryFormSubmit"]) {
            background: linear-gradient(135deg, #8b5cf6, #6d28d9) !important;
            color: white !important;
            box-shadow: 0 4px 16px rgba(139, 92, 246, 0.3) !important;
            padding: 4px 12px !important;
            font-size: 14px !important;
            min-width: 40px !important;
        }
        .stButton button:not([kind="secondaryFormSubmit"]):hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 8px 24px rgba(139, 92, 246, 0.4) !important;
        }
        .stButton button[kind="secondaryFormSubmit"] {
            background: linear-gradient(135deg, #0ea5e9, #0284c7) !important;
            color: white !important;
            box-shadow: 0 4px 16px rgba(14, 165, 233, 0.3) !important;
        }
        .stButton button[kind="secondaryFormSubmit"]:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 8px 24px rgba(14, 165, 233, 0.4) !important;
        }
        .main {
            background: #f8fafc !important;
        }
        .stApp {
            background: #f8fafc !important;
        }
        .stColumn .stButton {
            padding: 0 !important;
        }
    </style>
    """, unsafe_allow_html=True)

# ============================================
# ========== РОУТИНГ =========================
# ============================================
if st.session_state.page == 'login':
    login_page()
else:
    main_page()