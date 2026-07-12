import os
import requests
import streamlit as st
from datetime import date

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8000")

st.set_page_config(page_title="Task Tracker", page_icon="✅", layout="centered")

# ---------------------------------------------------------------------------
# Session state init
# ---------------------------------------------------------------------------
if "token" not in st.session_state:
    st.session_state.token = None
if "username" not in st.session_state:
    st.session_state.username = None


def auth_headers():
    return {"Authorization": f"Bearer {st.session_state.token}"}


def is_logged_in():
    return st.session_state.token is not None


def logout():
    st.session_state.token = None
    st.session_state.username = None
    st.rerun()


# ---------------------------------------------------------------------------
# API helpers
# ---------------------------------------------------------------------------
def api_signup(username, email, password):
    try:
        r = requests.post(
            f"{BACKEND_URL}/auth/signup",
            json={"username": username, "email": email, "password": password},
            timeout=10,
        )
        return r
    except requests.exceptions.RequestException as e:
        return e


def api_login(username, password):
    try:
        r = requests.post(
            f"{BACKEND_URL}/auth/login",
            json={"username": username, "password": password},
            timeout=10,
        )
        return r
    except requests.exceptions.RequestException as e:
        return e


def api_get_tasks(status_filter=None):
    params = {}
    if status_filter and status_filter != "all":
        params["status"] = status_filter
    try:
        r = requests.get(
            f"{BACKEND_URL}/tasks", headers=auth_headers(), params=params, timeout=10
        )
        return r
    except requests.exceptions.RequestException as e:
        return e


def api_create_task(title, description, priority, due_date, status):
    payload = {
        "title": title,
        "description": description,
        "priority": priority,
        "due_date": str(due_date) if due_date else None,
        "status": status,
    }
    try:
        r = requests.post(
            f"{BACKEND_URL}/tasks", json=payload, headers=auth_headers(), timeout=10
        )
        return r
    except requests.exceptions.RequestException as e:
        return e


def api_update_task(task_id, payload):
    try:
        r = requests.put(
            f"{BACKEND_URL}/tasks/{task_id}",
            json=payload,
            headers=auth_headers(),
            timeout=10,
        )
        return r
    except requests.exceptions.RequestException as e:
        return e


def api_delete_task(task_id):
    try:
        r = requests.delete(
            f"{BACKEND_URL}/tasks/{task_id}", headers=auth_headers(), timeout=10
        )
        return r
    except requests.exceptions.RequestException as e:
        return e


# ---------------------------------------------------------------------------
# Auth pages
# ---------------------------------------------------------------------------
def render_login_signup():
    st.title("✅ Task Tracker")
    tab_login, tab_signup = st.tabs(["Login", "Sign up"])

    with tab_login:
        with st.form("login_form"):
            username = st.text_input("Username", key="login_username")
            password = st.text_input("Password", type="password", key="login_password")
            submitted = st.form_submit_button("Login")

        if submitted:
            if not username or not password:
                st.error("Please fill in both fields.")
            else:
                result = api_login(username, password)
                if isinstance(result, Exception):
                    st.error(f"Could not reach backend: {result}")
                elif result.status_code == 200:
                    data = result.json()
                    st.session_state.token = data.get("access_token")
                    st.session_state.username = username
                    st.success("Logged in!")
                    st.rerun()
                else:
                    try:
                        detail = result.json().get("detail", "Login failed")
                    except ValueError:
                        detail = "Login failed"
                    st.error(detail)

    with tab_signup:
        with st.form("signup_form"):
            new_username = st.text_input("Username", key="signup_username")
            new_email = st.text_input("Email", key="signup_email")
            new_password = st.text_input(
                "Password", type="password", key="signup_password"
            )
            new_password2 = st.text_input(
                "Confirm password", type="password", key="signup_password2"
            )
            submitted = st.form_submit_button("Create account")

        if submitted:
            if not new_username or not new_email or not new_password:
                st.error("Please fill in all fields.")
            elif new_password != new_password2:
                st.error("Passwords do not match.")
            else:
                result = api_signup(new_username, new_email, new_password)
                if isinstance(result, Exception):
                    st.error(f"Could not reach backend: {result}")
                elif result.status_code in (200, 201):
                    st.success("Account created! You can now log in.")
                else:
                    try:
                        detail = result.json().get("detail", "Signup failed")
                    except ValueError:
                        detail = "Signup failed"
                    st.error(detail)


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------
STATUS_OPTIONS = ["todo", "in-progress", "done"]
PRIORITY_OPTIONS = ["low", "medium", "high"]


def render_dashboard():
    st.sidebar.write(f"👤 Logged in as **{st.session_state.username}**")
    if st.sidebar.button("Logout"):
        logout()

    st.title("✅ My Tasks")

    with st.expander("➕ Add a new task"):
        with st.form("new_task_form", clear_on_submit=True):
            title = st.text_input("Title")
            description = st.text_area("Description", height=80)
            col1, col2, col3 = st.columns(3)
            with col1:
                priority = st.selectbox("Priority", PRIORITY_OPTIONS, index=1)
            with col2:
                status = st.selectbox("Status", STATUS_OPTIONS, index=0)
            with col3:
                due = st.date_input("Due date", value=None)
            create_submitted = st.form_submit_button("Add task")

        if create_submitted:
            if not title:
                st.error("Title is required.")
            else:
                result = api_create_task(title, description, priority, due, status)
                if isinstance(result, Exception):
                    st.error(f"Could not reach backend: {result}")
                elif result.status_code in (200, 201):
                    st.success("Task added.")
                    st.rerun()
                else:
                    st.error("Failed to create task.")

    st.divider()

    filter_choice = st.selectbox(
        "Filter by status", ["all"] + STATUS_OPTIONS, key="filter_status"
    )

    result = api_get_tasks(filter_choice)
    if isinstance(result, Exception):
        st.error(f"Could not reach backend: {result}")
        return
    if result.status_code == 401:
        st.warning("Session expired, please log in again.")
        logout()
        return
    if result.status_code != 200:
        st.error("Failed to load tasks.")
        return

    tasks = result.json()
    if not tasks:
        st.info("No tasks yet. Add one above!")
        return

    for task in tasks:
        task_id = task.get("id") or task.get("_id")
        with st.container(border=True):
            c1, c2 = st.columns([4, 1])
            with c1:
                st.markdown(f"**{task['title']}**")
                if task.get("description"):
                    st.caption(task["description"])
                meta = f"Priority: `{task.get('priority', '-')}`"
                if task.get("due_date"):
                    meta += f"  •  Due: `{task['due_date']}`"
                st.caption(meta)
            with c2:
                new_status = st.selectbox(
                    "Status",
                    STATUS_OPTIONS,
                    index=STATUS_OPTIONS.index(task.get("status", "todo")),
                    key=f"status_{task_id}",
                    label_visibility="collapsed",
                )
                if new_status != task.get("status"):
                    upd = api_update_task(task_id, {"status": new_status})
                    if not isinstance(upd, Exception) and upd.status_code == 200:
                        st.rerun()

            if st.button("🗑️ Delete", key=f"delete_{task_id}"):
                del_result = api_delete_task(task_id)
                if not isinstance(del_result, Exception) and del_result.status_code in (
                    200,
                    204,
                ):
                    st.rerun()
                else:
                    st.error("Failed to delete task.")


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------
if is_logged_in():
    render_dashboard()
else:
    render_login_signup()