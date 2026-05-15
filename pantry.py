import json
import os

FILE = "pantry.json"


def load():
    if os.path.exists(FILE):
        with open(FILE) as f:
            return json.load(f)
    return {}


def save(data):
    with open(FILE, "w") as f:
        json.dump(data, f, indent=2)


def show(pantry):
    if not pantry:
        print("\n  Pantry is empty.")
        return
    print(f"\n  {'Item':20s} {'Qty':>8s} {'Unit':>6s} {'Min':>6s}")
    print(f"  {'─' * 42}")
    low = []
    for name, info in sorted(pantry.items()):
        qty = info["qty"]
        unit = info.get("unit", "pcs")
        min_qty = info.get("min", 0)
        flag = " ⚠ LOW" if qty <= min_qty else ""
        print(f"  {name:20s} {qty:>8.1f} {unit:>6s} {min_qty:>6.0f}{flag}")
        if qty <= min_qty:
            low.append(name)
    if low:
        print(f"\n  ⚠ Need to purchase: {', '.join(low)}")


def add_item(pantry):
    name = input("  Item name: ").strip().lower()
    if not name:
        return
    qty = float(input("  Quantity: ") or "0")
    unit = input("  Unit (g/kg/L/pcs — default pcs): ").strip() or "pcs"
    min_qty = float(input("  Minimum stock before reorder alert: ") or "0")
    pantry[name] = {"qty": qty, "unit": unit, "min": min_qty}
    print(f"  Added {name}")


def use_item(pantry):
    name = input("  Item name: ").strip().lower()
    if name not in pantry:
        print(f"  '{name}' not in pantry.")
        return
    qty = float(input("  Quantity used: ") or "0")
    pantry[name]["qty"] -= qty
    if pantry[name]["qty"] < 0:
        pantry[name]["qty"] = 0
    print(f"  {name} now: {pantry[name]['qty']} {pantry[name]['unit']}")
    if pantry[name]["qty"] <= pantry[name]["min"]:
        print(f"  ⚠ Low stock! Purchase {name}.")


def edit_item(pantry):
    name = input("  Item name: ").strip().lower()
    if name not in pantry:
        print(f"  '{name}' not in pantry.")
        return
    print(f"  Current: {pantry[name]}")
    qty = input(f"  New quantity (Enter to keep {pantry[name]['qty']}): ").strip()
    if qty:
        pantry[name]["qty"] = float(qty)
    unit = input(f"  New unit (Enter to keep {pantry[name]['unit']}): ").strip()
    if unit:
        pantry[name]["unit"] = unit
    min_qty = input(f"  New min stock (Enter to keep {pantry[name]['min']}): ").strip()
    if min_qty:
        pantry[name]["min"] = float(min_qty)


def delete_item(pantry):
    name = input("  Item name: ").strip().lower()
    if name in pantry:
        del pantry[name]
        print(f"  Removed {name}")
    else:
        print(f"  '{name}' not found.")


def main():
    pantry = load()

    while True:
        print(f"\n{'=' * 45}")
        print(f"  PANTRY MANAGER")
        show(pantry)
        print(f"\n  Options:")
        print(f"    1. Add item")
        print(f"    2. Use item (deduct)")
        print(f"    3. Edit item")
        print(f"    4. Delete item")
        print(f"    5. View full pantry")
        print(f"    6. Exit")
        choice = input(f"\n  Choose (1-6): ").strip()

        if choice == "1":
            add_item(pantry)
            save(pantry)
        elif choice == "2":
            use_item(pantry)
            save(pantry)
        elif choice == "3":
            edit_item(pantry)
            save(pantry)
        elif choice == "4":
            delete_item(pantry)
            save(pantry)
        elif choice == "5":
            show(pantry)
        elif choice == "6":
            print("  Bye!")
            break


if __name__ == "__main__":
    main()
