import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="Campus Cravings",
    page_icon="🍔",
    layout="wide"
)

# ---------------- SESSION DATA ----------------

if "menu" not in st.session_state:
    st.session_state.menu = pd.DataFrame([
        ["Burger", "Fast Food", 80, True],
        ["Pizza", "Fast Food", 120, True],
        ["Sandwich", "Snacks", 60, True],
        ["French Fries", "Snacks", 70, True],
        ["Veg Meals", "Lunch", 100, True],
        ["Fried Rice", "Lunch", 90, True],
        ["Idly", "Breakfast", 30, True],
        ["Dosa", "Breakfast", 40, True],
        ["Tea", "Beverages", 15, True],
        ["Coffee", "Beverages", 25, True],
        ["Cold Coffee", "Beverages", 60, True],
        ["Milkshake", "Beverages", 70, True],
        ["Ice Cream", "Desserts", 40, True]
    ], columns=["Food", "Category", "Price", "Available"])

if "cart" not in st.session_state:
    st.session_state.cart = {}

if "orders" not in st.session_state:
    st.session_state.orders = []

if "order_number" not in st.session_state:
    st.session_state.order_number = 1001


# ---------------- TITLE ----------------

st.title("🍔 CAMPUS CRAVINGS")
st.subheader("Smart Canteen Management System")

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Page",
    [
        "Home",
        "Food Menu",
        "My Cart",
        "Place Order",
        "Track Orders",
        "Admin Dashboard"
    ]
)


# ---------------- HOME ----------------

