
from src.simulator import generate_baseline_data


def main():
    df = generate_baseline_data()

    print("First 10 SCADA records:")
    print(df.head(10).to_string(index=False))

    df.to_csv("baseline_scada_data.csv", index=False)
    print("Saved baseline_scada_data.csv")


if __name__ == "__main__":
    main()
