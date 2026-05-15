import json
import os

C = "₹"
SAVED = "recipes.json"


def load_recipes():
    if os.path.exists(SAVED):
        with open(SAVED) as f:
            return json.load(f)
    return {}


def save_recipes(recipes):
    with open(SAVED, "w") as f:
        json.dump(recipes, f, indent=2)


def main():
    recipes = load_recipes()

    print("=" * 50)
    print("  Cake Cost Calculator")
    print("=" * 50)

    if recipes:
        print("\n  Saved recipes:")
        for name in recipes:
            print(f"    - {name}")
        use_saved = input("\n  Load a saved recipe? (name / blank for new): ").strip()
        if use_saved in recipes:
            r = recipes[use_saved]
            ingredients = r["ingredients"]
            labour_per_hour = r["labour_per_hour"]
            hours = r["hours"]
            quantity = r["quantity"]
            profit_margin = r["profit_margin"]
            print(f"\n  Loaded \"{use_saved}\"")
            total_raw_material = sum(cost for _, cost in ingredients)
            labour_cost = labour_per_hour * hours
        else:
            ingredients = []
            total_raw_material = 0
            labour_cost = 0
            quantity = 1
            profit_margin = 40
            labour_per_hour = 0
            hours = 0
    else:
        ingredients = []
        total_raw_material = 0
        labour_cost = 0
        quantity = 1
        profit_margin = 40
        labour_per_hour = 0
        hours = 0
        use_saved = ""

    if not use_saved or use_saved not in recipes:
        ingredients = []
        print("\n--- Enter ingredients (leave name blank to stop) ---")
        while True:
            name = input(f"  Ingredient name (or blank to finish): ").strip()
            if not name:
                break
            cost = float(input(f"  {name} cost: {C}") or "0")
            ingredients.append((name, cost))

        if not ingredients:
            print("  No ingredients entered. Using 0.")
            total_raw_material = 0
        else:
            total_raw_material = sum(cost for _, cost in ingredients)
            print(f"\n  --- Ingredient Total: {C}{total_raw_material:.2f} ---")

        labour_per_hour = float(input(f"\nLabour cost per hour: {C}") or "0")
        hours = float(input("Hours worked per cake: ") or "1")
        labour_cost = labour_per_hour * hours

        quantity = int(input("Number of cakes to make: ") or "1")
        profit_margin = float(input("Desired profit margin (%): ") or "40")

    cost_per_cake = total_raw_material + labour_cost
    total_cost = cost_per_cake * quantity
    profit_per_cake = cost_per_cake * (profit_margin / 100)
    selling_price_per_cake = cost_per_cake + profit_per_cake
    total_selling_price = selling_price_per_cake * quantity
    total_profit = profit_per_cake * quantity

    print(f"\n{'=' * 50}")
    print(f"  Results")
    print(f"{'=' * 50}")
    if ingredients:
        print(f"\n  --- Ingredients ---")
        for name, cost in ingredients:
            print(f"  {name:20s}  {C}{cost:.2f}")
        print(f"  {'─' * 30}")
    print(f"  Raw material total:            {C}{total_raw_material:.2f}")
    print(f"  Labour: {hours:.1f}h × {C}{labour_per_hour:.0f}/h   {C}{labour_cost:.2f}")
    print(f"  {'─' * 40}")
    print(f"  Cost per cake:                 {C}{cost_per_cake:.2f}")
    print(f"  Quantity:                      {quantity}")
    print(f"  Total cost ({quantity} cakes):           {C}{total_cost:.2f}")
    print(f"  Profit margin:                 {profit_margin:.0f}%")
    print(f"  Profit per cake:               {C}{profit_per_cake:.2f}")
    print(f"  {'─' * 40}")
    print(f"  Selling price per cake:        {C}{selling_price_per_cake:.2f}")
    print(f"  Total selling price ({quantity} cakes):  {C}{total_selling_price:.2f}")
    print(f"  Total profit:                  {C}{total_profit:.2f}")
    print(f"{'=' * 50}")

    save = input(f"\n  Save this recipe? (name / blank to skip): ").strip()
    if save:
        recipes[save] = {
            "ingredients": ingredients,
            "labour_per_hour": labour_per_hour,
            "hours": hours,
            "quantity": quantity,
            "profit_margin": profit_margin,
        }
        save_recipes(recipes)
        print(f"  Saved as \"{save}\"")


if __name__ == "__main__":
    main()