if page == "Home":

    st.title("Welcome to Campus Cravings!")

    st.write(
        "Order your favourite food and beverages "
        "from your college canteen."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Food Items", len(st.session_state.menu))

    col2.metric(
        "Available Items",
        int(st.session_state.menu["Available"].sum())
    )

    col3.metric(
        "Total Orders",
        len(st.session_state.orders)
    )

    st.divider()

    st.subheader("Our Services")

    c1, c2, c3 = st.columns(3)

    c1.info("🍕 Food Menu\n\nBrowse different food items.")
    c2.info("🛒 Online Ordering\n\nAdd food to your cart.")
    c3.info("🚚 Order Tracking\n\nTrack your order status.")


# ---------------- FOOD MENU ----------------

elif page == "Food Menu":

    st.header("🍕 Food Menu")

    search = st.text_input("🔍 Search Food Items")

    categories = ["All"] + sorted(
        st.session_state.menu["Category"].unique().tolist()
    )

    category = st.selectbox(
        "Select Category",
        categories
    )

    df = st.session_state.menu.copy()

    if category != "All":
        df = df[df["Category"] == category]

    if search:
        df = df[
            df["Food"].str.contains(
                search, case=False, na=False
            )
        ]

    for index, item in df.iterrows():

        col1, col2, col3, col4 = st.columns(4)

        col1.write(f"**{item['Food']}**")
        col2.write(item["Category"])
        col3.write(f"₹{item['Price']}")

        if item["Available"]:

            if col4.button("Add to Cart", key=f"add_{index}"):

                food = item["Food"]

                st.session_state.cart[food] = (
                    st.session_state.cart.get(food, 0) + 1
                )

                st.success(f"{food} added to cart!")

        else:
            col4.error("Unavailable")


# ---------------- MY CART ----------------

elif page == "My Cart":

    st.header("🛒 My Shopping Cart")

    total = 0

    if not st.session_state.cart:

        st.info("Your cart is empty.")

    else:

        for food in list(st.session_state.cart.keys()):

            menu_item = st.session_state.menu[
                st.session_state.menu["Food"] == food
            ]

            if menu_item.empty:
                continue

            price = int(menu_item.iloc[0]["Price"])

            col1, col2, col3, col4 = st.columns(4)

            col1.write(food)

            quantity = col2.number_input(
                "Quantity",
                min_value=1,
                max_value=20,
                value=st.session_state.cart[food],
                key=f"qty_{food}"
            )

            st.session_state.cart[food] = quantity

            amount = price * quantity

            col3.write(f"₹{amount}")

            if col4.button("Remove", key=f"remove_{food}"):
                del st.session_state.cart[food]
                st.rerun()

            total += amount

        st.divider()

        st.subheader(f"Total Bill: ₹{total}")

        if st.button("Clear Cart"):
            st.session_state.cart = {}
            st.rerun()


# ---------------- PLACE ORDER ----------------

elif page == "Place Order":

    st.header("📦 Place Your Order")

    if not st.session_state.cart:

        st.warning("Please add items to your cart first.")

    else:

        student = st.text_input("Student Name")
        department = st.text_input("Department / Class")

        total = 0
        order_items = []

        st.subheader("Order Summary")

        for food, quantity in st.session_state.cart.items():

            row = st.session_state.menu[
                st.session_state.menu["Food"] == food
            ]

            if row.empty or not bool(row.iloc[0]["Available"]):
                st.error(f"{food} is unavailable. Remove it from cart.")
                continue

            price = int(row.iloc[0]["Price"])
            amount = price * quantity

            total += amount

            order_items.append({
                "Food": food,
                "Quantity": quantity,
                "Price": price,
                "Amount": amount
            })

            st.write(
                f"{food} × {quantity} = ₹{amount}"
            )

        st.divider()

        st.subheader(f"Total Amount: ₹{total}")

        if st.button("Confirm Order"):

            if not student.strip() or not department.strip():

                st.warning("Enter student name and department.")

            elif not order_items:

                st.warning("No available items in your order.")

            else:

                order = {
                    "Order ID": st.session_state.order_number,
                    "Student": student,
                    "Department": department,
                    "Items": order_items,
                    "Total": total,
                    "Status": "Order Placed",
                    "Date": datetime.now().strftime(
                        "%d-%m-%Y %H:%M"
                    )
                }

                st.session_state.orders.append(order)

                st.session_state.order_number += 1

                st.session_state.cart = {}

                st.success(
                    f"Order placed successfully! "
                    f"Order ID: {order['Order ID']}"
                )

                st.write("### Generated Bill")

                bill = pd.DataFrame(order_items)

                st.dataframe(bill, use_container_width=True)

                st.write(f"**Student:** {student}")
                st.write(f"**Department:** {department}")
                st.write(f"**Total Bill: ₹{total}**")


# ---------------- TRACK ORDERS ----------------

elif page == "Track Orders":

    st.header("🚚 Order Tracking")

    if not st.session_state.orders:

        st.info("No orders available.")

    else:

        order_id = st.number_input(
            "Enter Order ID",
            min_value=1001,
            step=1
        )

        if st.button("Track Order"):

            found = [
                order for order in st.session_state.orders
                if order["Order ID"] == order_id
            ]

            if found:

                order = found[0]

                st.success("Order Found!")

                st.write(f"**Order ID:** {order['Order ID']}")
                st.write(f"**Student:** {order['Student']}")
                st.write(f"**Total:** ₹{order['Total']}")

                st.subheader("Current Order Status")

                st.info(order["Status"])

                steps = [
                    "Order Placed",
                    "Preparing",
                    "Ready for Pickup",
                    "Completed"
                ]

                st.progress(
                    (steps.index(order["Status"]) + 1) / len(steps)
                )

            else:
                st.error("Invalid Order ID")


# ---------------- ADMIN DASHBOARD ----------------

elif page == "Admin Dashboard":

    st.header("📊 Admin Dashboard")

    orders = st.session_state.orders

    total_orders = len(orders)

    total_sales = sum(
        order["Total"] for order in orders
    )

    pending_orders = sum(
        order["Status"] != "Completed"
        for order in orders
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Orders", total_orders)

    col2.metric("Total Sales", f"₹{total_sales}")

    col3.metric("Pending Orders", pending_orders)

    st.divider()

    # Popular Food Items

    st.subheader("🔥 Popular Food Items")

    popularity = {}

    for order in orders:

        for item in order["Items"]:

            food = item["Food"]

            popularity[food] = (
                popularity.get(food, 0) + item["Quantity"]
            )

    if popularity:

        popular_df = pd.DataFrame(
            list(popularity.items()),
            columns=["Food", "Quantity Sold"]
        ).sort_values(
            "Quantity Sold", ascending=False
        )

        st.bar_chart(
            popular_df.set_index("Food")
        )

        st.dataframe(
            popular_df,
            use_container_width=True
        )

    else:
        st.info("No sales data available yet.")

    st.divider()

    # Order History

    st.subheader("📋 Order History")

    if orders:

        history = []

        for order in orders:

            history.append({
                "Order ID": order["Order ID"],
                "Student": order["Student"],
                "Department": order["Department"],
                "Total": order["Total"],
                "Status": order["Status"],
                "Date": order["Date"]
            })

        history_df = pd.DataFrame(history)

        st.dataframe(
            history_df,
            use_container_width=True
        )

    else:
        st.info("No order history available.")

    st.divider()

    # Update Order Status

    st.subheader("Update Order Status")

    if orders:

        selected_id = st.selectbox(
            "Select Order ID",
            [o["Order ID"] for o in orders]
        )

        selected_order = next(
            o for o in orders
            if o["Order ID"] == selected_id
        )

        new_status = st.selectbox(
            "Change Status",
            [
                "Order Placed",
                "Preparing",
                "Ready for Pickup",
                "Completed"
            ],
            index=[
                "Order Placed",
                "Preparing",
                "Ready for Pickup",
                "Completed"
            ].index(selected_order["Status"])
        )

        if st.button("Update Status"):

            selected_order["Status"] = new_status

            st.success("Order status updated!")
            st.rerun()

    st.divider()

    # Manage Food Availability

    st.subheader("Manage Food Availability")

    for index, item in st.session_state.menu.iterrows():

        available = st.checkbox(
            f"{item['Food']} - ₹{item['Price']}",
            value=bool(item["Available"]),
            key=f"availability_{index}"
        )

        st.session_state.menu.at[
            index, "Available"
        ] = available

    st.subheader("Current Food Menu")

    st.dataframe(
        st.session_state.menu,
        use_container_width=True
    )

    # Download order history

    if orders:

        csv = pd.DataFrame(history).to_csv(index=False)

        st.download_button(
            "Download Order History",
            data=csv,
            file_name="campus_order_history.csv",
            mime="text/csv"
        )

st.sidebar.divider()
st.sidebar.caption("Campus Cravings © 2026")
