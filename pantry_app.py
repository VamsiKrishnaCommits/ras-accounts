import streamlit as st
import json
import os
import csv
from io import StringIO
from datetime import date

PANTRY_FILE = "pantry.json"
RECIPES_FILE = "recipes.json"
ORDERS_FILE = "orders.json"
EXPENSES_FILE = "expenses.json"
C = "₹"


def load_json(path, default=None):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return default if default else {}


def save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def fmt(n):
    return f"{C}{n:,.0f}"


def download_csv(filename, columns, rows):
    output = StringIO()
    w = csv.writer(output)
    w.writerow(columns)
    w.writerows(rows)
    st.download_button("📥 Download CSV", output.getvalue(), filename, "text/csv", use_container_width=True)


st.set_page_config("RAS Accounts", layout="wide")
st.title("🧁 RAS Accounts")

orders = load_json(ORDERS_FILE, [])
pantry = load_json(PANTRY_FILE)
recipes = load_json(RECIPES_FILE)
expenses = load_json(EXPENSES_FILE, [])

# ─────────────────────── SESSION STATE INIT ────────────────────────
if "ingredients" not in st.session_state:
    st.session_state.ingredients = []
for k in ["labour_rate", "hours", "qty", "margin", "customization", "recipe_name"]:
    if k not in st.session_state:
        st.session_state[k] = 0 if k == "customization" else ("" if k == "recipe_name" else (100 if k == "labour_rate" else (4.0 if k == "hours" else (1 if k == "qty" else 20.0))))

# ────────────────────────── DASHBOARD ─────────────────────────────

def dashboard_tab():
    st.header("📊 Dashboard")

    total_orders = len(orders)
    pending = sum(1 for o in orders if o.get("status", "Pending") == "Pending")
    delivered = sum(1 for o in orders if o.get("status") == "Delivered")
    total_revenue = sum(o["cost"] for o in orders if o.get("status") == "Delivered")
    total_advance = sum(o["advance"] for o in orders)
    total_expenses = sum(e["amount"] for e in expenses)
    low_items = [n for n, i in pantry.items() if i["qty"] <= i.get("min", 0)]

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Orders", total_orders)
    m2.metric("Pending Delivery", pending)
    m3.metric("Delivered", delivered)
    m4.metric("Revenue (Delivered)", fmt(total_revenue))

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Advance Collected", fmt(total_advance))
    m2.metric("Total Expenses", fmt(total_expenses))
    m3.metric("Net Profit", fmt(total_revenue - total_expenses))
    m4.metric("Pantry Items", f"{len(pantry)} ({len(low_items)} low)")

    if low_items:
        st.error(f"⚠️ Low stock: {', '.join(low_items)}")

    if orders:
        st.subheader("📅 Upcoming Deliveries")
        upcoming = [o for o in orders if o.get("status", "Pending") == "Pending"]
        if upcoming:
            for o in sorted(upcoming, key=lambda x: x["delivery_date"]):
                st.write(f"  • {o['delivery_date']} — **{o['customer']}** — {o['item']} × {o['qty']}")
        else:
            st.info("No pending deliveries.")

# ─────────────────────────── ORDERS ───────────────────────────────

