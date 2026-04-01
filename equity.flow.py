# Equity Flow: Financial Planning System

import requests
from datetime import datetime

print("\n======================================")
print("         EQUITY FLOW")
print("======================================")
print("Plan smart. Invest wisely. Grow steadily.")
print("======================================\n")


def get_user_input():
    try:
        name = input("Enter your name: ").strip()
        if not name:
            print("Name cannot be empty!")
            return None

        salary = int(input("Enter your monthly salary: "))
        age = int(input("Enter your age: "))
        goal = int(input("Enter your financial goal amount: "))
        risk = input("Enter risk level (low/medium/high): ").lower().strip()

        if risk not in ["low", "medium", "high"]:
            print("Invalid risk level!")
            return None

        return name, salary, age, goal, risk
    except Exception as e:
        print("Invalid input:", e)
        return None


def main_split(salary):
    return salary*0.5, salary*0.3, salary*0.1, salary*0.1


def investment_split(investment, age, risk):
    age_map = [
        (25, {"high":0.5,"medium":0.45,"low":0.35}),
        (35, {"high":0.5,"medium":0.4,"low":0.3}),
        (50, {"high":0.45,"medium":0.35,"low":0.25}),
        (999, {"high":0.4,"medium":0.3,"low":0.2})
    ]

    for limit, rmap in age_map:
        if age <= limit:
            stocks_percent = rmap[risk]
            break

    stocks = investment * stocks_percent
    remaining = investment - stocks

    return {
        "Stocks": stocks,
        "Gold/Silver/Metals": remaining * 0.35,
        "FD": remaining * 0.45,
        "Mutual Funds": remaining * 0.2
    }


def adjust_for_risk(investment, risk):
    return {"high":1.6,"medium":1.2,"low":0.7}[risk] * investment


def get_gold_price():
    try:
        exch = requests.get("https://open.er-api.com/v6/latest/USD", timeout=5).json()
        usd_to_inr = exch['rates']['INR']

        gold = requests.get("https://api.metals.live/v1/spot/gold", timeout=5).json()
        price_usd = gold[0].get('price', 2150)

        return round((price_usd / 31.1035) * usd_to_inr, 2)

    except Exception:
        return 7250.0  # fallback


def get_fd_rate(age):
    if age < 25:
        return (6, 7)
    elif age < 50:
        return (6.5, 7.5)
    else:
        return (7, 8)


def calculate_all_returns(invest_dict, risk, age):
    monthly_returns = {}
    live_data = {}

    headers = {'User-Agent': 'Mozilla/5.0'}

    total_min = total_max = 0

    for inst, amt in invest_dict.items():

        try:
            if inst == "Stocks":
                symbol = "^CNXSC" if risk=="high" else "^CNXMC" if risk=="medium" else "^NSEI"

                url = f"https://query1.finance.yahoo.com/v7/finance/quote?symbols={symbol}"
                res = requests.get(url, headers=headers, timeout=5).json()
                result = res.get('quoteResponse', {}).get('result', [])

                price = result[0].get('regularMarketPrice') if result else "N/A"
                live_data["Stocks"] = f"{symbol} : {price}"

                mn, mx = (15, 35)

            elif inst == "Gold/Silver/Metals":
                price = get_gold_price()
                live_data["Gold"] = f"Rs. {price} / gram"
                mn, mx = (30, 80)

            elif inst == "FD":
                mn, mx = get_fd_rate(age)
                live_data["FD"] = f"{mn}% - {mx}%"

            elif inst == "Mutual Funds":
                url = "https://query1.finance.yahoo.com/v7/finance/quote?symbols=^NSEI"
                res = requests.get(url, headers=headers, timeout=5).json()
                result = res.get('quoteResponse', {}).get('result', [])

                price = result[0].get('regularMarketPrice') if result else "N/A"
                live_data["Mutual Funds"] = f"NIFTY 50 : {price}"

                mn, mx = (15, 30)

        except Exception:
            live_data[inst] = "Fallback Used"
            mn, mx = (10, 20)

        mn_val = round(amt*(mn/100)/12, 2)
        mx_val = round(amt*(mx/100)/12, 2)

        monthly_returns[inst] = (mn_val, mx_val)

        total_min += mn_val
        total_max += mx_val

    return monthly_returns, total_min, total_max, live_data


# ✅ CORRECTED LOGIC
def calculate_goal_time_range(goal, investment, min_return, max_return):

    def simulate(monthly_return):
        total = 0
        months = 0
        while total < goal:
            total += investment
            total += monthly_return
            months += 1
        return months // 12, months % 12

    return simulate(min_return), simulate(max_return)


def build_report(name, salary, age, risk, goal,
                 invest, needs, fun, emergency,
                 invest_dict, monthly_returns,
                 total_min, total_max,
                 yw, mw, yb, mb, live_data):

    lines = []
    lines.append("\n===== EQUITY FLOW REPORT =====\n")

    lines.append(f"Name: {name}")
    lines.append(f"Salary: Rs. {salary:,}")
    lines.append(f"Goal: Rs. {goal:,}")
    lines.append(f"Risk: {risk}\n")

    lines.append("Investment Split:")
    for k, v in invest_dict.items():
        lines.append(f"{k}: Rs. {round(v,2)}")

    lines.append("\nMonthly Returns:")
    for k, v in monthly_returns.items():
        lines.append(f"{k}: {v[0]} to {v[1]}")

    lines.append(f"\nTotal Returns: {total_min} to {total_max}")

    lines.append("\nLive Data:")
    for k, v in live_data.items():
        lines.append(f"{k}: {v}")

    lines.append(f"\nGoal Time: {yw}y {mw}m to {yb}y {mb}m")

    return "\n".join(lines)


def save_file(text, filename):
    with open(filename, "w") as f:
        f.write(text)
    print("Saved!")


# MENU
while True:
    print("\n1. Create Plan\n2. Exit")
    ch = input("Choice: ")

    if ch == "1":
        data = get_user_input()
        if data:
            name, salary, age, goal, risk = data

            invest, needs, fun, emergency = main_split(salary)
            invest_dict = investment_split(invest, age, risk)
            adj = adjust_for_risk(invest, risk)

            mr, rmin, rmax, live_data = calculate_all_returns(invest_dict, risk, age)

            (yw, mw), (yb, mb) = calculate_goal_time_range(goal, adj, rmin, rmax)

            rep = build_report(name, salary, age, risk, goal,
                               invest, needs, fun, emergency,
                               invest_dict, mr, rmin, rmax,
                               yw, mw, yb, mb, live_data)

            print(rep)

    elif ch == "2":
        break