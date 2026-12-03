"""
Shoolini University - Python Application Programming
Final Practical: P5-Q30
Creature Stats Comparator (PokeAPI) with Operator Overloading

Run:
    python GF202573092_P5-Q30.py

Required packages:
    pip install requests pandas matplotlib seaborn
"""

import requests
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter


# ---------------------------------------------------------
# 1. FALLBACK DATA (provided in the practical question)
# ---------------------------------------------------------

FALLBACK_DATA = {
    "pikachu": {
        "stats": {
            "hp": 35, "attack": 55, "defense": 40,
            "sp_atk": 50, "sp_def": 50, "speed": 90
        },
        "types": ["electric"]
    },
    "charizard": {
        "stats": {
            "hp": 78, "attack": 84, "defense": 78,
            "sp_atk": 109, "sp_def": 85, "speed": 100
        },
        "types": ["fire", "flying"]
    },
    "bulbasaur": {
        "stats": {
            "hp": 45, "attack": 49, "defense": 49,
            "sp_atk": 65, "sp_def": 65, "speed": 45
        },
        "types": ["grass", "poison"]
    },
    "gengar": {
        "stats": {
            "hp": 60, "attack": 65, "defense": 60,
            "sp_atk": 130, "sp_def": 75, "speed": 110
        },
        "types": ["ghost", "poison"]
    },
    "snorlax": {
        "stats": {
            "hp": 160, "attack": 110, "defense": 65,
            "sp_atk": 65, "sp_def": 110, "speed": 30
        },
        "types": ["normal"]
    },
    "lucario": {
        "stats": {
            "hp": 70, "attack": 110, "defense": 70,
            "sp_atk": 115, "sp_def": 70, "speed": 90
        },
        "types": ["fighting", "steel"]
    }
}


# ---------------------------------------------------------
# 2. CREATURE CLASS AND OPERATOR OVERLOADING
# ---------------------------------------------------------

class Creature:
    def __init__(self, name, types, stats):
        self.name = name.title()
        self.types = types
        self.stats = stats

    @property
    def total_stats(self):
        """Return the sum of all six battle statistics."""
        return sum(self.stats.values())

    def __gt__(self, other):
        """Compare two creatures using their total statistics."""
        return self.total_stats > other.total_stats

    def __str__(self):
        """Return a readable description of the creature."""
        type_text = ", ".join(self.types)
        return (
            f"{self.name} | Types: {type_text} | "
            f"Total Stats: {self.total_stats} | "
            f"Speed: {self.stats['speed']}"
        )


# ---------------------------------------------------------
# 3. FETCH DATA FROM POKEAPI
# ---------------------------------------------------------

def fetch_creature(name):
    url = f"https://pokeapi.co/api/v2/pokemon/{name.lower()}"
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    data = response.json()

    stats = {}
    for item in data["stats"]:
        stat_name = item["stat"]["name"]
        stats[stat_name] = item["base_stat"]

    # Keep the six statistics required by the question.
    selected_stats = {
        "hp": stats["hp"],
        "attack": stats["attack"],
        "defense": stats["defense"],
        "sp_atk": stats["special-attack"],
        "sp_def": stats["special-defense"],
        "speed": stats["speed"]
    }

    types = [item["type"]["name"] for item in data["types"]]
    return Creature(data["name"], types, selected_stats)


def load_creatures():
    names = [
        "pikachu", "charizard", "bulbasaur",
        "gengar", "snorlax", "lucario"
    ]

    creatures = []

    try:
        print("\nConnecting to PokeAPI...")
        for name in names:
            creature = fetch_creature(name)
            creatures.append(creature)
            print(f"Fetched: {creature.name}")

        print("All six creatures fetched successfully.")

    except requests.exceptions.RequestException as error:
        print("\nPokeAPI could not be reached.")
        print("Reason:", error)
        print("Using the fallback data supplied in the question.\n")

        creatures = []
        for name, details in FALLBACK_DATA.items():
            creatures.append(
                Creature(name, details["types"], details["stats"])
            )

    return creatures