def orders_tab():
    st.header("📋 Orders")

    ot1, ot2, ot3 = st.tabs(["➕ New Order", "📋 All Orders", "👤 Customer History"])

    with ot1:
        with st.form("order_form"):
            customer = st.text_input("Customer name").strip()
            col1, col2 = st.columns(2)
            delivery_date = col1.date_input("Date of delivery")
            status = col2.selectbox("Status", ["Pending", "Delivered", "Cancelled"])
            item = st.text_input("Item (e.g. Chocolate Cake)").strip()
            col1, col2 = st.columns(2)
            qty = col1.number_input("Quantity", min_value=1, step=1)
            cost = col2.number_input("Total cost (₹)", min_value=0.0, step=10.0)
            advance = st.number_input("Advance paid (₹)", min_value=0.0, step=10.0)
            notes = st.text_area("Notes (optional)")
            if st.form_submit_button("✅ Add Order", use_container_width=True) and customer and item:
                orders.append({
                    "customer": customer,
                    "delivery_date": str(delivery_date),
                    "status": status,
                    "item": item,
                    "qty": qty,
                    "cost": cost,
                    "advance": advance,
                    "notes": notes,
                })
                save_json(ORDERS_FILE, orders)
                st.success(f"Order added for {customer}")
                st.rerun()

    with ot2:
        if not orders:
            st.info("No orders yet.")
        else:
            search = st.text_input("🔍 Search by customer", "").strip().lower()
            status_filter = st.multiselect("Filter by status", ["Pending", "Delivered", "Cancelled"], default=["Pending", "Delivered"])
            filtered = [o for o in orders if (not search or search in o["customer"].lower()) and o.get("status", "Pending") in status_filter]

            for i, o in enumerate(filtered):
                balance = o["cost"] - o["advance"]
                stat = o.get("status", "Pending")
                stat_icon = {"Pending": "🟡", "Delivered": "✅", "Cancelled": "❌"}.get(stat, "🟡")
                with st.expander(f"{stat_icon} **{o['customer']}** — {o['item']} × {o['qty']} — {fmt(o['cost'])}"):
                    col1, col2, col3 = st.columns(3)
                    col1.write(f"**Delivery:** {o['delivery_date']}")
                    col1.write(f"**Status:** {stat}")
                    col2.write(f"**Quantity:** {o['qty']}")
                    col2.write(f"**Cost:** {fmt(o['cost'])}")
                    col3.write(f"**Advance:** {fmt(o['advance'])}")
                    col3.markdown(f"**Balance:** :{'#ff4b4b' if balance > 0 else '#0ecb81'}[{fmt(balance)}]")
                    if o.get("notes"):
                        st.write(f"**Notes:** {o['notes']}")

                    col1, col2, col3, col4 = st.columns(4)
                    if col1.button("✅ Delivered", key=f"delv_{i}"):
                        o["status"] = "Delivered"
                        save_json(ORDERS_FILE, orders)
                        st.rerun()
                    if col2.button("🔄 Pending", key=f"pend_{i}"):
                        o["status"] = "Pending"
                        save_json(ORDERS_FILE, orders)
                        st.rerun()
                    if col3.button("❌ Cancel", key=f"can_{i}"):
                        o["status"] = "Cancelled"
                        save_json(ORDERS_FILE, orders)
                        st.rerun()

                    with st.expander("🧾 Invoice / Receipt"):
                        st.markdown(f"""
                        <div style="border:1px solid #ddd;padding:20px;border-radius:8px;font-family:monospace;">
                        <h3 style="text-align:center;">RAS Accounts</h3>
                        <hr>
                        <p><b>Customer:</b> {o['customer']}</p>
                        <p><b>Item:</b> {o['item']} × {o['qty']}</p>
                        <p><b>Delivery Date:</b> {o['delivery_date']}</p>
                        <p><b>Total:</b> {fmt(o['cost'])}</p>
                        <p><b>Advance Paid:</b> {fmt(o['advance'])}</p>
                        <p><b>Balance Due:</b> {fmt(balance)}</p>
                        <p><b>Status:</b> {stat}</p>
                        <hr>
                        <p style="text-align:center;">Thank you!</p>
                        </div>
                        """, unsafe_allow_html=True)

                    if col4.button("🗑 Delete", key=f"del_order_{i}"):
                        orders.remove(o)
                        save_json(ORDERS_FILE, orders)
                        st.rerun()

    with ot3:
        if not orders:
            st.info("No orders yet.")
        else:
            customers = sorted(set(o["customer"] for o in orders))
            selected = st.selectbox("Select customer", customers)
            if selected:
                cust_orders = [o for o in orders if o["customer"] == selected]
                st.write(f"**Total orders:** {len(cust_orders)}")
                st.write(f"**Total spent:** {fmt(sum(o['cost'] for o in cust_orders))}")
                for o in cust_orders:
                    stat = o.get("status", "Pending")
                    st.write(f"  {o['delivery_date']} — {o['item']} × {o['qty']} — {fmt(o['cost'])} ({stat})")

# ─────────────────────────── PANTRY ───────────────────────────────

