import glob, os
import pandas as pd

files = glob.glob("data/raw data/**/dailyActivity_merged.csv", recursive=True)
df = pd.concat(pd.read_csv(f) for f in files)
df["ActivityDate"] = pd.to_datetime(df["ActivityDate"], format="%m/%d/%Y")
df = df.drop_duplicates(["Id", "ActivityDate"])
df = df[df["TotalSteps"] > 0]                      # drop days the tracker wasn't worn
df = df.drop(columns=["Id", "TrackerDistance",       # no IDs in features
                      "LoggedActivitiesDistance", "SedentaryActiveDistance"])

cutoff = pd.Timestamp("2016-04-25")
splits = {
    "train": df[df.ActivityDate < cutoff],
    "production": df[df.ActivityDate >= cutoff],
}
# A "training camp" population for Lab 08: more steps, more intense minutes
drifted = splits["production"].copy()
drifted["TotalSteps"] = (drifted["TotalSteps"] * 1.6).round()
drifted["VeryActiveMinutes"] = drifted["VeryActiveMinutes"] * 2
drifted["SedentaryMinutes"] = (drifted["SedentaryMinutes"] * 0.7).round()
splits["drifted"] = drifted

for name, part in splits.items():
    os.makedirs(f"data/prepared/{name}", exist_ok=True)
    part.to_csv(f"data/prepared/{name}/{name}.csv", index=False)
    print(name, len(part), part.ActivityDate.min().date(), part.ActivityDate.max().date())