# ---------------------------------------------------------
# 4. TEST THE DELIBERATELY WRONG NAME
# ---------------------------------------------------------

def test_wrong_name():
    print("\nTesting incorrect Pokémon name: pikachoo")
    try:
        fetch_creature("pikachoo")
        print("Unexpectedly, the name was found.")
    except requests.exceptions.RequestException:
        print("Error handled: 'pikachoo' was not found in PokeAPI.")
    except (KeyError, ValueError) as error:
        print("Invalid API response handled:", error)


# ---------------------------------------------------------
# 5. DISPLAY, SORT AND FIND MAXIMUM
# ---------------------------------------------------------

def compare_creatures(creatures):
    print("\n========== CREATURE DETAILS ==========")
    for creature in creatures:
        print(creature)

    print("\n========== SORTED BY TOTAL STATS (HIGH TO LOW) ==========")
    sorted_creatures = sorted(creatures, reverse=True)
    for creature in sorted_creatures:
        print(f"{creature.name}: {creature.total_stats}")

    strongest = max(creatures)
    fastest = max(creatures, key=lambda creature: creature.stats["speed"])

    print("\nHighest total stats:", strongest.name,
          "-", strongest.total_stats)
    print("Highest speed:", fastest.name,
          "-", fastest.stats["speed"])

    return strongest, fastest


# ---------------------------------------------------------
# 6. TYPE FREQUENCY
# ---------------------------------------------------------

def show_type_frequency(creatures):
    all_types = []
    for creature in creatures:
        all_types.extend(creature.types)

    type_counts = Counter(all_types)

    print("\n========== TYPE FREQUENCY ==========")
    for type_name, count in type_counts.items():
        print(f"{type_name}: {count}")

    most_common_type, count = type_counts.most_common(1)[0]
    print("Most common type:", most_common_type, "-", count, "times")


# ---------------------------------------------------------
# 7. PANDAS DATAFRAME AND SEABORN GROUPED BARPLOT
# ---------------------------------------------------------

def create_dataframe_and_plot(creatures):
    rows = []

    for creature in creatures:
        for stat_name, stat_value in creature.stats.items():
            rows.append({
                "Creature": creature.name,
                "Stat": stat_name.replace("_", " ").title(),
                "Value": stat_value
            })

    df = pd.DataFrame(rows)

    print("\n========== PANDAS DATAFRAME ==========")
    print(df.to_string(index=False))

    plt.figure(figsize=(12, 6))
    sns.barplot(
        data=df,
        x="Stat",
        y="Value",
        hue="Creature"
    )
    plt.title("Creature Stats Comparison")
    plt.xlabel("Statistics")
    plt.ylabel("Base Stat Value")
    plt.xticks(rotation=15)
    plt.legend(title="Creature", bbox_to_anchor=(1.02, 1),
               loc="upper left")
    plt.tight_layout()

    # Save the graph so it can be added to the assignment PDF.
    plt.savefig("creature_stats_comparison.png", dpi=300)
    print("\nGraph saved as creature_stats_comparison.png")
    plt.show()


# ---------------------------------------------------------
# 8. MAIN PROGRAM
# ---------------------------------------------------------

def main():
    print("==========================================")
    print("       CREATURE STATS COMPARATOR")
    print("==========================================")

    creatures = load_creatures()
    test_wrong_name()

    strongest, fastest = compare_creatures(creatures)
    show_type_frequency(creatures)
    create_dataframe_and_plot(creatures)

    print("\n========== FINAL SUMMARY ==========")
    print(f"Highest total stats: {strongest.name} ({strongest.total_stats})")
    print(f"Highest speed: {fastest.name} ({fastest.stats['speed']})")
    print("Program completed successfully.")


if __name__ == "__main__":
    main()