def pantry_tab():
    st.header("📦 Pantry")

    pt1, pt2, pt3, pt4 = st.tabs(["📋 View", "➕ Add", "✏️ Edit / Use", "❌ Delete"])

    with pt1:
        if not pantry:
            st.info("Pantry is empty.")
        else:
            low_items = []
            for name, info in sorted(pantry.items()):
                qty, unit, min_qty = info["qty"], info.get("unit", "pcs"), info.get("min", 0)
                is_low = qty <= min_qty
                if is_low:
                    low_items.append(name)
                c1, c2, c3, c4 = st.columns([3, 2, 2, 2])
                c1.markdown(f"**{name}**" + (" ⚠️" if is_low else ""))
                c2.markdown(f":{'#ff4b4b' if is_low else '#0ecb81'}[{qty}]")
                c3.write(unit)
                c4.write(f"{min_qty:.0f}")
            if low_items:
                st.error(f"⚠️ Low stock — need to purchase: {', '.join(low_items)}")

    with pt2:
        with st.form("add_form"):
            name = st.text_input("Item name").strip().lower()
            qty = st.number_input("Quantity", min_value=0.0, step=0.1)
            unit = st.text_input("Unit (g/kg/L/pcs)", "pcs")
            min_qty = st.number_input("Minimum stock alert", min_value=0.0, step=0.1)
            if st.form_submit_button("Add", use_container_width=True) and name:
                pantry[name] = {"qty": qty, "unit": unit, "min": min_qty}
                save_json(PANTRY_FILE, pantry)
                st.success(f"Added {name}")
                st.rerun()

    with pt3:
        if not pantry:
            st.info("No items yet.")
        else:
            name = st.selectbox("Select item", sorted(pantry.keys()))
            info = pantry[name]
            st.caption(f"Current: {info['qty']} {info['unit']} | Min: {info['min']}")
            with st.form("edit_form"):
                c1, c2 = st.columns(2)
                new_qty = c1.number_input("New quantity", value=info["qty"], step=0.1)
                new_unit = c2.text_input("Unit", value=info["unit"])
                new_min = st.number_input("Min stock", value=info["min"], step=0.1)
                if st.form_submit_button("Update", use_container_width=True):
                    pantry[name] = {"qty": new_qty, "unit": new_unit, "min": new_min}
                    save_json(PANTRY_FILE, pantry)
                    st.success(f"Updated {name}")
                    st.rerun()

            st.divider()
            st.subheader("📉 Use (Deduct)")
            use_qty = st.number_input("Quantity to deduct", min_value=0.0, step=0.1, key="use")
            if st.button("Deduct", use_container_width=True):
                pantry[name]["qty"] = max(0, pantry[name]["qty"] - use_qty)
                save_json(PANTRY_FILE, pantry)
                if pantry[name]["qty"] <= pantry[name]["min"]:
                    st.warning(f"⚠️ Low stock — purchase {name}")
                st.rerun()

    with pt4:
        if not pantry:
            st.info("No items to delete.")
        else:
            name = st.selectbox("Select item", sorted(pantry.keys()), key="del")
            if st.button(f"Delete {name}", type="primary", use_container_width=True):
                del pantry[name]
                save_json(PANTRY_FILE, pantry)
                st.success(f"Deleted {name}")
                st.rerun()

# ─────────────────────── COST CALCULATOR ─────────────────────────

