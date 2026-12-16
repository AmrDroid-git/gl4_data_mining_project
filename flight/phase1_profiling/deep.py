"""Targeted checks: date ranges, enums, redundancy, cross-dataset overlap."""
from pathlib import Path
import pandas as pd

p = Path(__file__).resolve().parent.parent / "phase0_raw"
f1 = pd.read_csv(p / "flight1.csv")
f2 = pd.read_csv(p / "flight2.csv")
f3 = pd.read_csv(p / "flight3.csv")
f4 = pd.read_csv(p / "flight4_raw.csv")

print("DATE RANGES")
print(" flight1 date_of_journey:", f1.date_of_journey.min(), "->", f1.date_of_journey.max())
d2 = pd.to_datetime(f2["Used Date"], format="%d-%m-%Y", errors="coerce")
print(" flight2 Used Date:", d2.min().date(), "->", d2.max().date())
print(" flight3 FlightDate:", f3.FlightDate.min(), "->", f3.FlightDate.max())
print(" flight4 validFrom:", f4.validFrom.min(), "->", f4.validFrom.max(), "| validTo:", f4.validTo.min(), "->", f4.validTo.max())

print("\nFLIGHT2 ENUMS")
print(" weatherDesc:", sorted(f2["weather__hourly__weatherDesc__value"].unique().tolist()))
print(" Category counts:", f2.Category.value_counts().sort_index().to_dict())
print(" mean ArrDelay by Category:", f2.groupby("Category")["Arrival Delay"].mean().round(1).to_dict())
print(" mean ArrDelay by Status:", f2.groupby("Status")["Arrival Delay"].mean().round(1).to_dict())
print(" SDEP sample vs Scheduled Departure:", list(zip(f2["Scheduled Departure"].head(3), f2.SDEP.head(3))))
print(" SARR sample vs Scheduled Arrival:", list(zip(f2["Scheduled Arrival"].head(3), f2.SARR.head(3))))

print("\nFLIGHT3 CHECKS")
print(" mean ArrDelay by Cancelled:", f3.groupby("Cancelled")["ArrDelay"].mean().round(1).to_dict())
print(" Airline <-> code:", f3[["Airline", "AirlineCode"]].drop_duplicates().sort_values("Airline").to_dict("records"))
print(" Origin code <-> city:", f3[["Origin", "OriginCity"]].drop_duplicates().sort_values("Origin").to_dict("records"))

print("\nAIRPORT CODE OVERLAP (IATA codes)")
a2 = set(f2.From) | set(f2.To)
a3 = set(f3.Origin) | set(f3.Dest)
a4 = set(f4.origin.dropna()) | set(f4.destination.dropna())
print(" flight2:", sorted(a2))
print(" flight3:", sorted(a3))
print(" flight4 count:", len(a4))
print(" f2∩f3:", sorted(a2 & a3))
print(" f2∩f4:", sorted(a2 & a4))
print(" f3∩f4:", sorted(a3 & a4))

print("\nAIRLINE NAMES")
for name, col in [("f1", "airline"), ("f2", "Airline"), ("f3", "Airline"), ("f4", "airline")]:
    d = {"f1": f1, "f2": f2, "f3": f3, "f4": f4}[name]
    print(f" {name}:", sorted(d[col].dropna().unique().tolist()))