def cost_tab():
    st.header("💰 Cost Calculator")

    ct1, ct2 = st.tabs(["🧮 New Calculation", "📂 Saved Recipes"])

    with ct2:
        if not recipes:
            st.info("No saved recipes.")
        else:
            for rname, r in recipes.items():
                ing_total = sum(c for _, c in r["ingredients"])
                labour = r["labour_per_hour"] * r["hours"]
                custom = r.get("customization", 0)
                cost = ing_total + labour + custom
                price = cost / (1 - r["profit_margin"] / 100)
                with st.expander(f"**{rname}** — {fmt(price)} ea"):
                    for ing_name, ing_cost in r["ingredients"]:
                        st.write(f"  {ing_name}: {fmt(ing_cost)}")
                    st.write(f"  Labour: {r['hours']}h × {C}{r['labour_per_hour']}/h = {fmt(labour)}")
                    if custom:
                        st.write(f"  Customization: {fmt(custom)}")
                    st.write(f"  **Cost per cake:** {fmt(cost)}")
                    st.write(f"  **Margin:** {r['profit_margin']}%")
                    st.write(f"  **Selling price:** {fmt(price)}")
                    if st.button(f"Load \"{rname}\"", key=f"load_{rname}"):
                        st.session_state.ingredients = list(r["ingredients"])
                        st.session_state.labour_rate = r["labour_per_hour"]
                        st.session_state.hours = r["hours"]
                        st.session_state.qty = r["quantity"]
                        st.session_state.margin = r["profit_margin"]
                        st.session_state.customization = r.get("customization", 0)
                        st.session_state.recipe_name = rname
                        st.rerun()

    with ct1:
        with st.form("ing_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            ing_name = c1.text_input("Ingredient name").strip()
            ing_cost = c2.number_input("Cost (₹)", min_value=0.0, step=1.0)
            if st.form_submit_button("➕ Add Ingredient") and ing_name:
                st.session_state.ingredients.append((ing_name, ing_cost))
                st.rerun()

        if st.session_state.ingredients:
            st.write("**Ingredients:**")
            total_raw = 0
            for i, (n, c) in enumerate(st.session_state.ingredients):
                total_raw += c
                col1, col2, col3 = st.columns([3, 2, 1])
                col1.write(n)
                col2.write(f"{C}{c:.0f}")
                if col3.button("✕", key=f"del_ing_{i}"):
                    st.session_state.ingredients.pop(i)
                    st.rerun()
            st.write(f"**Raw material total:** {fmt(total_raw)}")
        else:
            total_raw = 0

        c1, c2 = st.columns(2)
        labour_rate = c1.number_input("Labour cost per hour (₹)", value=st.session_state.labour_rate, step=10)
        hours = c2.number_input("Hours per cake", value=st.session_state.hours, step=0.5)
        custom_cost = st.number_input("Customization cost (₹)", value=st.session_state.customization, step=10, format="%d")
        quantity = st.number_input("Number of cakes", value=st.session_state.qty, step=1, min_value=1)
        margin = st.number_input("Profit margin (%)", value=st.session_state.margin, step=1.0)

        st.session_state.labour_rate = labour_rate
        st.session_state.hours = hours
        st.session_state.qty = quantity
        st.session_state.margin = margin
        st.session_state.customization = custom_cost

        if st.session_state.ingredients:
            labour_cost = labour_rate * hours
            cost_per_cake = total_raw + labour_cost + custom_cost
            total_cost = cost_per_cake * quantity
            profit_per_cake = cost_per_cake * margin / 100
            price_per_cake = cost_per_cake + profit_per_cake
            total_price = price_per_cake * quantity
            total_profit = profit_per_cake * quantity

            st.divider()
            st.subheader("📊 Results")
            st.metric("Cost per cake", fmt(cost_per_cake), f"+{margin:.0f}% → {fmt(price_per_cake)}")
            c1, c2 = st.columns(2)
            c1.metric("Total cost", fmt(total_cost))
            c2.metric("Total selling price", fmt(total_price))
            c1.metric("Profit per cake", fmt(profit_per_cake))
            c2.metric("Total profit", fmt(total_profit))
            if custom_cost:
                st.caption(f"Includes {fmt(custom_cost)} customization cost")

            st.divider()
            with st.form("save_recipe"):
                rname = st.text_input("Save as", value=st.session_state.recipe_name)
                if st.form_submit_button("💾 Save Recipe", use_container_width=True) and rname:
                    recipes[rname] = {
                        "ingredients": st.session_state.ingredients,
                        "labour_per_hour": labour_rate,
                        "hours": hours,
                        "quantity": quantity,
                        "profit_margin": margin,
                        "customization": custom_cost,
                    }
                    save_json(RECIPES_FILE, recipes)
                    st.session_state.recipe_name = rname
                    st.success(f"Saved as \"{rname}\"")

# ────────────────────────── EXPENSES ─────────────────────────────

def expenses_tab():
    st.header("💰 Expenses Tracker")

    et1, et2 = st.tabs(["➕ Add Expense", "📋 All Expenses"])

    with et1:
        with st.form("expense_form"):
            col1, col2 = st.columns(2)
            exp_date = col1.date_input("Date", value=date.today())
            category = col2.selectbox("Category", ["Rent", "Electricity", "Packaging", "Delivery", "Equipment", "Cleaning", "Other"])
            amount = st.number_input("Amount (₹)", min_value=0.0, step=10.0)
            note = st.text_area("Note (optional)")
            if st.form_submit_button("✅ Add Expense", use_container_width=True) and amount > 0:
                expenses.append({
                    "date": str(exp_date),
                    "category": category,
                    "amount": amount,
                    "note": note,
                })
                save_json(EXPENSES_FILE, expenses)
                st.success(f"Expense added: {category} {fmt(amount)}")
                st.rerun()

    with et2:
        if not expenses:
            st.info("No expenses recorded.")
        else:
            cat_filter = st.multiselect("Filter by category", sorted(set(e["category"] for e in expenses)), default=[])
            filtered = [e for e in expenses if not cat_filter or e["category"] in cat_filter]
            total = sum(e["amount"] for e in filtered)
            st.write(f"**Showing {len(filtered)} expenses — Total: {fmt(total)}**")
            for i, e in enumerate(filtered):
                with st.expander(f"{e['date']} — **{e['category']}** — {fmt(e['amount'])}"):
                    st.write(f"**Note:** {e.get('note', '—')}")
                    if st.button("🗑 Delete", key=f"del_exp_{i}"):
                        expenses.remove(e)
                        save_json(EXPENSES_FILE, expenses)
                        st.rerun()

# ──────────────────────── PROFIT & LOSS ──────────────────────────

def pnl_tab():
    st.header("📈 Profit & Loss")

    total_revenue = sum(o["cost"] for o in orders if o.get("status") == "Delivered")
    total_advance = sum(o["advance"] for o in orders if o.get("status") == "Delivered")
    balance_due = total_revenue - total_advance
    total_expenses = sum(e["amount"] for e in expenses)
    net_profit = total_revenue - total_expenses

    m1, m2, m3 = st.columns(3)
    m1.metric("Revenue (Delivered Orders)", fmt(total_revenue))
    m2.metric("Total Expenses", fmt(total_expenses))
    m3.metric("Net Profit", fmt(net_profit), f"{'Profit' if net_profit >= 0 else 'Loss'}")

    if total_revenue > 0:
        st.progress(min(total_expenses / total_revenue, 1.0))
        st.caption(f"Expense ratio: {total_expenses/total_revenue*100:.0f}% of revenue")

    if expenses:
        st.subheader("📊 Expenses by Category")
        cats = {}
        for e in expenses:
            cats[e["category"]] = cats.get(e["category"], 0) + e["amount"]
        for cat, amt in sorted(cats.items(), key=lambda x: -x[1]):
            st.write(f"  **{cat}:** {fmt(amt)}")

# ──────────────────────────── EXPORT ─────────────────────────────

def export_tab():
    st.header("📁 Export Data")

    et1, et2, et3 = st.tabs(["📋 Orders", "📦 Pantry", "💰 Expenses"])

    with et1:
        if orders:
            cols = ["Customer", "Delivery Date", "Status", "Item", "Qty", "Cost", "Advance", "Balance", "Notes"]
            rows = [[o["customer"], o["delivery_date"], o.get("status", "Pending"), o["item"], o["qty"], o["cost"], o["advance"], o["cost"] - o["advance"], o.get("notes", "")] for o in orders]
            download_csv("orders.csv", cols, rows)
        else:
            st.info("No orders to export.")

    with et2:
        if pantry:
            cols = ["Item", "Quantity", "Unit", "Min Stock"]
            rows = [[n, i["qty"], i.get("unit", "pcs"), i.get("min", 0)] for n, i in pantry.items()]
            download_csv("pantry.csv", cols, rows)
        else:
            st.info("No pantry items to export.")

    with et3:
        if expenses:
            cols = ["Date", "Category", "Amount", "Note"]
            rows = [[e["date"], e["category"], e["amount"], e.get("note", "")] for e in expenses]
            download_csv("expenses.csv", cols, rows)
        else:
            st.info("No expenses to export.")


# ──────────────────────────── NAV ────────────────────────────────

tabs = st.tabs(["📊 Dashboard", "📋 Orders", "📦 Pantry", "💰 Cost Calculator", "💰 Expenses", "📈 Profit & Loss", "📁 Export"])

with tabs[0]: dashboard_tab()
with tabs[1]: orders_tab()
with tabs[2]: pantry_tab()
with tabs[3]: cost_tab()
with tabs[4]: expenses_tab()
with tabs[5]: pnl_tab()
with tabs[6]: export_tab()
